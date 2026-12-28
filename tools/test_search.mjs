// Kiểm site/assets/search.js trên chỉ mục thật: xếp bậc, đúng vị trí tô chữ, thứ tự sách, số ít và số nhiều tiếng Anh, không gửi chữ gõ.
import assert from 'node:assert';
import { readFileSync } from 'node:fs';

const read = p => readFileSync(new URL('../' + p, import.meta.url), 'utf8');
// tk.js (giao diện chung) không chạy được ngoài trình duyệt: lấy riêng hàm điền mẫu chữ fmt, chữ giao diện đọc từ i18n/<mã>.json
const fmt = new Function('return ' + /function fmt\(s,v\)\{.*\}\n/.exec(read('site/assets/tk.js'))[0].replace(/^function fmt/, 'function'))();
const code = read('site/assets/search.js'), main = JSON.parse(read('site/vi/vinaya/search.json'));
// chỉ mục Tạng Luật từ 26/12/2026 chia thành tệp con: gộp lại theo thứ tự tệp chính liệt kê
const vinayaParts = main.parts || [], index = { texts: Object.assign({}, ...(main.parts ? vinayaParts.map(n => JSON.parse(read('site/vi/vinaya/' + n))) : [main]).map(d => d.texts)) };
const calls = [];
async function load(lang) {
  const window = {}, document = { documentElement: { lang }, currentScript: { src: 'http://x/assets/search.js' } };
  const fetch = async url => { calls.push(url); return { ok: true, json: async () => JSON.parse(read('site/' + url.slice(9))) }; };
  const tk = { code: lang, N: { search: JSON.parse(read('site/assets/i18n/' + lang + '.json')).search }, fmt };
  new Function('window', 'document', 'fetch', 'tk', code)(window, document, fetch, tk);
  await window.tkSearch.load('vinaya');
  const { T, search } = window.tkSearch;
  return { T, load: window.tkSearch.load, search: (q, lang, pitaka = 'vinaya') => search(q, lang, pitaka) };
}
const S = await load('vi'), E = await load('en');
const fold = s => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/đ/g, 'd');
const sizes = q => S.search(q, '').map(t => t.length);
const hits = q => S.search(q, '').flat();

// 1. gõ có dấu: đúng dấu ở bậc 0, chỉ khớp khi bỏ dấu ở bậc 1; gõ không dấu thì chung một bậc
const [exact, loose] = sizes('bố thí');
assert(exact > 50 && loose > 20, 'phải có cả hai bậc');
assert.deepEqual(sizes('bo thi'), [exact + loose, 0, 0, 0]);
assert(S.search('bố thí', '')[0].every(h => /bố[^\p{L}]+thí/iu.test(h.r.text)));

// 2. chỗ tô phải là đúng chữ đã gõ, kể cả ṃ, ḷ, đ
for (const q of ['bố thí', 'tỳ khưu', 'nisajjaṃ', 'sāḷha', 'đức phật', 'sikkhapada']) {
  assert(hits(q).length, q);
  for (const h of hits(q)) for (const [a, b] of h.hit) assert.equal(fold(h.r.text.slice(a, b)).replace(/[^a-z]+/g, ' '), fold(q), q);
}

// 3. cụm liền nhau trước; không có cụm mới tới đoạn có đủ các từ, đứng rời; khớp một phần của từ xếp sau cùng, chỉ với chữ Pāli từ 4 chữ cái
assert.deepEqual(sizes('to tam').slice(1), [0, 0, 0]);
assert.deepEqual(sizes('khưu tỳ vị').map(Boolean), [false, false, true, false]);
assert(sizes('sikkhapada')[3] > 0 && S.search('sikkhapada', '')[3].every(h => h.hit.every(([a, b]) => /\p{L}/u.test(h.r.text[a - 1]) || /\p{L}/u.test(h.r.text[b]))));
assert.equal(sizes('ada')[3], 0);

// 4. mỗi bậc giữ thứ tự sách; lọc lớp chữ đúng lớp
const order = Object.keys(index.texts);
for (const t of S.search('tỳ khưu', '')) { const at = t.map(h => order.indexOf(h.r.id)); assert.deepEqual(at, [...at].sort((a, b) => a - b)); }
assert(S.search('nisajjaṃ', 'vi').flat().every(h => h.r.layer === 'vi'));
const layers = new Set(S.search('nisajjaṃ', 'pi').flat().map(h => h.r.layer));
assert.deepEqual([...layers], ['bjt'], 'chữ Pāli chỉ có bản BJT');
assert(Object.values(index.texts).flat().every(r => ['vi', 'bjt'].includes(r[1])), 'chỉ mục còn lớp chữ khác');

// 5. ký tự đặc biệt không làm hỏng việc tìm; chữ quá ngắn thì không tìm
for (const q of ['', ' ', 'a', '(', '[*', '\\', '“']) assert.equal(hits(q).length, 0, q);
assert(hits('bố (thí').length);

// 6. số ít và số nhiều tiếng Anh; hai ngôn ngữ đủ khoá như nhau
assert.equal(fmt(E.T.count, { p: 1, t: 1 }), '1 passage in 1 text');
assert.equal(fmt(E.T.count, { p: 2, t: 1 }), '2 passages in 1 text');
assert.equal(fmt(E.T.count, { p: 3, t: 2 }), '3 passages in 2 texts');
assert.equal(fmt(E.T.more, { n: 1 }), '1 more in this text');
assert.equal(fmt(E.T.more, { n: 12 }), '12 more in this text');
assert.equal(E.T.texts_one, 'Show 1 more text');
assert.equal(fmt(E.T.texts, { n: 34 }), 'Show more texts (34 left)');
assert.equal(fmt(E.T.none, { q: 'x', many: false, p: 'A' }), 'The exact word “x” was not found in the books available here: A.');
assert.equal(fmt(E.T.none, { q: 'x y', many: true, p: 'A' }), 'The exact phrase “x y” was not found in the books available here: A.');
assert.equal(fmt(S.T.none, { q: 'x', many: false, p: 'A' }), 'Không thấy đúng chữ “x” trong các sách A đang có.');
const keysOf = T => Object.keys(T).filter(k => !k.endsWith('_one'));
assert.deepEqual(keysOf(S.T), keysOf(E.T));

// 7. chỉ tải đúng tệp chỉ mục, không kèm chữ gõ; không dùng cú pháp mà Safari cũ không hiểu
const vinayaCalls = ['search.json', ...vinayaParts].map(n => 'http://x/vi/vinaya/' + n);
assert.deepEqual(calls, [...vinayaCalls, ...vinayaCalls]);
assert(!/sendBeacon|XMLHttpRequest|localStorage/.test(code) && !code.includes('(?<'));

// 7b. mỗi Tạng một chỉ mục: chưa chọn thì không tìm và không tải; chọn rồi thì tải đúng tệp của Tạng ấy, kết quả không lẫn nhau
assert.equal(S.search('tỳ khưu', '', 'sutta').flat().length, 0);
await S.load('sutta'); await S.load('sutta');
assert.deepEqual(calls.slice(2 * vinayaCalls.length), ['http://x/vi/sutta/search.json']);
assert(S.search('tỳ khưu', '', 'sutta').flat().every(h => h.r.pk === 'sutta') && hits('tỳ khưu').every(h => h.r.pk === 'vinaya'));
const kinds = Object.keys(JSON.parse(read('site/assets/search-index.json')).mb);
assert(kinds.includes('vinaya') && kinds.every(k => /^(?:vinaya|sutta|abhidhamma|(?:bjt|ms)\/[a-z]+)$/.test(k)));
// mọi phần trong tệp kê đều có tên trên nút, đủ mọi ngôn ngữ đang mở (tên ở i18n/<mã>.json, nhóm reader); không bày bộ chưa có
const reader = read('site/assets/reader.js');
const liveLangs = JSON.parse(read('site/assets/i18n/languages.json')).languages.filter(l => l.live).map(l => l.code);
const names = ['pitaka', 'nikaya'].map(n => liveLangs.map(c => JSON.parse(read('site/assets/i18n/' + c + '.json')).reader[n]));
assert(names.every(n => n.length === liveLangs.length));
for (const k of kinds) { const [a, b] = k.split('/'); assert(names[0].every(t => t[a]) && (!b || names[1].every(t => t[b])), k); }
// 7c. hai ấn bản Pāli: mỗi bộ một chỉ mục ở /pali/<ấn bản>/search/, mã bài có tên ấn bản đứng trước, lớp chữ đúng ấn bản
for (const [k, id] of [['bjt', 'bjt/dn-2-3'], ['ms', 'ms/dn16']]) {
  await S.load(k + '/dn');
  assert.equal(calls.at(-1), `http://x/pali/${k}/search/dn.json`);
  const found = S.search('appamādena sampādetha', '', k + '/dn')[0];
  assert(found.some(h => h.r.id === id) && found.every(h => h.r.layer === k));
  assert.equal(S.search('appamādena sampādetha', 'vi', k + '/dn').flat().length, 0);
}
// 7c-2. dấu Sinhala lạc chỗ trong nguồn (mn-2-5, tr. 588): chỉ mục bỏ dấu nên gõ chữ thường vẫn thấy, chỗ khớp đúng chữ đã gõ.
// Trên trang dấu còn nguyên, nên hàm tô chữ phải bỏ qua ô .stray khi nối chữ, nếu không mọi chỗ tô phía sau lệch đi.
await S.load('bjt/mn');
for (const [q, times] of [['mathileyyakā', 2], ['mathileyyakā brāhmaṇagahapatikā yena', 1]]) {
  const row = S.search(q, '', 'bjt/mn')[0].find(h => h.r.id === 'bjt/mn-2-5-1');
  assert(row && row.hit.length === times && row.hit.every(([a, b]) => row.r.text.slice(a, b) === q), q);
}
assert(reader.includes("closest('.fr,.la sup,.stray')"));
// bài đứng sau trong trang nhiều bài có mã riêng, để kết quả ghi đúng tên bài
assert(S.search('vatthūpamasuttaṃ', '', 'bjt/mn')[0].some(h => h.r.id === 'bjt/mn-1-1-6#mn-1-1-7'));
// Tương Ưng: trang của một phẩm có nhiều bài ngắn, kết quả thuộc đúng bài, kể cả bài đầu trang và bài có dải số
await S.load('bjt/sn');
assert(S.search('dīpasuttāni', '', 'bjt/sn')[0].some(h => h.r.id === 'bjt/sn-4-9-2-1#sn-4-9-2-73'));
assert(S.search('oghataraṇasuttaṃ', '', 'bjt/sn')[0].some(h => h.r.id === 'bjt/sn-1-1-1-1#sn-1-1-1-1'));
// Tăng Chi: bài không có tên cũng thuộc đúng bài; một nửa số bài của nguồn chỉ có số
await S.load('bjt/an');
assert(S.search('kālāmānaṃ nigamo', '', 'bjt/an')[0].some(h => h.r.id === 'bjt/an-3-2-2-5#an-3-2-2-5'));
assert(S.search('ekasaddampi samanupassāmi', '', 'bjt/an')[0].some(h => h.r.id === 'bjt/an-1-1-1#an-1-1-2'));
// Tiểu Bộ: tựa đứng ở cuối bài vẫn tìm ra đúng bài
await S.load('bjt/kn');
assert(S.search('mahākoṭṭhitattheragāthā', '', 'bjt/kn')[0].some(h => h.r.id === 'bjt/kn-thag-1-1-1#kn-thag-1-1-2'));
assert(S.search('manopubbaṅgamā dhammā', '', 'bjt/kn')[0].some(h => h.r.id === 'bjt/kn-dhp-1'));
assert(S.search('mahāvessantarajātaka', '', 'bjt/kn').flat().some(h => h.r.id.startsWith('bjt/kn-jat-22-10-')));
assert(S.search('sāriputtattherāpadāna', '', 'bjt/kn')[0].some(h => h.r.id === 'bjt/kn-ap-1-1-3'));
// Tiểu Bộ đủ năm sách cuối: chỉ mục chia nhiều tệp con, tải tệp chính rồi từng tệp con theo thứ tự, mã bài không đổi
const knParts = JSON.parse(read('site/pali/bjt/search/kn.json')).parts;
assert(knParts.length >= 2 && knParts.every(n => /^kn-\d+\.json$/.test(n)));
assert.deepEqual(calls.filter(u => /\/search\/kn/.test(u)), ['http://x/pali/bjt/search/kn.json', ...knParts.map(n => 'http://x/pali/bjt/search/' + n)]);
assert(S.search('ajitamāṇava pucchā', '', 'bjt/kn').flat().some(h => h.r.id.startsWith('bjt/kn-nc-0-')));
assert(S.search('sutamayañāṇaṃ', '', 'bjt/kn').flat().some(h => h.r.id === 'bjt/kn-ps-1-1-1'));
assert(S.search('desanāhāravibhaṅgo', '', 'bjt/kn').flat().some(h => h.r.id.startsWith('bjt/kn-nett-3-1-1')));
assert(S.search('ariyasaccappakāsanā', '', 'bjt/kn').flat().some(h => h.r.id === 'bjt/kn-petk-1'));
assert(S.search('kāmasuttaniddeso', '', 'bjt/kn').flat().some(h => h.r.id.startsWith('bjt/kn-mn-1-1')));
// Tạng Luật (bjt/vp, thư mục vinaya): tựa đứng ở cuối bài (Parivāra), bài cắt giữa chừng (Mahāvagga 1), chỉ mục chia hai tệp con
await S.load('bjt/vp');
assert.deepEqual(JSON.parse(read('site/pali/bjt/search/vp.json')).parts, ['vp-1.json', 'vp-2.json']);
assert(S.search('parimaṇḍalavaggo paṭhamo', '', 'bjt/vp').flat().some(h => h.r.id.startsWith('bjt/vp-pv-1-1-7-1#')));
assert(S.search('mahākkhandhakaṃ', '', 'bjt/vp').flat().some(h => h.r.id === 'bjt/vp-mv-1'));
assert(S.search('tena kho pana samayena aññataro māṇavako', '', 'bjt/vp').flat().some(h => h.r.id === 'bjt/vp-mv-1--2'));
assert(!S.search('------------', '', 'bjt/vp').flat().length);

// Tạng Thắng Pháp (bjt/ap, thư mục abhidhamma): đủ bảy bộ, chỉ mục chia ba tệp con, tìm thấy tựa cuối bài và chữ trong bài
await S.load('bjt/ap');
assert.deepEqual(JSON.parse(read('site/pali/bjt/search/ap.json')).parts, ['ap-1.json', 'ap-2.json', 'ap-3.json']);
assert(S.search('hetugocchakaṃ', '', 'bjt/ap').flat().some(h => h.r.id.startsWith('bjt/ap-dhs-1-1#')));
assert(S.search('saṅgahāsaṅgaha pada niddeso', '', 'bjt/ap').flat().some(h => h.r.id === 'bjt/ap-dhk-2'));
assert(S.search('hevatthīkathā', '', 'bjt/ap').flat().some(h => h.r.id.startsWith('bjt/ap-kvu-1-9')));
assert(S.search('uppattiṭṭhānavāro', '', 'bjt/ap').flat().some(h => h.r.id === 'bjt/ap-yam-7-1'));
assert(S.search('vitakkattikaṃ niṭṭhitaṃ', '', 'bjt/ap').flat().some(h => h.r.id === 'bjt/ap-pat-1-9--2'));
assert(!S.search('------------', '', 'bjt/ap').flat().length);

// 7d. tiếng Việt khớp trọn từng tiếng, đúng dấu đã gõ (Sư dặn 24/12/2026); so với phép đếm riêng, không dùng mã của search.js
const suttaRows = Object.values(JSON.parse(read('site/vi/sutta/search.json')).texts).flat().filter(r => r[1] === 'vi');
const has = (text, phrase) => ` ${text.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{N}]+/gu, ' ')} `.includes(` ${phrase} `);
const count = (phrase, f = x => x) => suttaRows.filter(r => has(f(r[2]), phrase)).length;
const vn = q => S.search(q, 'vi', 'sutta');
// "Thất giác chi" không có đúng cụm trong Kinh: bậc 0 trống, không còn đoạn "chịu … thật … Giác" của Kinh Suppavāsā ở bậc nào
assert.equal(count('thất giác chi'), 0);
assert.equal(vn('Thất giác chi')[0].length, 0);
assert(!vn('Thất giác chi').flat().some(h => h.r.id === 'kn-ud-2-8'));
assert(count('giác chi') > 0 && vn('giác chi')[0].length === count('giác chi'));
// "chi" không khớp "chịu", có dấu hay không dấu
for (const q of ['chi', 'chị', 'chịu']) for (const h of vn(q).flat()) for (const [a, b] of h.hit) assert.equal(fold(h.r.text.slice(a, b)), fold(q), q);
assert(vn('chi').flat().every(h => h.hit.every(([, b]) => !/[\p{L}\p{M}]/u.test(h.r.text[b] || ' '))));
// gõ có dấu: bậc 0 và 2 đúng dấu; sai dấu chỉ nằm ở bậc 1
for (const q of ['thất', 'giác ngộ', 'bố thí', 'đức phật']) {
  const t = vn(q);
  assert.equal(t[0].length, count(q), q);
  assert(t[1].every(h => !has(h.r.text, q) && has(fold(h.r.text), fold(q))), q);
}
assert(vn('phật tăng pháp')[2].every(h => ['phật', 'tăng', 'pháp'].every(w => has(h.r.text, w))));
// dấu rời (NFD) và chữ hoa cho cùng kết quả
assert.deepEqual(vn('GIÁC CHI'.normalize('NFD')).map(t => t.length), vn('giác chi').map(t => t.length));
// gõ không dấu vẫn tìm ra, gồm mọi đoạn đúng dấu
assert.equal(vn('giac chi')[0].length, count('giac chi', fold));
assert(vn('giac chi')[0].length >= count('giác chi') && vn('giac chi')[1].length === 0);
// chữ Pāli dài khớp cả khi đuôi từ đổi; chữ ngắn thì trọn từ; ṁ và ṃ là một
assert(S.search('bhikkh', 'pi', 'bjt/dn')[0].length > 100);
assert(S.search('chi', 'pi', 'bjt/dn')[0].every(h => h.hit.every(([, b]) => !/\p{L}/u.test(h.r.text[b] || ' '))));
assert.deepEqual(S.search('nibbānaṁ', '', 'ms/dn').map(t => t.length), S.search('nibbānaṃ', '', 'ms/dn').map(t => t.length));

// 8. mở kết quả: chữ khớp chỉ nhớ tạm trong sessionStorage, luôn có try/catch, lấy ra thì xoá trước rồi mới đọc; không ghi vào lựa chọn đã lưu
const temp = reader.split('\n').filter(l => l.includes('sessionStorage.'));
assert.equal(temp.length, 2);
assert(temp.every(l => /try \{[^}]*sessionStorage/.test(l) && l.includes('catch')));
const opened = temp.find(l => l.includes('getItem'));
assert(opened.indexOf('removeItem') > 0 && opened.indexOf('removeItem') < opened.indexOf('JSON.parse'));
const reveal = reader.slice(reader.indexOf('function reveal('), reader.indexOf('var pending'));
assert(reveal.length > 500 && !/put\(|localStorage|fetch\(/.test(reveal));

// 9. nhận mã bài từ địa chỉ: Cloudflare Pages bỏ đuôi .html, nên có hay không có đuôi đều phải nhận được
const idPattern = new RegExp(/var pm = \/(.+?)\/\.exec\(location\.pathname\)/.exec(reader)[1]);
for (const path of ['/vi/vinaya/bu-vb-5-2-1', '/vi/vinaya/bu-vb-5-2-1.html']) assert.equal(idPattern.exec(path)?.[1], 'bu-vb-5-2-1', path);
for (const path of ['/vi/sutta/kn-khp-1', '/vi/sutta/kn-khp-1.html']) assert.equal(idPattern.exec(path)?.[1], 'kn-khp-1', path);
for (const path of ['/vi/vinaya/', '/vi/sutta/', '/vi/', '/vi/privacy']) assert.equal(idPattern.exec(path), null, path);

// 10. dấu nối ẩn (U+00AD): tìm ra ba chỗ có thật ở tập 1 đến 3; chữ dán vào ô tìm có lẫn dấu ấy vẫn ra cùng kết quả
for (const [id, k, q] of [['bu-vb-3-8', 14, 'bhummajaka điều này thưa các ngài'], ['bu-vb-6-6-8', 3, 'nhân lý do ấy nhân sự kiện'], ['bu-vb-7-3', 15, 'nhân lý do ấy nhân sự kiện']]) {
  const h = S.search(q, 'vi')[0].find(x => x.r.id === id && x.r.k === k);
  assert(h && !h.r.text.includes('\u00ad'), id);
}
const plain = S.search('nhân lý do ấy', 'vi').map(t => t.length);
for (const q of ['nhân lý do \u00adấy', 'nh\u00adân lý\u00ad do ấy']) assert.deepEqual(S.search(q, 'vi').map(t => t.length), plain, 'dấu nối ẩn trong chữ gõ');
assert(!index.texts['bi-vb-4-5-10'].some(r => r[0] === 12), 'hàng chỉ có dấu nối ẩn không vào chỉ mục');
assert(reveal.includes("c === '\\u00ad'"), 'lúc tô chữ khớp cũng phải bỏ qua dấu nối ẩn trên trang');

// 11. ngắt âm tiết Pāli: đúng ranh giới, không để lẻ một chữ; dấu "-" chỉ vẽ bằng CSS, không ghi vào chữ của trang
const body = reader.slice(reader.indexOf('function syllables('), reader.indexOf('// Dấu "-" vẽ bằng CSS'));
const syllables = new Function(body + 'return syllables;')();
const split = w => { const at = [0, ...syllables(w), w.length]; return at.slice(1).map((e, i) => w.slice(at[i], e)).join('-'); };
for (const s of ['cī-va-ra-piṇ-ḍa-pā-ta-se-nā-sa-na-gi-lā-na-pac-ca-ya-bhe-saj-ja-pa-rik-khā-rā-naṃ', 'ut-ta-ri-ma-nus-sa-dham-mas-sa', 'saṅ-ghā-di-se-sa', 'pā-ṭi-de-sa-nī-ya', 'gan-tvā', 'saṃ-yut-ta', 'PĀ-RĀ-JI-KA', 'ani-ya-ta']) assert.equal(split(s.replace(/-/g, '')), s);
assert.equal(split('bha'), 'bha');
const hyphenate = reader.slice(reader.indexOf('function unhyphenate('), reader.indexOf('applyLayout(); if (pid) saveRow();'));
assert(hyphenate.length > 500 && !/\\u00ad|createTextNode|textContent|\.data =/.test(hyphenate));

console.log('ĐẠT');
