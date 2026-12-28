// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú). Máy chỉ CHỈ ĐƯỜNG: trả về số kệ; trang tự lấy nguyên văn.
// Không gọi mô hình sinh chữ. Không ghi log, không lưu câu hỏi.
// Lượt tìm chỉ đọc chỉ mục; việc nạp chỉ mục do tools/load_meaning_index.mjs làm trong CI.
import { MODEL, CORPUS_PATH, TOPICS_PATH, VERSE_SPACE, TOPIC_SPACE, topicKey } from './corpus.js';
// Bảng chủ đề đời thường -> số kệ. Câu hỏi kiểu "gặp chuyện này thì làm gì" dễ bị hút về các kệ khuyên chung;
// bảng này kéo máy về đúng nhóm kệ. Bảng chỉ để dẫn đường, không hiện cho người đọc.
// TOP_K: mức tối đa Vectorize cho phép khi không lấy kèm giá trị và dữ liệu phụ
const MIN_QUERY = 3, MAX_QUERY = 200, TOP_K = 100, MAX_HITS = 8;
// Điểm một kệ = 0,65 điểm chữ kệ + 0,35 điểm chủ đề gần nhất có kệ ấy; kệ ngoài mọi chủ đề nhận điểm nền.
const TOPIC_WEIGHT = 0.35, TOPIC_FLOOR = 0.35;
// Kệ đứng đầu vẫn dưới mức này thì coi là câu hỏi ngoài kinh, không trả kệ nào.
// Đo bằng bge-m3 (28/12/2026): 84 câu đúng đề không câu nào dưới 0,49; 30 câu lạc đề còn lọt vài câu.
const MIN_SCORE = 0.49;

function reply(status, body) {
  return new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
}

async function readAsset(env, url, path) {
  return (await env.ASSETS.fetch(new URL(path, url))).text();
}

async function embed(env, texts) {
  return (await env.AI.run(MODEL, { text: texts })).data;
}

// Gộp hai phép so thành danh sách số kệ, gần nghĩa nhất đứng trước.
function rank(verseMatches, topicMatches, topics) {
  const verse = new Map(), topic = new Map();
  for (const m of verseMatches) {
    const n = Number(m.id.split(':')[1]);
    if (!verse.has(n)) verse.set(n, m.score);      // kết quả đã xếp từ cao xuống
  }
  const byKey = new Map(topics.map(t => [topicKey(t.name), t]));
  for (const m of topicMatches) {
    const key = m.id.split(':')[1];
    const t = byKey.get(key) || (key.length < 4 ? topics[Number(key)] : undefined);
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
  const { topics } = JSON.parse(await readAsset(env, url, TOPICS_PATH));
  const [vector] = await embed(env, [q]);
  const [verses, near] = await Promise.all([VERSE_SPACE, TOPIC_SPACE].map(namespace => env.VECTORS.query(vector, { topK: TOP_K, namespace })));
  // TẠM: ngăn chủ đề mới chưa được CI nạp thì dùng ngăn cũ (mã theo thứ tự chủ đề). Bỏ đoạn này sau lượt nạp đầu tiên.
  const themes = near.matches.length ? near.matches : (await env.VECTORS.query(vector, { topK: TOP_K, namespace: 'topic' })).matches;
  if (!verses.matches.length) return reply(503, { error: 'not-ready' });   // chỉ mục chưa được nạp lần nào
  const hits = rank(verses.matches, themes, topics);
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
