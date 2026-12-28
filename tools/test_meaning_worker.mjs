// Kiểm Worker tìm theo ý nghĩa bằng dịch vụ giả; chạy: node tools/test_meaning_worker.mjs
import { readFileSync, writeFileSync, mkdtempSync, mkdirSync, cpSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const root = new URL('..', import.meta.url);
// kho không có package.json: chép Worker ra chỗ tạm có khai kiểu module rồi nạp
const dir = mkdtempSync(join(tmpdir(), 'w-'));
mkdirSync(join(dir, 'worker')); mkdirSync(join(dir, 'tools'));
writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
for (const f of ['worker/index.js', 'worker/corpus.js', 'tools/load_meaning_index.mjs']) writeFileSync(join(dir, f), readFileSync(new URL(f, root)));
cpSync(new URL('site', root).pathname + '/assets', join(dir, 'site/assets'), { recursive: true, filter: p => !/\.(woff2|jpg|png)$/.test(p) });
const worker = (await import('file://' + join(dir, 'worker/index.js'))).default;
const { topicKey, TOPIC_SPACE } = await import('file://' + join(dir, 'worker/corpus.js'));
const { loadIndex } = await import('file://' + join(dir, 'tools/load_meaning_index.mjs'));
const corpus = readFileSync(new URL('site/assets/dhp-meaning.json', root), 'utf8');
const topicsText = readFileSync(new URL('site/assets/dhp-topics.json', root), 'utf8');
const { topics } = JSON.parse(topicsText);
const phrases = topics.flatMap(t => [t.name, ...t.vi, ...t.en]).length;
const store = new Map(), bad = [];
let limited = false, calls = 0, score = 0.6, topicMatches = [], oldMatches = [];
const sent = [];
const env = {
  ASSETS: { fetch: async u => new Response(String(u).endsWith('dhp-topics.json') ? topicsText : corpus) },
  AI: { run: async (model, { text }) => { calls++; sent.push(...text); return { data: text.map(() => [1, 0]) }; } },
  VECTORS: {
    getByIds: async ids => ids.filter(i => store.has(i)).map(i => store.get(i)),
    upsert: async list => list.forEach(v => store.set(v.id, v)),
    query: async (v, { namespace }) => ({ matches: namespace === TOPIC_SPACE ? topicMatches : namespace === 'topic' ? oldMatches : [{ id: 'vi:5', score }, { id: 'pi:5', score: 0.3 }, { id: 'pi:1', score: 0.2 }] })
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
ok(store.size === 846 + phrases, 'phải nạp đủ 423 kệ hai lớp chữ và mọi cụm chủ đề: ' + store.size);
ok([...store.values()].every(v => v.namespace === (v.id.startsWith('t:') ? TOPIC_SPACE : 'verse')), 'kệ và chủ đề phải ở hai ngăn riêng');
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
// trước lượt nạp đầu tiên: dùng ngăn chủ đề cũ, mã theo thứ tự
oldMatches = [{ id: 't:0:0', score: 0.9 }];
ok((await ask('giận quá'))[1].verses.length === 8, 'ngăn chủ đề mới còn trống thì dùng ngăn cũ');
oldMatches = [];
ok((await ask('ab'))[0] === 400 && (await ask('a'.repeat(201)))[0] === 400, 'giới hạn độ dài');
ok((await ask('hận thù', 'https://other.test'))[0] === 403, 'chặn tên miền khác');
limited = true; const before = calls;
ok((await ask('hận thù'))[0] === 429 && calls === before, 'quá lượt thì không gọi AI');
ok(!/console\./.test(readFileSync(new URL('worker/index.js', root), 'utf8')), 'Worker không được ghi log');
console.log(bad.length ? 'LỖI:\n- ' + bad.join('\n- ') : 'ĐẠT');
process.exit(bad.length ? 1 : 0);
