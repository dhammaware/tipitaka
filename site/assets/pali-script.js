/* Chuyển chữ Pāli La-tinh sang chữ Myanmar và chữ Sinhala ngay trong trình duyệt. Bản La-tinh trên trang luôn là bản gốc.
   Hai bảng giống hệt tools/pali_myanmar.py (pali-myanmar-v1) và phép chuyển ngược của tools/bjt_translit.py; đổi một bên thì đổi cả hai. Kiểm: tools/test_pali_script.mjs.
   Không dùng phép nhìn lui trong biểu thức: Safari trước 16.4 không đọc được cả tệp. */
(function () {
  function zip(a, b) { var o = {}; a.split(' ').forEach(function (k, i) { o[k] = b.split(' ')[i]; }); return o; }
  var CONS = 'k kh g gh ṅ c ch j jh ñ ṭ ṭh ḍ ḍh ṇ t th d dh n p ph b bh m y r l v s h ḷ', VOWELS = 'a ā i ī u ū e o';
  var MC = zip(CONS, 'က ခ ဂ ဃ င စ ဆ ဇ ဈ ဉ ဋ ဌ ဍ ဎ ဏ တ ထ ဒ ဓ န ပ ဖ ဗ ဘ မ ယ ရ လ ဝ သ ဟ ဠ'), MV = zip(VOWELS, 'အ အာ ဣ ဤ ဥ ဦ ဧ ဩ');
  var AA = '\u102C', TALL_AA = '\u102B', MS = { a: '', 'ā': AA, i: '\u102D', 'ī': '\u102E', u: '\u102F', 'ū': '\u1030', e: '\u1031', o: '\u1031' + AA };
  // y, r, v, h đứng sau phụ âm khác thì viết bằng dấu kèm, không chồng chữ
  var MEDIAL = { y: '\u103B', r: '\u103C', v: '\u103D', h: '\u103E' }, STACK = '\u1039', ASAT = '\u103A', KINZI = '\u1004\u103A\u1039';
  // Cụm phụ âm đi với dấu aa cao
  var TALL = ['က္ခ', 'ခ', 'ဂ', 'ဂ္ဂ', 'င်္ခ', 'င်္ဂ', 'ဒ', 'ဒ္ဒ', 'ဒ္ဓ', 'ဒွ', 'ပ', 'ပ္ပ', 'မ္ပ', 'ဝ'];
  var WORD = /[a-zāīūṅñṭḍṇḷṃṁ]+/gi, TOKEN = /kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgṅcjñṭḍṇtdnpbmyrlvshḷ]|[aāiīuūeo]|ṃ/g;
  function cluster(c, vowel) {
    var out, rest;
    if (c[0] === 'ṅ' && c.length > 1 && !MEDIAL[c[1]]) { out = KINZI + MC[c[1]]; rest = c.slice(2); }
    else if (c[0] === 'ñ' && c[1] === 'ñ') { out = '\u100A'; rest = c.slice(2); }
    else if (c[0] === 's' && c[1] === 's') { out = '\u103F'; rest = c.slice(2); }
    else { out = MC[c[0]]; rest = c.slice(1); }
    rest.forEach(function (x) { out += MEDIAL[x] || STACK + MC[x]; });
    if (vowel == null) return out + ASAT;
    return out + (TALL.indexOf(out) < 0 ? MS[vowel] : MS[vowel].replace(AA, TALL_AA));
  }
  // Một chữ. Có chữ cái ngoài bảng Pāli (chữ Anh lẫn trong nguồn) thì để nguyên, không đoán.
  function myanmarWord(word) {
    var w = word.toLowerCase().replace(/ṁ/g, 'ṃ'), t = w.match(TOKEN) || [], out = '', i = 0, j;
    if (t.join('') !== w) return word;
    while (i < t.length) {
      if (!MC[t[i]]) { out += t[i] === 'ṃ' ? '\u1036' : MV[t[i]]; i++; continue; }
      for (j = i; j < t.length && MC[t[j]]; j++);
      var v = j < t.length && t[j] !== 'ṃ' ? t[j] : null;
      out += cluster(t.slice(i, j), v); i = j + (v == null ? 0 : 1);
    }
    return out;
  }
  function toMyanmar(s) { return s.normalize('NFC').replace(WORD, myanmarWord); }
  // Dấu câu chỉ đổi ở lớp hiển thị: phẩy thành ၊, chấm thành ။. Dấu ngay sau chữ số ("1.", "1059, 1077") và chuỗi ".." giữ nguyên.
  function punctuate(s) {
    return s.replace(/[,.]/g, function (c, i) {
      var prev = s.charAt(i - 1);
      if (/\d/.test(prev)) return c;
      if (c === ',') return '၊';
      return prev === '.' || s.charAt(i + 1) === '.' ? c : '။';
    });
  }
  // Chữ Sinhala viết bằng mã \u: tools/test_bjt_publish.py chặn mọi chữ Sinhala trong site/ ngoài trang BJT được phép
  var SC = zip(CONS, '\u0D9A \u0D9B \u0D9C \u0D9D \u0D9E \u0DA0 \u0DA1 \u0DA2 \u0DA3 \u0DA4 \u0DA7 \u0DA8 \u0DA9 \u0DAA \u0DAB \u0DAD \u0DAE \u0DAF \u0DB0 \u0DB1 \u0DB4 \u0DB5 \u0DB6 \u0DB7 \u0DB8 \u0DBA \u0DBB \u0DBD \u0DC0 \u0DC3 \u0DC4 \u0DC5'), SV = zip(VOWELS, '\u0D85 \u0D86 \u0D89 \u0D8A \u0D8B \u0D8C \u0D91 \u0D94');
  var SS = { a: '', 'ā': '\u0DCF', i: '\u0DD2', 'ī': '\u0DD3', u: '\u0DD4', 'ū': '\u0DD6', e: '\u0DD9', o: '\u0DDC', 'æ': '\u0DD0', 'ē': '\u0DDA' }; // æ, ē chỉ có trong hai chú thích của nguồn
  var SYL = new RegExp('(' + CONS.split(' ').sort(function (a, b) { return b.length - a.length; }).join('|') + ')([aāiīuūeoæē])?|[aāiīuūeo]|ṃ', 'g');
  // Dựng lại chữ Sinhala của nguồn BJT từ bản La-tinh do máy chuyển. Chỗ dựng không đúng từng chữ thì trang mang sẵn chữ gốc, không gọi hàm này.
  function toSinhala(s) {
    return s.normalize('NFC').replace(SYL, function (m, c, v) { return c ? SC[c] + (v ? SS[v] : '\u0DCA') : m === 'ṃ' ? '\u0D82' : SV[m]; });
  }
  window.tkPali = { toMyanmar: toMyanmar, punctuate: punctuate, toSinhala: toSinhala, myanmar: function (s) { return punctuate(toMyanmar(s)); } };
})();
