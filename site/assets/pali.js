// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Trang /pali/: đổi nhãn sang tiếng Anh khi địa chỉ có ?lang=en (hoặc mã ngôn ngữ dịch, kèm giao diện ngôn ngữ ấy), và ba cách hiện chữ (La-tinh, chữ bản địa, song song).
// Chữ bản địa dựng ngay trên trang từ bản La-tinh, chỉ khi người đọc bật; phông chữ cũng chỉ tải lúc ấy. Nạp sau pali-script.js, trước tk.js.
(function () {
  var R = document.documentElement, SRC = document.currentScript && document.currentScript.src;
  // ?lang=<mã trong i18n/languages.json>; trang tĩnh chỉ có nhãn Việt và Anh nên ngôn ngữ dịch bắt đầu từ nhãn Anh, còn chữ do tk.js dựng đã theo ngôn ngữ ấy
  var q = /[?&]lang=([a-z]{2,3}(?:-[a-z]{4})?)(?:&|$)/i.exec(location.search), L = q ? q[1].toLowerCase() : '', other = L !== '' && L !== 'en' && L !== 'vi', en = R.lang === 'en' || L === 'en' || other;
  // mã thư mục -> thuộc tính lang: chữ viết (zh-hant) viết hoa chữ đầu
  if (other) { R.lang = L.replace(/-(\w)/, function (m, c) { return '-' + c.toUpperCase(); }); R.setAttribute('data-ui', 'translated'); }
  var ls = document.querySelector('header .langs');
  function current() { document.querySelectorAll('.langs a').forEach(function (a) { if (a.lang.toLowerCase() === R.lang.toLowerCase()) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); }); }
  current();
  if (en) {
    ['aria-label', 'title', 'href'].forEach(function (k) {
      document.querySelectorAll('[data-en-' + k + ']').forEach(function (e) { e.setAttribute(k, e.getAttribute('data-en-' + k)); });
    });
    // Các liên kết tới trang Pāli khác giữ ngôn ngữ đang đọc; không lưu lựa chọn này trong trình duyệt
    var tag = '?lang=' + (other ? L : 'en');
    document.querySelectorAll('header .crumb a,main a[href]').forEach(function (a) {
      var h = a.getAttribute('href'); if (!/^(?:#|\?|https?:)/.test(h) && !/lang=/.test(h)) a.setAttribute('href', h.replace(/(#.*)?$/, tag + '$1'));
    });
  }
  // Nhóm ngôn ngữ thêm các bản dịch đang mở để tk.js dựng đủ danh sách (hộp xổ xuống đọc lại nhóm này mỗi lần mở)
  if (ls && SRC) fetch(new URL('i18n/languages.json', SRC)).then(function (r) { return r.ok ? r.json() : null; }).then(function (c) {
    if (!c) return;
    c.languages.forEach(function (x) {
      if (!x.live || ls.querySelector('[hreflang="' + x.hreflang + '"]')) return;
      var sep = document.createElement('i'); sep.textContent = '|'; ls.appendChild(sep);
      var a = document.createElement('a'); a.href = '?lang=' + x.code; a.setAttribute('hreflang', x.hreflang); a.lang = x.hreflang; a.textContent = x.badge; ls.appendChild(a);
    });
    current();
    // Trang chủ, Bảo mật, Kết tập đã có bản dịch: đổi thư mục en thành thư mục của ngôn ngữ đang đọc
    if (other && c.languages.some(function (x) { return x.live && x.code === L; })) document.querySelectorAll('[data-en-href]').forEach(function (e) {
      e.setAttribute('href', e.getAttribute('href').replace(/(^|\/)en\//, '$1' + L + '/'));
    });
  }).catch(function () {});
  // Nhãn tĩnh của trang (khung, đầu đề, nút) đổi sang ngôn ngữ đang đọc theo bảng i18n/pali/<mã>.json; tên Pāli trên đường dẫn giữ nguyên
  if (other && SRC) fetch(new URL('i18n/pali/' + L + '.json', SRC)).then(function (r) { return r.ok ? r.json() : null; }).then(function (T) {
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
