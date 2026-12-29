// Kiểm thử phần so tên Pāli theo âm đọc; chạy: node tools/test_pali_sound.js
const path = require('path');
const S = require(path.join(__dirname, '..', 'site', 'assets', 'pali-sound.js'));
const names = require(path.join(__dirname, '..', 'site', 'assets', 'mn-meaning.json')).suttas.map(s => s[0]);
const everyday = require(path.join(__dirname, '..', 'data', 'meaning', 'test-questions-everyday.json')).questions;
const bad = [];
const first = q => S.match(q, names).map(i => names[i]);
for (const [q, want] of [
  ['sa ti pat tha na', 'Satipaṭṭhānasutta'], ['xa ti pát tha na', 'Satipaṭṭhānasutta'], ['ca ca cu pa ma', 'Kakacūpamasutta'],
  ['bài kinh a na pa na sa ti', 'Ānāpānassatisutta'], ['ma ha ra hu lô va đa', 'Mahārāhulovādasutta'], ['anapanasati', 'Ānāpānassatisutta']
]) if (first(q)[0] !== want) bad.push(`${q}: ${first(q).join(', ') || 'không có'} (cần ${want})`);
const loose = everyday.filter(q => S.match(q.question, names).length);
if (loose.length) bad.push('câu đời thường bị nhận nhầm là tên bài: ' + loose.map(q => q.question).join(' | '));
for (const q of ['', 'ab', 'mn', '怎樣才能不再生氣']) if (S.match(q, names).length) bad.push(`không được khớp: ${q}`);
console.log(bad.length ? 'LỖI:\n- ' + bad.join('\n- ') : 'ĐẠT'); process.exit(bad.length ? 1 : 0);
