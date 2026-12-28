// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú). Máy chỉ CHỈ ĐƯỜNG: trả về số kệ; trang tự lấy nguyên văn.
// Không gọi mô hình sinh chữ. Không ghi log, không lưu câu hỏi.
const MODEL = '@cf/baai/bge-m3';
const CORPUS_PATH = '/assets/dhp-meaning.json';
const MIN_QUERY = 3, MAX_QUERY = 200, TOP_K = 20, MAX_HITS = 8, BATCH = 100;
// Câu gần nhất vẫn dưới mức này thì coi là câu hỏi ngoài kinh, không trả kệ nào.
// Đo bằng bge-m3 (28/12/2026): 40 câu đúng đề thấp nhất 0,492; 15 câu lạc đề có 13 câu dưới 0,47.
const MIN_SCORE = 0.47;
// Đổi cách chuẩn bị chữ trước khi nhúng thì tăng số này để chỉ mục được nạp lại.
const PREPARATION = 'v2';

// Số kệ ở đầu dòng ("[05] 5." hay "5.(5)") không mang nghĩa, chỉ làm nhiễu phép so.
function plainText(text) {
  return text.replace(/^\s*(\[[^\]]*\]\s*)?([\d\-–, ]+[a-z]?\.\s*)?(\(\d+[^)]*\)\s*)?/, '');
}

function reply(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}

async function loadCorpus(env, url) {
  const res = await env.ASSETS.fetch(new URL(CORPUS_PATH, url));
  const text = await res.text();
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(PREPARATION + text));
  const hash = [...new Uint8Array(digest)].slice(0, 8).map(b => b.toString(16).padStart(2, '0')).join('');
  const items = [];
  for (const v of JSON.parse(text).verses) for (const layer of ['vi', 'pi']) if (v[layer]) items.push({ id: layer + ':' + v.n, text: plainText(v[layer].t) });
  return { items, hash };
}

async function embed(env, texts) {
  return (await env.AI.run(MODEL, { text: texts })).data;
}

// Vừa nạp xong thì Vectorize chưa thấy ngay: nhớ lượt nạp trong máy chủ để lượt hỏi lại không nạp lần nữa (tốn hạn mức).
const REINDEX_AFTER = 120000;
let pending = null;

// Nạp chỉ mục lần đầu, hoặc khi chữ kệ đổi. Dấu mã băm nằm ở vector cuối, nạp sau cùng.
async function ensureIndex(env, url) {
  const { items, hash } = await loadCorpus(env, url);
  const [marker] = await env.VECTORS.getByIds([items[items.length - 1].id]);
  if (marker && marker.metadata && marker.metadata.hash === hash) return true;
  if (pending && pending.hash === hash && Date.now() - pending.at < REINDEX_AFTER) return false;
  pending = { hash, at: Date.now() };
  try {
    for (let i = 0; i < items.length; i += BATCH) {
      const part = items.slice(i, i + BATCH);
      const vectors = await embed(env, part.map(x => x.text));
      await env.VECTORS.upsert(part.map((x, j) => ({ id: x.id, values: vectors[j], metadata: { hash } })));
    }
  } catch (e) { pending = null; throw e; }   // nạp dở thì lượt sau nạp lại
  return false;   // Vectorize cần một lúc mới tìm được trên dữ liệu vừa nạp
}

async function search(request, env) {
  const url = new URL(request.url);
  if (request.method !== 'POST') return reply(405, { error: 'method' });
  if (request.headers.get('origin') !== url.origin) return reply(403, { error: 'origin' });
  // địa chỉ mạng chỉ dùng để đếm lượt, không ghi lại
  const { success } = await env.SEARCH_LIMIT.limit({ key: request.headers.get('cf-connecting-ip') || 'unknown' });
  if (!success) return reply(429, { error: 'limit' });
  let q = '';
  if (Number(request.headers.get('content-length') || 0) <= 2000) {
    try { q = String((await request.json()).q || '').trim(); } catch (e) { q = ''; }
  }
  if (q.length < MIN_QUERY || q.length > MAX_QUERY) return reply(400, { error: 'length' });
  if (!await ensureIndex(env, url)) return reply(503, { error: 'preparing' });
  const [vector] = await embed(env, [q]);
  const { matches } = await env.VECTORS.query(vector, { topK: TOP_K });
  if (!matches.length || matches[0].score < MIN_SCORE) return reply(200, { verses: [] });
  const seen = new Set(), hits = [];
  for (const m of matches) {
    const n = Number(m.id.split(':')[1]);
    if (!seen.has(n)) { seen.add(n); hits.push(n); }
  }
  return reply(200, { verses: hits.slice(0, MAX_HITS) });
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/api/meaning') return reply(404, { error: 'not-found' });
    try { return await search(request, env); }
    catch (e) { return reply(502, { error: 'unavailable' }); }   // hết hạn mức ngày cũng rơi vào đây
  }
};
