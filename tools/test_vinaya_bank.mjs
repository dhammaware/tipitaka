// Kiểm phần dò kho câu hỏi Tạng Luật trên thiết bị.
import { createRequire } from 'node:module';
import assert from 'node:assert/strict';
const require = createRequire(import.meta.url);
const bank = require('../site/assets/vinaya-bank.js');
const { questions } = require('../site/assets/vinaya-questions.json');
const tests = require('../data/meaning/test-questions-vinaya.json');
const b = bank.make(questions);

for (const q of questions) assert.equal(b.find(q.q)?.rules.join(), q.rules.join(), q.q);
assert.equal(b.find('Để y qua đêm ở bên ngoài có phạm không ạ')?.rules.join(), 'bu-np2');
// khác một chữ mang nghĩa hoặc khác phủ định thì không được nhận
for (const q of ['để bát qua đêm ở bên ngoài có bị phạm không', 'lỡ đập chết con người có phạm không', 'quá ngọ rồi còn được uống không',
  'chưa quá ngọ còn được ăn không', 'tỳ khưu ni uống rượu bị tội gì']) assert.equal(b.find(q), null, q);
for (const q of tests.outside) assert.equal(b.find(q), null, q);
let hit = 0, wrong = 0;
for (const t of tests.questions) {
  const f = b.find(t.q);
  if (f) { hit++; if (!f.rules.some((r) => t.rules.includes(r))) wrong++; }
}
assert.equal(wrong, 0);
console.log(`ĐẠT: ${questions.length} câu trong kho; câu thử viết khác lời trúng ${hit}/${tests.questions.length}, sai ${wrong}`);
