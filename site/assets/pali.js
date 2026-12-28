// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Trang /pali/: đổi nhãn sang tiếng Anh khi địa chỉ có ?lang=en (hoặc zh-hant, zh-hans, kèm giao diện tiếng Hoa), và ba cách hiện chữ (La-tinh, chữ bản địa, song song).
// Chữ bản địa dựng ngay trên trang từ bản La-tinh, chỉ khi người đọc bật; phông chữ cũng chỉ tải lúc ấy. Nạp sau pali-script.js, trước tk.js.
(function () {
  var R = document.documentElement, SRC = document.currentScript && document.currentScript.src;
  // ?lang=en, ?lang=zh-hant, ?lang=zh-hans; trang tĩnh chỉ có nhãn Việt và Anh nên bản Hoa dùng nhãn Anh, còn chữ do tk.js dựng đã theo tiếng Hoa
  var q = /[?&]lang=(en|zh-hant|zh-hans)(?:&|$)/i.exec(location.search), L = q ? q[1].toLowerCase() : '', zh = L.indexOf('zh') === 0, en = R.lang === 'en' || zh;
  if (zh) R.lang = L === 'zh-hant' ? 'zh-Hant' : 'zh-Hans';
  // Nhóm ngôn ngữ thêm hai bản Hoa để tk.js dựng đủ bốn mục trong danh sách
  var ls = document.querySelector('header .langs');
  if (ls && !ls.querySelector('[hreflang="zh-Hant"]')) {
    [['zh-Hant', 'zh-hant', '繁'], ['zh-Hans', 'zh-hans', '简']].forEach(function (x) {
      var sep = document.createElement('i'); sep.textContent = '|'; ls.appendChild(sep);
      var a = document.createElement('a'); a.href = '?lang=' + x[1]; a.setAttribute('hreflang', x[0]); a.lang = x[0]; a.textContent = x[2]; ls.appendChild(a);
    });
  }
  document.querySelectorAll('.langs a').forEach(function (a) { if (a.lang.toLowerCase() === R.lang.toLowerCase()) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
  if (en) {
    ['aria-label', 'title', 'href'].forEach(function (k) {
      document.querySelectorAll('[data-en-' + k + ']').forEach(function (e) {
        var v = e.getAttribute('data-en-' + k);
        // Trang chủ, Bảo mật, Kết tập đã có bản Hoa: đổi thư mục en thành zh-hant hoặc zh-hans
        if (zh && k === 'href') v = v.replace(/(^|\/)en\//, '$1' + L + '/');
        e.setAttribute(k, v);
      });
    });
    // Các liên kết tới trang Pāli khác giữ ngôn ngữ đang đọc; không lưu lựa chọn này trong trình duyệt
    var tag = '?lang=' + (zh ? L : 'en');
    document.querySelectorAll('header .crumb a,main a[href]').forEach(function (a) {
      var h = a.getAttribute('href'); if (!/^(?:#|\?|https?:)/.test(h) && !/lang=/.test(h)) a.setAttribute('href', h.replace(/(#.*)?$/, tag + '$1'));
    });
  }
  // Nhãn tĩnh của trang (khung, đầu đề, nút) đổi sang chữ Hoa theo bảng i18n/pali/<mã>.json; tên Pāli trên đường dẫn giữ nguyên
  if (zh && SRC) fetch(new URL('i18n/pali/' + L + '.json', SRC)).then(function (r) { return r.ok ? r.json() : null; }).then(function (T) {
    if (!T) return;
    function tr(s) {
      var nums = [], key = s.replace(/\s+/g, ' ').trim().replace(/\d+(?:,\d{3})*/g, function (n) { nums.push(n); return '{n}'; }), out = T.text[key], i = 0, k;
      if (out !== undefined) return out.replace(/\{n\}/g, function () { return nums[i++]; });
      for (k in T.suffix) if (key.slice(-k.length) === k) return s.replace(k, T.suffix[k]);
      return s;
    }
    document.querySelectorAll('.le').forEach(function (e) {
      if (e.children.length) return;
      var v = tr(e.textContent); if (v !== e.textContent) { e.textContent = v; e.lang = R.lang; }
    });
    ['aria-label', 'title'].forEach(function (k) {
      document.querySelectorAll('[data-en-' + k + ']').forEach(function (e) { e.setAttribute(k, tr(e.getAttribute(k))); });
    });
  }).catch(function () {});
  var art = document.querySelector('.read.pr[data-script-code]'), bar = document.querySelector('.segr'), P = window.tkPali;
  if (!art || !bar || !P) return;
  var code = art.getAttribute('data-script-code'), mymr = code === 'pi-Mymr', KEY = 'tk-script', built = false;
  var convert = mymr ? P.myanmar : P.toSinhala, letters = /[\u1000-\u109f]/;
  // Chữ Myanmar bọc từng từ, kèm dấu câu dính liền, để dòng không gãy giữa cụm chữ chồng
  function put(node, text) {
    if (!mymr) { node.data = text; return; }
    var f = document.createDocumentFragment();
    text.split(/(\s+|—)/).forEach(function (w) {
      if (!w) return;
      if (!letters.test(w)) { f.appendChild(document.createTextNode(w)); return; }
      var s = document.createElement('span'); s.className = 'mw'; s.textContent = w; f.appendChild(s);
    });
    node.parentNode.replaceChild(f, node);
  }
  function native(la) {
    var na = la.cloneNode(true), given = la.getAttribute('data-native'), list = given && JSON.parse(given), at = 0, nodes = [], n;
    na.className = 'na'; na.lang = code; na.removeAttribute('data-native'); if (na.id) na.removeAttribute('id');
    na.querySelectorAll('.sy,.stray').forEach(function (e) { e.remove(); });
    na.querySelectorAll('[id]').forEach(function (e) { e.removeAttribute('id'); });
    na.normalize();
    var w = document.createTreeWalker(na, NodeFilter.SHOW_TEXT);
    while ((n = w.nextNode())) nodes.push(n);
    nodes.forEach(function (t) {
      if (!t.data.trim() || t.parentNode.closest('sup')) return;
      put(t, list ? list[at++] || '' : convert(t.data));
    });
    return na;
  }
  function build() {
    if (built) return; built = true;
    var all = [].slice.call(art.querySelectorAll('.la')), made = all.map(native);
    all.forEach(function (la, i) { la.parentNode.insertBefore(made[i], la.nextSibling); });
    // Tên bài: bỏ số thứ tự và chữ "tiếp"
    var h = art.querySelector('h1'), nt = art.querySelector('.nt'), name = (h.querySelector('.lv') || h).textContent.replace(/^[\d.\s]+/, '').replace(/\s*\(.*$/, ''), box = document.createTextNode(name.toLowerCase());
    nt.textContent = ''; nt.appendChild(box); put(box, convert(box.data)); nt.hidden = false;
    art.classList.add('two');
  }
  var buttons = [].slice.call(bar.querySelectorAll('button[data-v]'));
  function apply(v) {
    if (v !== 'latn') build();
    if (v === 'latn') R.removeAttribute('data-script'); else R.setAttribute('data-script', v);
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === v)); });
  }
  buttons.forEach(function (b) {
    b.addEventListener('click', function () {
      // Giữ đoạn đang đọc ở nguyên chỗ khi đổi cách hiện
      var keep = window.scrollY > 0 && [].slice.call(art.querySelectorAll('.rw,.fn')).filter(function (e) { return e.getBoundingClientRect().bottom > 48; })[0], y = keep && keep.getBoundingClientRect().top;
      P.choose(b.getAttribute('data-v'));
      if (keep) window.scrollBy({ top: keep.getBoundingClientRect().top - y, behavior: 'instant' });
    });
  });
  P.show = apply;   // reader.js tạm đổi cách hiện khi mở từ kết quả tìm, không lưu
  // Đổi cách hiện chữ và nhớ lại; mặc định (Chỉ La-tinh) thì không giữ khoá nào. Nhập và Khôi phục cài đặt (reader.js) cũng gọi hàm này.
  P.choose = function (v) {
    try { if (v === 'latn') localStorage.removeItem(KEY); else localStorage.setItem(KEY, v); } catch (e) { /* không cho lưu thì chỉ dùng trong lần xem này */ }
    apply(v);
  };
  apply(R.getAttribute('data-script') || 'latn'); bar.hidden = false;
})();
