// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Đo Tìm theo ý nghĩa bằng bộ câu hỏi đời thường. Chạy:
//   node tools/measure_meaning_questions.mjs [địa-chỉ-trang]   (mặc định: trang chính)
//   node tools/measure_meaning_questions.mjs --check           (chỉ kiểm tệp, không gọi mạng)
// Thêm --file=data/meaning/<tên>.json để đo bộ câu khác (mặc định: bộ đời thường tiếng Việt).
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';

const args = process.argv.slice(2);
const file = args.find((a) => a.startsWith('--file='))?.slice(7) ?? 'data/meaning/test-questions-everyday.json';
const data = JSON.parse(readFileSync(new URL(`../${file}`, import.meta.url)));
const ids = new Set();
for (const q of data.questions) {
  const bad = ids.has(q.id) || !data.groups[q.group] || !data.scopes[q.scope]
    || q.question.length < 3 || q.question.length > 200
    || q.verses.some((n) => !Number.isInteger(n) || n < 1 || n > 423)
    || (q.scope === 'outside' ? q.verses.length > 0 : q.verses.length === 0);
  if (bad) throw new Error(`Câu hỏi sai dạng: ${q.id}`);
  ids.add(q.id);
}
if (args.includes('--check')) {
  console.log(`ĐẠT: ${ids.size} câu`);
  process.exit(0);
}

const origin = new URL(args.find((a) => !a.startsWith('--')) ?? 'https://tipitaka.dhammaware.org').origin;
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));

async function ask(question) {
  for (let attempt = 0; attempt < 3; attempt++) {
    const res = await fetch(`${origin}/api/meaning`, {
      method: 'POST',
      headers: { 'content-type': 'application/json', origin },
      body: JSON.stringify({ q: question }),
    });
    if (res.ok) return res.json();
    if (res.status !== 429 && res.status < 500) throw new Error(`HTTP ${res.status}`);
    await sleep(30000);
  }
  throw new Error('Máy chủ chưa trả lời được');
}

const rows = [];
for (const q of data.questions) {
  const reply = await ask(q.question);
  const got = reply.verses;
  if (!Array.isArray(got)) throw new Error(`Trả lời lạ: ${JSON.stringify(reply).slice(0, 200)}`);
  const rank = got.findIndex((n) => q.verses.includes(n)) + 1;
  rows.push({ ...q, got, rank });
  console.log(`${q.id}\t${q.scope === 'outside' ? '-' : rank || 'trượt'}\t${got.join(',')}`);
  await sleep(6500); // giới hạn 10 lượt mỗi phút
}

const lines = ['| Nhóm | Số câu | Trúng trong 3 kệ đầu | Trúng trong 8 kệ |', '|---|---|---|---|'];
for (const [key, name] of [...Object.entries(data.groups), [null, 'Tổng']]) {
  const set = rows.filter((r) => (!key || r.group === key) && r.scope !== 'outside');
  const within = (k) => set.filter((r) => r.rank && r.rank <= k).length;
  lines.push(`| ${name} | ${set.length} | ${within(3)} | ${within(8)} |`);
}
lines.push('', '## Câu chưa trúng', '');
for (const r of rows.filter((r) => r.scope !== 'outside' && !r.rank)) {
  lines.push(`- ${r.id}: ${r.question} (kỳ vọng ${r.verses.join(', ')}; máy trả ${r.got.join(', ') || 'không có'})`);
}
const dir = process.env.TIPITAKA_REPORT_DIR ?? 'reports-local';
mkdirSync(dir, { recursive: true });
writeFileSync(`${dir}/meaning-questions-${file.split('/').pop().replace('.json', '')}.md`, lines.join('\n') + '\n');
console.log(lines.join('\n'));
