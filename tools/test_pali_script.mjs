// Kiểm site/assets/pali-script.js: chữ Myanmar đạt đúng ca mẫu của tools/pali_myanmar.py, chữ Sinhala đạt đúng chữ có thật trong nguồn BJT.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';

const read = p => readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const window = {}, code = read('site/assets/pali-script.js');
new Function('window', code)(window);
const { toMyanmar, toSinhala, punctuate, myanmar } = window.tkPali;

const M = JSON.parse(read('tools/testdata/pali-myanmar-cases.json')).words, S = JSON.parse(read('tools/testdata/pali-sinhala-cases.json')).words;
assert(M.length > 300 && S.length > 300);
for (const [latin, native] of M) assert.equal(toMyanmar(latin), native, latin);
for (const [latin, native] of S) assert.equal(toSinhala(latin), native, latin);

// Các ca biên của tools/test_pali_myanmar.py
assert.equal(toMyanmar('Atha kho sambahulānaṁ bhikkhūnaṁ rattiyā paccūsasamayaṁ paccuṭṭhitānaṁ maṇḍalamāḷe'), 'အထ ခေါ သမ္ဗဟုလာနံ ဘိက္ခူနံ ရတ္တိယာ ပစ္စူသသမယံ ပစ္စုဋ္ဌိတာနံ မဏ္ဍလမာဠေ');
for (const [a, b] of [['saṅghaṃ', 'သင်္ဃံ'], ['aññamaññassa', 'အညမညဿ'], ['ayañhi', 'အယဉှိ'], ['vādā', 'ဝါဒါ'], ['dānaṃ saddā dvārā', 'ဒါနံ သဒ္ဒါ ဒွါရာ'], ['vandā', 'ဝန္ဒာ'], ['naupanissaye', 'နဥပနိဿယေ'], ['dukkhan”ti', 'ဒုက္ခန်”တိ'],
  ['of buddho', 'of ဗုဒ္ဓေါ'], ['12. …pe…', '12. …ပေ…'], ['evaṃ, me.', 'ဧဝံ, မေ.']]) assert.equal(toMyanmar(a), b, a);
assert.equal(toMyanmar('ñāṇaṃ'.normalize('NFD')), toMyanmar('ñāṇaṃ'));
assert.equal(myanmar('Evaṃ, me sutaṃ.'), 'ဧဝံ၊ မေ သုတံ။');
assert.equal(punctuate('(ka.) ka.”'), '(ka။) ka။”');
for (const s of ['1. ka 1059, 1077', 'ka; ka? … — .. ka']) assert.equal(punctuate(s), s);
// Số, dấu câu và chữ Sinhala có sẵn đi qua nguyên vẹn
assert.equal(toSinhala('1. evaṃ me sutaṃ, “ලං” – 2'), '1. එවං මෙ සුතං, “ලං” – 2');
assert.equal(toSinhala('ghāsamēsanā'), 'ඝාසමේසනා');
// Safari trước 16.4 không đọc được phép nhìn lui
assert(!/\(\?<[!=]/.test(code));
console.log(`ĐẠT (${M.length} ca Myanmar, ${S.length} ca Sinhala)`);
