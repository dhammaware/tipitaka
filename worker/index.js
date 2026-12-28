// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú). Máy chỉ CHỈ ĐƯỜNG: trả về số kệ; trang tự lấy nguyên văn.
// Không gọi mô hình sinh chữ. Không ghi log, không lưu câu hỏi.
const MODEL = '@cf/baai/bge-m3';
const CORPUS_PATH = '/assets/dhp-meaning.json';
// Bảng chủ đề đời thường -> số kệ. Câu hỏi kiểu "gặp chuyện này thì làm gì" dễ bị hút về các kệ khuyên chung;
// bảng này kéo máy về đúng nhóm kệ. Bảng chỉ để dẫn đường, không hiện cho người đọc.
const TOPICS_PATH = '/assets/dhp-topics.json';
// TOP_K: mức tối đa Vectorize cho phép khi không lấy kèm giá trị và dữ liệu phụ
const MIN_QUERY = 3, MAX_QUERY = 200, TOP_K = 100, MAX_HITS = 8, BATCH = 100;
// Điểm một kệ = 0,65 điểm chữ kệ + 0,35 điểm chủ đề gần nhất có kệ ấy; kệ ngoài mọi chủ đề nhận điểm nền.
const TOPIC_WEIGHT = 0.35, TOPIC_FLOOR = 0.35;
// Kệ đứng đầu vẫn dưới mức này thì coi là câu hỏi ngoài kinh, không trả kệ nào.
// Đo bằng bge-m3 (28/12/2026): 84 câu đúng đề không câu nào dưới 0,49; 30 câu lạc đề còn lọt vài câu.
const MIN_SCORE = 0.49;
// Đổi cách chuẩn bị chữ trước khi nhúng thì tăng số này để chỉ mục được nạp lại.
const PREPARATION = 'v3';

// Số kệ ở đầu dòng ("[05] 5." hay "5.(5)") không mang nghĩa, chỉ làm nhiễu phép so.
function plainText(text) {
  return text.replace(/^\s*(\[[^\]]*\]\s*)?([\d\-–, ]+[a-z]?\.\s*)?(\(\d+[^)]*\)\s*)?/, '');
}

function reply(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}

async function readAsset(env, url, path) {
  return (await env.ASSETS.fetch(new URL(path, url))).text();
}

async function loadCorpus(env, url) {
  const text = await readAsset(env, url, CORPUS_PATH), topicText = await readAsset(env, url, TOPICS_PATH);
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(PREPARATION + text + topicText));
  const hash = [...new Uint8Array(digest)].slice(0, 8).map(b => b.toString(16).padStart(2, '0')).join('');
  const items = [];
  for (const v of JSON.parse(text).verses) for (const layer of ['vi', 'pi']) if (v[layer]) items.push({ id: layer + ':' + v.n, namespace: 'verse', text: plainText(v[layer].t) });
  const { topics } = JSON.parse(topicText);
  topics.forEach((t, i) => [t.name, ...t.vi, ...t.en].forEach((phrase, k) => items.push({ id: 't:' + i + ':' + k, namespace: 'topic', text: phrase })));
  return { items, hash, topics };
}

async function embed(env, texts) {
  return (await env.AI.run(MODEL, { text: texts })).data;
}

// Vừa nạp xong thì Vectorize chưa thấy ngay: nhớ lượt nạp trong máy chủ để lượt hỏi lại không nạp lần nữa (tốn hạn mức).
const REINDEX_AFTER = 120000;
let pending = null;

// Nạp chỉ mục lần đầu, hoặc khi chữ kệ đổi. Dấu mã băm nằm ở vector cuối, nạp sau cùng.
async function ensureIndex(env, { items, hash }) {
  const [marker] = await env.VECTORS.getByIds([items[items.length - 1].id]);
  if (marker && marker.metadata && marker.metadata.hash === hash) return true;
  if (pending && pending.hash === hash && Date.now() - pending.at < REINDEX_AFTER) return false;
  pending = { hash, at: Date.now() };
  try {
    for (let i = 0; i < items.length; i += BATCH) {
      const part = items.slice(i, i + BATCH);
      const vectors = await embed(env, part.map(x => x.text));
      await env.VECTORS.upsert(part.map((x, j) => ({ id: x.id, namespace: x.namespace, values: vectors[j], metadata: { hash } })));
    }
  } catch (e) { pending = null; throw e; }   // nạp dở thì lượt sau nạp lại
  return false;   // Vectorize cần một lúc mới tìm được trên dữ liệu vừa nạp
}

// Gộp hai phép so thành danh sách số kệ, gần nghĩa nhất đứng trước.
function rank(verseMatches, topicMatches, topics) {
  const verse = new Map(), topic = new Map();
  for (const m of verseMatches) {
    const n = Number(m.id.split(':')[1]);
    if (!verse.has(n)) verse.set(n, m.score);      // kết quả đã xếp từ cao xuống
  }
  for (const m of topicMatches) {
    const t = topics[Number(m.id.split(':')[1])];
    for (const n of t ? t.verses : []) if (!topic.has(n)) topic.set(n, m.score);
  }
  const low = verseMatches[verseMatches.length - 1].score;      // kệ ngoài TOP_K: coi như bằng mức thấp nhất đã thấy
  return [...new Set([...verse.keys(), ...topic.keys()])]
    .map(n => ({ n, score: (1 - TOPIC_WEIGHT) * (verse.has(n) ? verse.get(n) : low) + TOPIC_WEIGHT * (topic.has(n) ? topic.get(n) : TOPIC_FLOOR) }))
    .sort((a, b) => b.score - a.score);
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
  const corpus = await loadCorpus(env, url);
  if (!await ensureIndex(env, corpus)) return reply(503, { error: 'preparing' });
  const [vector] = await embed(env, [q]);
  const [verses, topics] = await Promise.all(['verse', 'topic'].map(namespace => env.VECTORS.query(vector, { topK: TOP_K, namespace })));
  const hits = verses.matches.length ? rank(verses.matches, topics.matches, corpus.topics) : [];
  if (!hits.length || hits[0].score < MIN_SCORE) return reply(200, { verses: [] });
  return reply(200, { verses: hits.slice(0, MAX_HITS).map(h => h.n) });
}

export default {
  async fetch(request, env) {
    if (new URL(request.url).pathname !== '/api/meaning') return reply(404, { error: 'not-found' });
    try { return await search(request, env); }
    catch (e) { return reply(502, { error: 'unavailable' }); }   // hết hạn mức ngày cũng rơi vào đây
  }
};
