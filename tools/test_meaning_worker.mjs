// Kiểm Worker tìm theo ý nghĩa bằng dịch vụ giả; chạy: node tools/test_meaning_worker.mjs
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync, cpSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const root = new URL('..', import.meta.url);
// kho không có package.json: chép Worker ra chỗ tạm có khai kiểu module rồi nạp
const dir = mkdtempSync(join(tmpdir(), 'w-'));
mkdirSync(join(dir, 'worker')); mkdirSync(join(dir, 'tools')); mkdirSync(join(dir, 'data/meaning'), { recursive: true });
writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
for (const f of ['worker/index.js', 'worker/corpus.js', 'tools/load_meaning_index.mjs', 'data/meaning/mn-sujato.json']) writeFileSync(join(dir, f), readFileSync(new URL(f, root)));
cpSync(new URL('site', root).pathname + '/assets', join(dir, 'site/assets'), { recursive: true, filter: p => !/\.(woff2|jpg|png)$/.test(p) });
const worker = (await import('file://' + join(dir, 'worker/index.js'))).default;
const { topicKey, TOPIC_SPACE, MAJJHIMA_SPACE, VINAYA_SPACE } = await import('file://' + join(dir, 'worker/corpus.js'));
const { loadIndex } = await import('file://' + join(dir, 'tools/load_meaning_index.mjs'));
const corpus = readFileSync(new URL('site/assets/dhp-meaning.json', root), 'utf8');
const topicsText = readFileSync(new URL('site/assets/dhp-topics.json', root), 'utf8');
const { topics } = JSON.parse(topicsText);
const phrases = topics.flatMap(t => [t.name, ...t.vi, ...t.en]).length;
const store = new Map(), bad = [];
let limited = false, calls = 0, score = 0.6, topicMatches = [], suttaMatches = [], ruleMatches = [];
const vinayaText = readFileSync(new URL('site/assets/vinaya-meaning.json', root), 'utf8');
const questionsText = readFileSync(new URL('site/assets/vinaya-questions.json', root), 'utf8');
const { rules } = JSON.parse(vinayaText), { questions } = JSON.parse(questionsText);
const vinayaCount = rules.length + questions.filter(q => q.rules.length).length;
const majjhima = JSON.parse(readFileSync(new URL('data/meaning/mn-sujato.json', root), 'utf8')).suttas;
const chunks = majjhima.flatMap(s => s.chunks).length;
const sent = [];
const env = {
  ASSETS: { fetch: async u => new Response(String(u).endsWith('dhp-topics.json') ? topicsText : String(u).endsWith('vinaya-questions.json') ? questionsText : corpus) },
  AI: { run: async (model, { text }) => { calls++; sent.push(...text); return { data: text.map(() => [1, 0]) }; } },
  VECTORS: {
    getByIds: async ids => ids.filter(i => store.has(i)).map(i => store.get(i)),
    upsert: async list => list.forEach(v => store.set(v.id, v)),
    query: async (v, { namespace }) => ({ matches: namespace === VINAYA_SPACE ? ruleMatches : namespace === MAJJHIMA_SPACE ? suttaMatches : namespace === TOPIC_SPACE ? topicMatches : [{ id: 'vi:5', score }, { id: 'pi:5', score: 0.3 }, { id: 'pi:1', score: 0.2 }] })
  },
  SEARCH_LIMIT: { limit: async () => ({ success: !limited }) }
};
const ok = (c, m) => { if (!c) bad.push(m); };
const ask = async (q, origin = 'https://x.test') => {
  const r = await worker.fetch(new Request('https://x.test/api/meaning', { method: 'POST', headers: { origin }, body: JSON.stringify({ q }) }), env);
  return [r.status, await r.json()];
};
// chỉ mục trống: lượt tìm báo chưa sẵn, không tự nạp
const query = env.VECTORS.query;
env.VECTORS.query = async () => ({ matches: [] });
ok((await ask('hận thù'))[0] === 503 && store.size === 0 && calls === 1, 'lượt tìm không được nạp chỉ mục');
env.VECTORS.query = query; sent.length = 0;
// bước nạp trong CI, với Cloudflare giả
const cloud = async (url, { body }) => {
  let result = {};
  if (url.includes('/ai/run/')) result = await env.AI.run('', JSON.parse(body));
  else if (url.endsWith('/upsert')) await env.VECTORS.upsert(body.split('\n').map(JSON.parse));
  else result = await env.VECTORS.getByIds(JSON.parse(body).ids);
  return new Response(JSON.stringify({ success: true, result }));
};
const load = () => loadIndex({ account: 'a', token: 't', fetch: cloud, wait: 1 });
ok(!(await load()).skipped, 'lần đầu phải nạp');
ok(majjhima.length === 152 && majjhima.every((s, i) => s.n === i + 1 && s.chunks.length), 'Trung Bộ phải đủ 152 bài');
ok(sent.length === 846 + chunks + vinayaCount + phrases, 'phải nhúng đủ mọi đoạn');
ok([...store.values()].filter(v => v.namespace === MAJJHIMA_SPACE).length === 152, 'mỗi bài Trung Bộ một vector');
ok(store.size === 846 + 152 + vinayaCount + phrases, 'phải nạp đủ 423 kệ hai lớp chữ, Trung Bộ, điều học và mọi cụm chủ đề: ' + store.size);
ok([...store.values()].every(v => v.namespace === (v.id.startsWith('t:') ? TOPIC_SPACE : v.id.startsWith('mn:') ? MAJJHIMA_SPACE : v.id.startsWith('v') && !v.id.startsWith('vi:') ? VINAYA_SPACE : 'verse')), 'kệ và chủ đề phải ở hai ngăn riêng');
const loaded = calls;
ok((await load()).skipped && calls === loaded, 'chữ không đổi thì không nạp lại');
ok(new Set(topics.map(t => topicKey(t.name))).size === topics.length, 'mã chủ đề không được trùng');
ok(topics.length && topics.every(t => t.name && t.vi.length && t.en.length && t.verses.length && new Set(t.verses).size === t.verses.length && t.verses.every(n => Number.isInteger(n) && n >= 1 && n <= 423)), 'bảng chủ đề: đủ tên, cụm chữ, số kệ 1..423 không lặp');
const originals = JSON.parse(corpus).verses.flatMap(v => ['vi', 'pi'].filter(l => v[l]).map(l => v[l].t));
ok(sent.slice(0, 846).every((t, i) => originals[i].endsWith(t) && t.length > 20), 'chỉ được bỏ phần đầu dòng, giữ nguyên chữ kệ');
const numbered = sent.slice(0, 846).filter(t => /^\s*(\[?\d|\(\d)/.test(t));
ok(!numbered.length, 'chữ đem nhúng không được còn số kệ ở đầu: ' + numbered.slice(0, 5).join(' | '));
const [status, body] = await ask('hận thù');
ok(status === 200 && body.verses.join() === '5,1', 'kết quả phải là số kệ, không lặp');
ok(Object.keys(body).join() === 'verses', 'không trả gì ngoài số kệ');
score = 0.4;
const off = await ask('giá vàng hôm nay');
ok(off[0] === 200 && off[1].verses.length === 0, 'câu lạc đề thì không trả kệ nào');
score = 0.6;
// chủ đề gần câu hỏi kéo kệ của nó lên, kể cả kệ không có trong kết quả so chữ
topicMatches = [{ id: 't:' + topicKey(topics[0].name) + ':0', score: 0.9 }, { id: 't:ffffffff:0', score: 0.9 }];
const boosted = (await ask('giận quá'))[1].verses;
ok(boosted[0] === 5 && boosted.length === 8 && boosted.slice(1).every(n => topics[0].verses.includes(n)), 'chủ đề phải đưa kệ của nó lên, ngay sau kệ khớp chữ: ' + boosted.join());
topicMatches = [];
ok((await ask('ab'))[0] === 400 && (await ask('a'.repeat(201)))[0] === 400, 'giới hạn độ dài');
ok((await ask('hận thù', 'https://other.test'))[0] === 403, 'chặn tên miền khác');
limited = true; const before = calls;
ok((await ask('hận thù'))[0] === 429 && calls === before, 'quá lượt thì không gọi AI');
limited = false;
suttaMatches = [10, 20, 30, 40].map((n, i) => ({ id: 'mn:' + n, score: 0.7 - i / 100 }));
ok((await ask('niệm hơi thở'))[1].suttas.join() === '10,20,30', 'tối đa 3 bài Trung Bộ, gần nhất đứng trước');
suttaMatches = [{ id: 'mn:10', score: 0.4 }];
ok(!('suttas' in (await ask('giá vàng'))[1]), 'bài dưới ngưỡng thì không trả');
const q0 = questions.find(q => q.rules.join() === 'bu-np2');
ruleMatches = [{ id: 'vr:bu-pc37', score: 0.62 }, { id: 'vq:' + q0.id, score: 0.7 }, { id: 'vr:bu-pc1', score: 0.57 }, { id: 'vq:' + questions.find(q => q.rules.join() === 'bu-pc61').id, score: 0.63 }];
ok((await ask('xa y qua đêm'))[1].rules.join() === 'bu-np2,bu-pc37', 'điều học: lấy điểm cao nhất, bỏ mục dưới ngưỡng riêng');
ruleMatches = rules.slice(0, 9).map(r => ({ id: 'vr:' + r.code, score: 0.8 }));
ok((await ask('điều học'))[1].rules.length === 5, 'tối đa 5 điều học');
ruleMatches = [];
ok(!('rules' in (await ask('giá vàng'))[1]), 'không có điều học đạt ngưỡng thì không trả khoá rules');
ok(!/console\./.test(readFileSync(new URL('worker/index.js', root), 'utf8')), 'Worker không được ghi log');
console.log(bad.length ? 'LỖI:\n- ' + bad.join('\n- ') : 'ĐẠT');
process.exit(bad.length ? 1 : 0);
