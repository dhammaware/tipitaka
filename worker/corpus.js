// Chữ đem lập chỉ mục tìm theo ý nghĩa, dùng chung cho Worker (lượt tìm) và tools/load_meaning_index.mjs (nạp chỉ mục).
export const MODEL = '@cf/baai/bge-m3';
export const INDEX_NAME = 'tipitaka-dhp-trial';
export const CORPUS_PATH = '/assets/dhp-meaning.json';
export const TOPICS_PATH = '/assets/dhp-topics.json';
// Trung Bộ: lớp tiếng Anh ẩn (Bhikkhu Sujato, CC0) chỉ để máy so, không nằm trong site/ nên không phục vụ ra ngoài.
export const MAJJHIMA_FILE = 'data/meaning/mn-sujato.json';
export const MAJJHIMA_SPACE = 'mn';
export const VERSE_SPACE = 'verse';
// Tạng Luật: câu điều học và kho câu hỏi đã soạn (cả hai lấy tiếng Việt, cùng một ngăn).
export const VINAYA_PATH = '/assets/vinaya-meaning.json';
export const VINAYA_QUESTIONS_PATH = '/assets/vinaya-questions.json';
export const VINAYA_SPACE = 'vinaya';
export const TOPIC_SPACE = 'topic-v4';
// Đổi cách chuẩn bị chữ trước khi nhúng thì tăng số này để chỉ mục được nạp lại.
const PREPARATION = 'v5';

// Mã chủ đề theo tên (băm FNV-1a), để thêm hay xếp lại bảng chủ đề không làm lệch chỉ mục đang phục vụ.
export function topicKey(name) {
  let h = 0x811c9dc5;
  for (const b of new TextEncoder().encode(name)) h = Math.imul(h ^ b, 0x01000193) >>> 0;
  return h.toString(16).padStart(8, '0');
}

// Số kệ ở đầu dòng ("[05] 5." hay "5.(5)") không mang nghĩa, chỉ làm nhiễu phép so.
function plainText(text) {
  return text.replace(/^\s*(\[[^\]]*\]\s*)?([\d\-–, ]+[a-z]?\.\s*)?(\(\d+[^)]*\)\s*)?/, '');
}

export async function buildCorpus(corpusText, topicText, majjhimaText, vinayaText, questionsText) {
  const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(PREPARATION + corpusText + topicText + majjhimaText + vinayaText + questionsText));
  const hash = [...new Uint8Array(digest)].slice(0, 8).map(b => b.toString(16).padStart(2, '0')).join('');
  const items = [];
  for (const v of JSON.parse(corpusText).verses) for (const layer of ['vi', 'pi']) if (v[layer]) items.push({ id: layer + ':' + v.n, namespace: VERSE_SPACE, text: plainText(v[layer].t) });
  // mỗi bài một vector: bước nạp nhúng từng đoạn rồi lấy trung bình; đặt trước chủ đề vì mục cuối là dấu đã nạp xong
  for (const s of JSON.parse(majjhimaText).suttas) items.push({ id: 'mn:' + s.n, namespace: MAJJHIMA_SPACE, chunks: s.chunks });
  for (const r of JSON.parse(vinayaText).rules) items.push({ id: 'vr:' + r.code, namespace: VINAYA_SPACE, text: r.t });
  // câu không chỉ về điều nào thì chỉ dùng để dò trên thiết bị, không lập chỉ mục
  for (const q of JSON.parse(questionsText).questions) if (q.rules.length) items.push({ id: 'vq:' + q.id, namespace: VINAYA_SPACE, text: q.q });
  for (const t of JSON.parse(topicText).topics) [t.name, ...t.vi, ...t.en].forEach((phrase, k) => items.push({ id: 't:' + topicKey(t.name) + ':' + k, namespace: TOPIC_SPACE, text: phrase }));
  return { items, hash };
}
