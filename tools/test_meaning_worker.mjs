// Kiểm Worker tìm theo ý nghĩa bằng dịch vụ giả; chạy: node tools/test_meaning_worker.mjs
import { readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const root = new URL('..', import.meta.url);
const copy = join(mkdtempSync(join(tmpdir(), 'w-')), 'index.mjs');
writeFileSync(copy, readFileSync(new URL('worker/index.js', root)));
const worker = (await import('file://' + copy)).default;
const corpus = readFileSync(new URL('site/assets/dhp-meaning.json', root), 'utf8');
const store = new Map(), bad = [];
let limited = false, calls = 0;
const env = {
  ASSETS: { fetch: async () => new Response(corpus) },
  AI: { run: async (model, { text }) => { calls++; return { data: text.map(() => [1, 0]) }; } },
  VECTORS: {
    getByIds: async ids => ids.filter(i => store.has(i)).map(i => store.get(i)),
    upsert: async list => list.forEach(v => store.set(v.id, v)),
    query: async () => ({ matches: [{ id: 'vi:5' }, { id: 'pi:5' }, { id: 'pi:1' }] })
  },
  SEARCH_LIMIT: { limit: async () => ({ success: !limited }) }
};
const ok = (c, m) => { if (!c) bad.push(m); };
const ask = async (q, origin = 'https://x.test') => {
  const r = await worker.fetch(new Request('https://x.test/api/meaning', { method: 'POST', headers: { origin }, body: JSON.stringify({ q }) }), env);
  return [r.status, await r.json()];
};
ok((await ask('hận thù'))[0] === 503, 'lần đầu phải báo đang chuẩn bị');
ok(store.size === 846, 'phải nạp đủ 423 kệ, hai lớp chữ: ' + store.size);
// Vectorize chưa thấy dữ liệu vừa nạp: lượt hỏi lại không được nạp lần nữa
const seen = env.VECTORS.getByIds, loaded = calls;
env.VECTORS.getByIds = async () => [];
ok((await ask('hận thù'))[0] === 503 && calls === loaded, 'chưa thấy chỉ mục thì không nạp lại');
env.VECTORS.getByIds = seen;
const [status, body] = await ask('hận thù');
ok(status === 200 && body.verses.join() === '5,1', 'kết quả phải là số kệ, không lặp');
ok(Object.keys(body).join() === 'verses', 'không trả gì ngoài số kệ');
ok((await ask('ab'))[0] === 400 && (await ask('a'.repeat(201)))[0] === 400, 'giới hạn độ dài');
ok((await ask('hận thù', 'https://other.test'))[0] === 403, 'chặn tên miền khác');
limited = true; const before = calls;
ok((await ask('hận thù'))[0] === 429 && calls === before, 'quá lượt thì không gọi AI');
ok(!/console\./.test(readFileSync(new URL('worker/index.js', root), 'utf8')), 'Worker không được ghi log');
console.log(bad.length ? 'LỖI:\n- ' + bad.join('\n- ') : 'ĐẠT');
process.exit(bad.length ? 1 : 0);
