// Hộp "Cài đặt đọc", ô tìm Spotlight (lọc cục bộ trên danh mục bài) và công tắc bố cục Cột | Thẻ | Đơn.
// Mọi thứ chạy trong trình duyệt; lựa chọn chỉ lưu ở bộ nhớ cục bộ của trình duyệt (xem Chính sách mục 2); không gọi máy chủ nào ngoài tệp tĩnh tree.json.
(function () {
  var R = document.documentElement, tk = window.tk, wrap = document.querySelector('header.top .wrap');
  if (!tk || !wrap || typeof HTMLDialogElement !== 'function') return;
  // Chữ giao diện nằm ở i18n/<mã>.json, nhóm "reader"; vi chỉ là cờ cho phần đường dẫn và tiêu đề (trang đang đọc bằng tiếng Việt)
  var vi = tk.code === 'vi', T = tk.N.reader;
  var KEYS = { skin: 'dw-skin', zoom: 'dw-zoom', font: 'dw-font', layout: 'tk-layout' };
  var SK = tk.S, FO = ['serif', 'sans', 'system'], LY = ['cols', 'tabs', 'single'], DEF = { skin: 'auto', zoom: '0', font: 'serif', layout: 'cols' };
  var okStore = true, cur = {};
  function get(k) { try { var v = localStorage.getItem(KEYS[k]); return v === null ? DEF[k] : v; } catch (e) { okStore = false; return DEF[k]; } }
  function put(k, v) { cur[k] = v; try { localStorage.setItem(KEYS[k], v); } catch (e) { okStore = false; } }
  function drop(k) { delete cur[k]; try { localStorage.removeItem(KEYS[k]); } catch (e) { okStore = false; } }
  ['skin', 'zoom', 'font', 'layout'].forEach(function (k) { cur[k] = get(k); });
  // Bộ chữ Pāli của các trang /pali/: Chỉ La-tinh là mặc định và không giữ khoá. Trang Pāli đổi ngay, trang khác chỉ ghi lại lựa chọn.
  var SC = ['latn', 'natv', 'both'];
  function getScript() { var v = null; try { v = localStorage.getItem('tk-script'); } catch (e) { v = document.documentElement.getAttribute('data-script'); } return SC.indexOf(v) < 0 ? 'latn' : v; }
  function putScript(v) {
    if (window.tkPali && tkPali.choose) { tkPali.choose(v); return; }
    try { if (v === 'latn') localStorage.removeItem('tk-script'); else localStorage.setItem('tk-script', v); } catch (e) { okStore = false; }
  }
  try { localStorage.removeItem('tk-pali'); } catch (e) { }   // lựa chọn bản Pāli cũ, trang không còn dùng
  if (SK.indexOf(cur.skin) < 0) cur.skin = DEF.skin; if (FO.indexOf(cur.font) < 0) cur.font = DEF.font; if (LY.indexOf(cur.layout) < 0) cur.layout = DEF.layout; if (!/^[0-3]$/.test(cur.zoom)) cur.zoom = DEF.zoom;
  var bi = document.querySelector('.read.bi'), vo = document.querySelector('.read.vo'), pr = document.querySelector('.read.pr'), pane = 'vn';

  // ---- dựng nhanh phần tử, chữ luôn đưa vào bằng textContent ----
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function btn(cls, label, txt) { var b = el('button', cls, txt); b.type = 'button'; if (label) b.setAttribute('aria-label', label); return b; }
  function svg(path) { var s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('width', '20'); s.setAttribute('height', '20'); s.setAttribute('aria-hidden', 'true'); s.innerHTML = path; return s; }
  var uid = 0;
  function info(text, label) {
    var id = 'rd-i' + (++uid), b = btn('ibtn', T.il + label, 'i'), t = el('div', 'itip', text);
    b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', id); t.id = id; t.hidden = true;
    return { b: b, t: t };
  }
  function section(title, tip) {
    var s = el('section', 'rd-s'), h = el('h3', 'rd-h3'), i = info(tip, title);
    h.appendChild(el('span', null, title)); h.appendChild(i.b); s.appendChild(h); s.appendChild(i.t); return s;
  }
  function dlg(cls) {
    var d = el('dialog', 'rd ' + cls);
    d.addEventListener('click', function (e) { if (e.target === d) d.close(); });   // bấm ra ngoài thì đóng
    document.body.appendChild(d); return d;
  }

  // ---- bài đã lưu và bài đọc gần đây: chỉ mã bài, không ngày giờ, không đếm; trình duyệt chặn lưu thì giữ tạm trong biến ----
  var LK = { saved: 'tk-saved', recent: 'tk-recent' }, RON = 'tk-recent-on', MAX = { saved: 200, recent: 20 }, mem = { saved: [], recent: [] }, ronMem = false, okList = true;
  function clean(a, max) { var out = []; if (Array.isArray(a)) a.forEach(function (x) { if (typeof x === 'string' && /^(?:(?:bjt|ms)\/)?[a-z0-9-]{1,64}$/.test(x) && out.indexOf(x) < 0 && out.length < max) out.push(x); }); return out; }
  // không ghi được thì chuyển sang giữ tạm, mang theo những gì còn đọc được để không mất danh sách cũ
  function fallback(skip) { if (!okList) return; ['saved', 'recent'].forEach(function (k) { if (k !== skip) mem[k] = lget(k); }); ronMem = ronMem || ron(); okList = false; }
  function lget(k) {
    if (!okList) return mem[k].slice();
    var v; try { v = localStorage.getItem(LK[k]); } catch (e) { okList = false; return mem[k].slice(); }
    try { return clean(JSON.parse(v || '[]'), MAX[k]); } catch (e) { return []; }
  }
  function lput(k, a) { mem[k] = a; if (!okList) return; try { if (a.length) localStorage.setItem(LK[k], JSON.stringify(a)); else localStorage.removeItem(LK[k]); } catch (e) { fallback(k); } }
  function ron() { if (!okList) return ronMem; try { return localStorage.getItem(RON) === '1'; } catch (e) { okList = false; return ronMem; } }
  function setRon(o) { ronMem = o; try { if (o) localStorage.setItem(RON, '1'); else localStorage.removeItem(RON); } catch (e) { fallback(); ronMem = o; } if (!o) lput('recent', []); else noteRead(); }
  var pm = /\/(?:vinaya|sutta|abhidhamma)\/([a-z0-9-]+)(?:\.html)?$/.exec(location.pathname), ed = (/\/pali\/(bjt|ms)\//.exec(location.pathname) || [])[1], pid = (bi || vo || ed) && pm && pm[1] !== 'index' ? (ed ? ed + '/' : '') + pm[1] : null, svSync = function () {};
  function noteRead() { if (pid) lput('recent', [pid].concat(lget('recent').filter(function (x) { return x !== pid; })).slice(0, MAX.recent)); }
  if (ron()) noteRead();
  function saveRow() {
    var src = (bi || vo || pr).querySelector('p.src'); if (!src) return;
    var many = document.querySelector('.pr .ut,.vo h2[id^="s"]'), name = many ? T.svP : T.sv;      // trang có từ hai bài: nút lưu cả trang
    var row = el('div', 'svr ui'), b = btn('btn sv'), t = el('span'), i = info(many ? T.i.svP : T.i.sv, name), v = btn('sv-l', null, T.svl), n = el('p', 'rd-note'); n.setAttribute('role', 'status');
    b.appendChild(svg('<path d="M6 4h12v17l-6-4.5L6 21z"/>')); b.appendChild(t);
    svSync = function () { var on = lget('saved').indexOf(pid) >= 0; t.textContent = on ? T.svd : name; b.setAttribute('aria-pressed', String(on)); v.hidden = !on; };
    b.addEventListener('click', function () {
      var a = lget('saved'), k = a.indexOf(pid); n.textContent = '';
      if (k >= 0) a.splice(k, 1); else if (a.length >= MAX.saved) { n.textContent = T.full; return; } else a.unshift(pid);
      lput('saved', a); svSync(); if (!okList) n.textContent = T.noL;
    });
    v.addEventListener('click', function (e) { e.stopPropagation(); openSpot(); });
    row.appendChild(b); row.appendChild(i.b); row.appendChild(v);
    // Màn hình hẹp: hộp (i) mở ra thì chừa chỗ dưới hàng nút, để không che "Ấn bản khác" và các nút bên dưới; đóng thì trả lại như cũ
    new MutationObserver(function () {
      row.style.marginBottom = ''; if (!i.b.classList.contains('on') || !matchMedia('(max-width:560px)').matches) return;
      var tip = document.getElementById('info-tip'), need = tip ? tip.getBoundingClientRect().bottom - row.getBoundingClientRect().bottom + 10 : 0;
      if (tip && tip.getBoundingClientRect().top > i.b.getBoundingClientRect().top && need > 14) row.style.marginBottom = need / (parseFloat(getComputedStyle(document.getElementById('main')).zoom) || 1) + 'px';
    }).observe(i.b, { attributes: true, attributeFilter: ['class'] });
    var at = src.nextElementSibling && src.nextElementSibling.classList.contains('itip') ? src.nextElementSibling : src;
    [row, i.t, n].reduce(function (p, x) { p.parentNode.insertBefore(x, p.nextSibling); return x; }, at); svSync();
  }

  // ---- áp dụng bố cục ----
  function applyLayout() {
    if (cur.layout === 'cols') R.removeAttribute('data-layout'); else R.setAttribute('data-layout', cur.layout);
    R.setAttribute('data-pane', pane);
    var old = document.querySelector('.ptabs'); if (old) old.remove();
    if (!bi || cur.layout !== 'tabs') return;
    var bar = el('div', 'ptabs'); bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', T.tabsLab);
    [['pl', T.tabs[0]], ['vn', T.tabs[1]]].forEach(function (x) {
      var b = btn('rd-o', null, x[1]); b.setAttribute('aria-pressed', String(pane === x[0]));
      b.addEventListener('click', function () { pane = x[0]; R.setAttribute('data-pane', pane); hyphenate(); bar.querySelectorAll('button').forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); }); });
      bar.appendChild(b);
    });
    var first = bi.querySelector('.rw'); if (first) first.parentNode.insertBefore(bar, first); else bi.appendChild(bar);
  }
  function applyAll() { tk.set({ skin: cur.skin, zoom: cur.zoom, font: cur.font }); applyLayout(); hyphenate(); }

  // ---- ngắt âm tiết: chữ Pāli rộng hơn cột thì xuống dòng ở ranh giới âm tiết, có dấu "-" ----
  // Trả về các vị trí được ngắt trong từ. Một phụ âm giữa hai nguyên âm theo âm sau; cụm phụ âm chừa phụ âm cuối (hoặc cặp như tv, tr) cho âm sau; mỗi bên còn ít nhất hai chữ.
  function syllables(word) {
    var units = word.toLowerCase().match(/[kgcjṭḍtdpbḷ]h|./gu) || [], vowel = /^[aāiīuūeo]$/, out = [], pos = 0, last = -1, starts = units.map(function (u) { var p = pos; pos += u.length; return p; });
    units.forEach(function (u, i) {
      if (!vowel.test(u)) return;
      if (last >= 0) { var n = i - last - 1, at = starts[n < 2 ? i - n : i - (n > 2 && /^[yrvl]$/.test(units[i - 1]) ? 2 : 1)]; if (at > 1 && word.length - at > 1) out.push(at); }
      last = i;
    });
    return out;
  }
  // Dấu "-" vẽ bằng CSS (span.sy::after), chữ trong trang không đổi: sao chép, tìm và tô chữ khớp vẫn ra từ nguyên
  function unhyphenate() { document.querySelectorAll('.read .sy').forEach(function (e) { var p = e.parentNode; e.remove(); p.normalize(); }); }
  function hyphenate() {
    var box = bi || vo || pr; if (!box) return;
    unhyphenate();
    var w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT), r = document.createRange(), found = [], n, m, re = /\p{L}{9,}/gu;
    while ((n = w.nextNode())) {
      if (n.data.length < 9 || n.parentNode.closest('.ui,button,a,code,.na,.nt')) continue;      // địa chỉ, mã không ngắt kiểu này
      for (re.lastIndex = 0; (m = re.exec(n.data));) { r.setStart(n, m.index); r.setEnd(n, m.index + m[0].length); var q = r.getClientRects(); if (q.length > 1 && q[0].top !== q[q.length - 1].top) found.push([n, m.index, m[0]]); }
    }
    // đi từ cuối lên để vị trí của các từ đứng trước không lệch
    found.reverse().forEach(function (f) { syllables(f[2]).reverse().forEach(function (k) { f[0].splitText(f[1] + k); f[0].parentNode.insertBefore(el('span', 'sy'), f[0].nextSibling); }); });
  }
  applyLayout(); if (pid) saveRow();
  if (bi || vo || pr) {
    var seen = 0, later = 0;
    if (window.ResizeObserver) new ResizeObserver(function (e) { var x = Math.round(e[0].contentRect.width); if (x === seen) return; seen = x; clearTimeout(later); later = setTimeout(hyphenate, 120); }).observe(bi || vo || pr);
    if (document.fonts) document.fonts.ready.then(hyphenate);
  }

  // ---- mở từ kết quả tìm: tới đúng đoạn, tô chữ khớp; nhớ tạm trong sessionStorage và xoá ngay khi đọc ----
  var undo = null;
  function reveal(h) {
    if (undo) undo();
    var row = document.getElementById('k' + h.k), box = row && row.querySelector(ed ? '.la' : h.layer === 'vi' ? '.vn' : '.pl'); if (!box) return;
    unhyphenate();
    var was = ed && R.getAttribute('data-script') === 'natv'; if (was) tkPali.show('both');   // đang ẩn chữ La-tinh thì tạm hiện để thấy chữ khớp
    var oldPane = pane, newPane = pane = h.layer === 'vi' ? 'vn' : 'pl'; applyLayout();
    // nối chữ của các nút thành một chuỗi giống chỉ mục: bỏ số chú thích, bỏ dấu nối ẩn, gộp khoảng trắng; nhớ chỗ của từng ký tự
    var s = '', at = [], n, w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT);
    while ((n = w.nextNode())) { if (n.parentNode.closest('.fr,.la sup,.stray')) continue; for (var i = 0; i < n.data.length; i++) { var c = /\s/.test(n.data[i]) ? ' ' : n.data[i]; if (c === '\u00ad' || c === ' ' && s.slice(-1) === ' ') continue; s += c; at.push([n, i]); } }
    var cut = [], from = 0, marks = [];
    h.words.forEach(function (x) { var p = s.indexOf(x, from); if (p < 0) return; from = p + x.length; for (var j = p; j < from; j++) { var l = cut[cut.length - 1]; if (l && l.n === at[j][0] && l.b === at[j][1]) l.b++; else cut.push({ n: at[j][0], a: at[j][1], b: at[j][1] + 1 }); } });
    cut.reverse().forEach(function (r) { var g = document.createRange(), m = el('mark'); g.setStart(r.n, r.a); g.setEnd(r.n, r.b); g.surroundContents(m); marks.unshift(m); });
    var bar = el('div', 'hit ui'), x = btn('hit-x', null, T.hitOff), inf = info(T.hitI, T.hit); bar.appendChild(el('span', 'hit-t', bi && cur.layout === 'tabs' && newPane !== oldPane ? T.hitPane[newPane === 'pl' ? 0 : 1] : T.hit)); bar.appendChild(inf.b); bar.appendChild(x);
    bar.appendChild(inf.t); row.parentNode.insertBefore(bar, row); row.classList.add('hit-on'); hyphenate();
    undo = function () { unhyphenate(); marks.forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); m.remove(); p.normalize(); }); bar.remove(); row.classList.remove('hit-on'); if (was) tkPali.show('natv'); if (pane !== oldPane && pane === newPane) { pane = oldPane; applyLayout(); } hyphenate(); undo = null; };
    x.addEventListener('click', function () { undo(); row.tabIndex = -1; row.focus({ preventScroll: true }); row.scrollIntoView({ block: 'nearest' }); });
    // đoạn ngắn: đặt giữa màn hình; đoạn dài: đưa dải lên đầu, trừ khi chữ khớp nằm quá xa bên dưới
    function go() { var m = marks[0] || row, top = bar.getBoundingClientRect().top; if (row.getBoundingClientRect().bottom - top < innerHeight * 0.7) bar.scrollIntoView({ block: 'center' }); else if (m.getBoundingClientRect().bottom - top < innerHeight - 120) bar.scrollIntoView({ block: 'start' }); else m.scrollIntoView({ block: 'center' }); }
    go();
    // cây thư mục và phông chữ tải xong làm bài dài ra: giữ đoạn ở giữa màn hình trong 3 giây đầu, thôi ngay khi người đọc chạm hay cuộn
    if (window.ResizeObserver) { var ro = new ResizeObserver(go), ev = ['wheel', 'touchstart', 'pointerdown', 'keydown'], stop = function () { ro.disconnect(); ev.forEach(function (t) { removeEventListener(t, stop); }); }; ro.observe(bi || vo || pr); ev.forEach(function (t) { addEventListener(t, stop, { passive: true }); }); setTimeout(stop, 3000); }
  }
  var pending = null; try { var raw = sessionStorage.getItem('tk-hit'); sessionStorage.removeItem('tk-hit'); pending = JSON.parse(raw); } catch (e) { pending = null; }
  if (pending && pending.id === pid && location.hash === "#k" + pending.k && Array.isArray(pending.words)) { if (document.readyState === "complete") reveal(pending); else addEventListener("load", function () { reveal(pending); }); }

  // ---- hộp Cài đặt đọc ----
  var sd = null, sdSync = function () {};
  function buildSettings() {
    var d = dlg('rd-set'); d.setAttribute('aria-labelledby', 'rd-t');
    var hd = el('div', 'rd-hd'), t = el('h2', null, T.set); t.id = 'rd-t'; var x = btn('btn', T.close); x.appendChild(svg('<path d="M6 6l12 12M18 6 6 18"/>')); x.addEventListener('click', function () { d.close(); });
    hd.appendChild(t); hd.appendChild(x); d.appendChild(hd);
    var body = el('div', 'rd-b'); d.appendChild(body);
    var groups = []; sdSync = function () { groups.forEach(function (g) { g(); }); };   // các nhóm nút chọn: làm mới trạng thái sau khi nhập hoặc khôi phục
    function opts(parent, list, labels, key, icons, disabled) {
      var box = el('div', icons ? 'rd-opts rd-skins' : 'rd-opts'); box.setAttribute('role', 'group');
      var bs = list.map(function (v, i) {
        var b = btn('rd-o'); if (icons) b.appendChild(svg(tk.IC[v])); b.appendChild(document.createTextNode(labels[i])); b.disabled = !!disabled;
        b.addEventListener('click', function () { put(key, v); applyAll(); sync(); }); box.appendChild(b); return b;
      });
      function sync() { bs.forEach(function (b, i) { b.setAttribute('aria-pressed', String(!disabled && cur[key] === list[i])); }); }   // nhóm bị khoá thì không hiện trạng thái chọn
      sync(); groups.push(sync); parent.appendChild(box); return box;
    }
    var s1 = section(T.skin, T.i.skin); opts(s1, SK, SK.map(function (v, i) { return v === 'auto' ? T.auto : tk.N.skins[i]; }), 'skin', true); body.appendChild(s1);
    var s2 = section(T.text, T.i.text); s2.appendChild(el('p', 'rd-lab', T.size)); opts(s2, ['0', '1', '2', '3'], tk.N.sizes, 'zoom'); s2.appendChild(el('p', 'rd-lab', T.font)); opts(s2, FO, tk.N.fonts, 'font'); body.appendChild(s2);
    var s3 = section(T.lay, T.i.lay); opts(s3, LY, T.lays, 'layout', false, !bi); if (!bi) s3.appendChild(el('p', 'rd-note', vo ? T.layVo : T.layNoBi)); if (bi) s3.appendChild(el('p', 'rd-note rd-nar', T.layNar)); body.appendChild(s3);
    var s4 = section(T.backup, T.i.backup), row = el('div', 'rd-opts');
    var be = btn('rd-o', null, T.exp), bm = btn('rd-o', null, T.imp), br = btn('rd-o', null, T.rst), fi = el('input'); fi.type = 'file'; fi.accept = '.json,application/json'; fi.hidden = true;
    var msg = el('p', 'rd-note'); msg.setAttribute('role', 'status'); msg.setAttribute('aria-live', 'polite');
    be.addEventListener('click', function () {
      var data = JSON.stringify({ app: 'tipitaka', v: 1, settings: { skin: cur.skin, zoom: Number(cur.zoom), font: cur.font, layout: cur.layout, script: getScript() }, saved: lget('saved') }, null, 2);
      var a = el('a'), u = URL.createObjectURL(new Blob([data], { type: 'application/json' })); a.href = u; a.download = 'tipitaka-cai-dat.json'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(function () { URL.revokeObjectURL(u); }, 1000); msg.textContent = T.okExp;
    });
    bm.addEventListener('click', function () { fi.click(); });
    fi.addEventListener('change', function () {
      var f = fi.files && fi.files[0]; fi.value = ''; if (!f) return;
      if (f.size > 262144) { msg.textContent = T.bigImp; return; }
      var rd = new FileReader();
      rd.onload = function () {
        var o; try { o = JSON.parse(String(rd.result)); } catch (e) { msg.textContent = T.badImp; return; }
        var st = o && o.app === 'tipitaka' && o.v === 1 && o.settings && typeof o.settings === 'object' ? o.settings : null, n = {};
        if (st) {
          n.skin = st.skin === undefined ? DEF.skin : st.skin; n.font = st.font === undefined ? DEF.font : st.font; n.layout = st.layout === undefined ? DEF.layout : st.layout; n.zoom = st.zoom === undefined ? 0 : st.zoom;
          if (SK.indexOf(n.skin) < 0 || FO.indexOf(n.font) < 0 || LY.indexOf(n.layout) < 0 || [0, 1, 2, 3].indexOf(n.zoom) < 0 || (st.script !== undefined && SC.indexOf(st.script) < 0)) st = null;
        }
        if (!st) { msg.textContent = T.badImp; return; }
        put('skin', n.skin); put('font', n.font); put('layout', n.layout); put('zoom', String(n.zoom)); if (st.script !== undefined) putScript(st.script); applyAll(); groups.forEach(function (g) { g(); });
        if (Array.isArray(o.saved)) { lput('saved', clean(lget('saved').concat(clean(o.saved, MAX.saved)), MAX.saved)); svSync(); }   // tệp cũ không có mục này: giữ nguyên danh sách
        msg.textContent = T.okImp;
      };
      rd.onerror = function () { msg.textContent = T.badImp; }; rd.readAsText(f);
    });
    var armed = 0;
    br.addEventListener('click', function () {
      if (!armed) { armed = 1; br.textContent = T.rst2; msg.textContent = T.rstN; msg.scrollIntoView({ block: 'nearest' }); setTimeout(function () { if (!armed) return; armed = 0; br.textContent = T.rst; msg.textContent = ''; }, 6000); return; }
      armed = 0; br.textContent = T.rst; ['skin', 'zoom', 'font', 'layout'].forEach(function (k) { drop(k); cur[k] = DEF[k]; }); lput('saved', []); setRon(false); putScript('latn'); try { localStorage.removeItem('tk-toc-pin'); } catch (e) { } var sh = document.querySelector('.shell'); if (sh) sh.classList.remove('pinned'); svSync(); pane = 'vn'; applyAll(); groups.forEach(function (g) { g(); }); msg.textContent = T.okRst;
    });
    row.appendChild(be); row.appendChild(bm); row.appendChild(br); s4.appendChild(row); s4.appendChild(fi); s4.appendChild(msg); body.appendChild(s4);
    var ft = el('div', 'rd-ft'), note = el('span', 'rd-note', okStore ? T.saved : T.nosave); note.id = 'rd-save'; var dn = btn('rd-done', null, T.done); dn.addEventListener('click', function () { d.close(); });
    ft.appendChild(note); ft.appendChild(dn); d.appendChild(ft);
    d.addEventListener('close', function () { var n = document.getElementById('rd-save'); if (n) n.textContent = okStore ? T.saved : T.nosave; });
    return d;
  }
  function openSettings() { if (!sd) sd = buildSettings(); sdSync(); document.querySelectorAll('.menu').forEach(function (m) { m.hidden = true; }); sd.showModal(); }

  // ---- ô tìm Spotlight: lọc tên bài và chương trong danh mục ----
  var cat = null, byId = {}, catLoading = null, spd = null;
  var GR = { pj: 'parajika', ss: 'sanghadisesa', ay: 'aniyata', np: 'nissaggiya', pc: 'pacittiya', pd: 'patidesaniya', sk: 'sekhiya', as: 'adhikaranasamatha', khp: 'khuddakapatha', dhp: 'dhammapada', ud: 'udana', iti: 'itivuttaka', vv: 'vimanavatthu', pv: 'petavatthu', thag: 'theragatha', thig: 'therigatha', dn: 'dighanikaya', mn: 'majjhimanikaya' }, SIDE = { bu: 'bhikkhu', bi: 'bhikkhuni' };
  // ---- tìm bằng giọng nói: bộ nhận giọng của trình duyệt. Ẩn trên Firefox (chỉ nhận trên máy, phải tải gói lớn) và ngôn ngữ chưa có chữ "voice" ----
  var Speech = /firefox|fxios/i.test(navigator.userAgent) ? null : window.SpeechRecognition || window.webkitSpeechRecognition, VOICE_LIMIT = 8000;
  // say(chữ): báo trạng thái; heard(mảng phương án): đưa chữ nghe được vào ô tìm
  function voiceButton(V, say, heard) {
    var b = btn('tk-mic', V.start), rec = null, timer = 0;
    b.appendChild(svg('<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>'));
    function mark(on) { b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', on ? V.stop : V.start); b.title = on ? V.stop : V.start; }
    function end() { clearTimeout(timer); rec = null; mark(false); }
    b.cancel = function () { if (rec) { var r = rec; end(); r.abort(); say(''); } };
    mark(false);
    b.addEventListener('click', function () {
      if (rec) { if (timer) rec.stop(); else b.cancel(); return; }
      var r = new Speech(), got = false, bad = '';
      r.lang = V.code; r.interimResults = true; r.continuous = false; r.maxAlternatives = 5;
      if ('processLocally' in r) r.processLocally = false;     // không bắt trình duyệt tải mô hình nhận giọng về máy
      r.onresult = function (e) { if (rec !== r) return; var all = [].slice.call(e.results), done = all.every(function (x) { return x.isFinal; }), alts = [];
        // phương án thứ j: ghép phương án j của từng đoạn, đoạn thiếu thì lấy phương án đầu
        for (var j = 0; j < 5; j++) { var t = all.map(function (x) { return (x[j] || x[0]).transcript; }).join(' ').replace(/[.,!?…。，！？、\s]+$/, '').trim(); if (t && alts.indexOf(t) < 0) alts.push(t); }
        if (alts.length) { got = true; heard(done ? alts : [alts[0]]); } };
      // 8 giây tính từ lúc máy thật sự nghe (còn phải chờ người dùng cho phép micro)
      r.onstart = function () { if (rec !== r || timer) return; say(V.wait); timer = setTimeout(function () { if (rec === r) r.stop(); }, VOICE_LIMIT); };
      r.onerror = function (e) { if (rec !== r) return; bad = e.error === 'not-allowed' ? V.deny : e.error === 'no-speech' ? V.none : V.fail; };
      r.onend = function () { if (rec !== r) return; end(); say(got ? '' : bad || V.none); };
      rec = r; timer = 0; mark(true); say(V.prep);
      try { r.start(); } catch (x) { end(); say(V.fail); }
    });
    return b;
  }
  function fold(x) { return x.toLowerCase().normalize('NFD').replace(/[\u00ad\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/\s+/g, ' ').trim(); }
  // tách thành từ: bỏ dấu câu, tách chữ và số dính nhau (ay2 thành ay 2)
  function words(x) { return fold(x).replace(/[^a-z0-9]+/g, ' ').replace(/([a-z])(?=\d)/g, '$1 ').replace(/(\d)(?=[a-z])/g, '$1 ').trim().split(' ').filter(Boolean); }
  // bỏ chữ dẫn đầu ("Kinh Pháp Cú"); "Pháp Cú 21" là kệ 21
  function stripLead(q) { return q.replace(/^((bai )?kinh |bai |sutta )/, '').replace(/^phap cu (ke )?(?=\d+$)/, 'dhp '); }
  // Khoá âm vùng miền cho tên bài tiếng Việt: bỏ thanh, giữ â ă ê ô ơ ư, gộp các âm dễ lẫn (chỉ dùng khi không khớp tên nào)
  function soundKeys(x) {
    return (x.toLowerCase().normalize('NFD').replace(/[\u0300\u0301\u0303\u0309\u0323\u00ad]/g, '').normalize('NFC').match(/[a-zà-ỹđ]+/g) || []).map(function (w) {
      return w.replace(/(iêu|yêu|ươu|ưu)$/, 'iu').replace(/^tr/, 'ch').replace(/^s/, 'x').replace(/^(gi|v|d)(?=.)/, 'z').replace(/^n(?![gh])/, 'l').replace(/ng$/, 'n').replace(/c$/, 't');
    });
  }
  function entry(n, path, dir) {
    var full = (n.g ? n.g + ' ' : '') + n.t, m = /^([a-z]+)(?:(\d+)(?:-(\d+)|\.(\d+))?)?$/.exec(n.a || ''), id = n.i || n.p + '#' + n.s, side = id.slice(0, 2);
    return { i: id, t: n.t, raw: full.toLowerCase().normalize('NFC'), w: words(n.t), gw: words(n.g || ''), side: SIDE[side] ? side : '', code: m ? m[1] : '', lo: m && m[2] ? +m[2] : 0, hi: m && m[2] ? +(m[3] || m[2]) : 0,
      sub: m && m[4] ? +m[4] : 0, a: m ? (SIDE[side] ? side + ' ' : '') + m[1] + (m[2] ? ' ' + n.a.slice(m[1].length) : '') : '', p: path.concat(n.g || []).join(' › '), h: dir + (n.i ? n.i + '.html' : n.p + '.html#' + n.s) };
  }
  // số thì phải đúng cả số, chữ thì chỉ cần đầu từ
  function hit(t, w) { return /^\d/.test(t) ? t === w : w.indexOf(t) === 0; }
  function sideOf(t) { return t === 'bu' || t === 'bhikkhu' ? 'bu' : (t === 'bi' || t === 'bhikkhuni' ? 'bi' : ''); }
  // Thứ hạng: 0 mã bài, 1 tên tắt và số điều, 2 số mục hoặc đầu tên bài, 3 đủ các từ trong tên, 4 đủ các từ kể cả tên nhóm, 5 nằm giữa từ; -1 là không khớp
  function rank(c, toks, id) {
    if (id === c.i) return 0;
    var sd = toks.length > 1 ? sideOf(toks[0]) : '', rest = sd ? toks.slice(1) : toks;
    if (sd && c.side !== sd) return -1;
    var g = rest[0], isG = c.code && (g === c.code || (g.length > 1 && GR[c.code].indexOf(g) === 0));
    if (isG && rest.length === 2 && /^\d+$/.test(rest[1]) && c.lo && +rest[1] >= c.lo && +rest[1] <= c.hi) return 1;
    if (isG && rest.length === 3 && c.sub && +rest[1] === c.lo && +rest[2] === c.sub) return 1;      // phẩm và bài: ud 1.4
    if (isG && rest.length === 1 && !c.lo) return 1;      // chỉ gõ tên nhóm: chương của nhóm đứng đầu
    if (rest.every(function (t, k) { return c.w[k] && hit(t, c.w[k]); })) return 2;
    var own = c.w.concat(c.gw), all = own.concat(c.code ? [c.code, GR[c.code]] : []);
    function has(ws) { return rest.every(function (t) { return ws.some(function (w) { return hit(t, w); }); }); }
    if (has(own)) return 3;
    if (has(all)) return 4;
    return rest.every(function (t) { return t.length > 2 && !/^\d/.test(t) && own.some(function (w) { return w.indexOf(t) >= 0; }); }) ? 5 : -1;
  }
  var tkSrc = document.querySelector('script[src*="assets/tk.js"]'), assets = tkSrc ? tkSrc.src.replace(/tk\.js.*$/, '') : '';
  // Bài của một ấn bản Pāli: mã có tên ấn bản đứng trước (bjt/dn-1-1), tên tắt như dn 16, mn 10 theo số bài; Tương Ưng, Tăng Chi, Tiểu Bộ đánh số lại từ 1 ở mỗi phẩm nên không có tên tắt; bài không đứng đầu trang thì có p (mã trang) và s (neo)
  function paliEntries(out, tree, e, root) {
    (function walk(ns, path, k) { ns.forEach(function (n) {
      var t = !vi && n.e ? (tk.N.tree.names[n.e] || n.e) : n.t, m = /^(\d+)\. /.exec(t);
      var g = n.i || n.p, pre = g && /^[a-z]+/.exec(g)[0]; if (g) { var c = entry({ i: n.i, p: n.p, s: n.s, t: t, a: m && GR[pre] ? pre + m[1] : '' }, path, ''); c.i = e + '/' + c.i; c.side = ''; c.h = root + 'pali/' + e + '/' + k + '/' + g + '.html' + (vi ? '' : '?lang=' + tk.code) + (n.s ? '#' + n.s : ''); out.push(c); }
      if (n.c) walk(n.c, path.concat(t), k || n.k);
    }); })(tree, [T.pitaka[e]]);
  }
  function loadCat() {
    if (cat) return Promise.resolve(cat);
    if (catLoading) return catLoading;
    function get(u) { return fetch(u, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
    // cây của hai ấn bản Pāli tải kèm; thiếu cây nào thì danh mục vẫn dùng được với phần còn lại
    var trees = [window.tkTree || get(assets + 'tree.json')].concat(['bjt', 'ms'].map(function (e) { return get(assets.replace(/assets\/$/, 'pali/' + e + '/tree.json')).catch(function () { return null; }); }));
    catLoading = Promise.all(trees).then(function (all) {
      var tree = all[0], pali = all.slice(1), out = [], root = assets.replace(/assets\/$/, '');
      function walk(ns, path, dir) { ns.forEach(function (n) { var d = dir || root + 'vi/' + (n.k || 'vinaya') + '/'; if (n.i || n.p) out.push(entry(n, path, d)); if (n.c) walk(n.c, path.concat(n.t), d); }); }
      walk(tree, []);   // tầng trên cùng: khoá k của Tạng là tên thư mục
      pali.forEach(function (t, i) { if (t) paliEntries(out, t, ['bjt', 'ms'][i], root); });
      cat = out; out.forEach(function (c) { byId[c.i] = c; }); return out;
    }).catch(function (e) { catLoading = null; window.tkTree = null; throw e; });
    return catLoading;
  }
  // Không có row: hộp nổi của các trang bên trong. Có row (ô tìm lớn ở Trang chủ): gõ ngay tại ô ấy, kết quả xổ ngay dưới mép ô.
  function buildSpot(row) {
    // Ô tìm ở Trang chủ: ba cách tìm trong khay "Tùy chọn nâng cao"; 'title' (mặc định) giữ nguyên lối cũ. Khai báo ở đầu vì inline() dùng ngay.
    var mode = 'title', A = T.adv, mx = null, mst = null, mlist = null, asked = '', sending = false;
    var d = row ? el('div', 'sd-pop') : dlg('rd-spot'); d.setAttribute('aria-label', T.find);
    var top = el('div', 'sd-top'), inp = el('input'); inp.type = 'search'; inp.placeholder = T.ph; inp.setAttribute('aria-label', T.fLab); inp.autocomplete = 'off'; inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-expanded', String(!row)); inp.setAttribute('aria-controls', 'sd-list');
    if (row) inline(); else {
    var ii = info(T.i.find, T.find), x = btn('btn', T.close); x.appendChild(svg('<path d="M6 6l12 12M18 6 6 18"/>')); x.addEventListener('click', function () { d.close(); });
    top.appendChild(inp); top.appendChild(ii.b); top.appendChild(x); d.appendChild(top); var tw = el('div', 'sd-tip'); tw.appendChild(ii.t); d.appendChild(tw);
    }
    var mic = null, vs = null, more = null, viaButton = false;
    if (Speech && T.voice && ['vi', 'en', 'zh-hant', 'zh-hans'].indexOf(tk.code) >= 0) {     // ngôn ngữ khác mượn chữ Anh, không đặt nút
      // lời báo nằm ngay dưới ô, để trên điện thoại vẫn thấy khi danh sách dài
      vs = el('p', 'rd-note tk-vs'); vs.setAttribute('aria-live', 'polite');
      mic = voiceButton(T.voice, function (msg) { vs.textContent = msg; if (row) { if (msg) d._open(); else if (!inp.value.trim()) d.close(); } }, function (alts) { inp.value = (mode === 'title' && alts.filter(named)[0]) || alts[0]; retitle(); render(); });
      mic.addEventListener('click', function () { loadCat().catch(function () { /* chưa có danh mục thì lấy phương án đầu */ }); });
      if (row) { var bar = inp.parentNode; bar.insertBefore(mic, bar.querySelector('.ao-btn')); var hmTip = document.getElementById('hm-i0'); if (hmTip) hmTip.appendChild(document.createTextNode(' ' + T.voice.tip)); }
      else { top.insertBefore(mic, ii.b); ii.t.appendChild(document.createTextNode(' ' + T.voice.tip)); }
    }
    var ex = el('div', 'sd-ex'), list = el('ul', 'sd-list'); list.id = 'sd-list'; list.setAttribute('role', 'listbox'); var st = el('p', 'rd-note'); st.setAttribute('aria-live', 'polite');
    ex.appendChild(el('p', 'rd-lab', T.exHead)); T.ex.forEach(function (e) { var p = el('p', 'sd-exr'); p.appendChild(el('code', null, e[0])); p.appendChild(document.createTextNode(' — ' + e[1])); ex.appendChild(p); });
    var body = el('div', 'sd-body'); if (vs) body.appendChild(vs); body.appendChild(ex); body.appendChild(list); body.appendChild(st); d.appendChild(body);
    // Câu nói đời thường (từ 4 chữ) hoặc không khớp tên bài: mời bấm "Tìm theo ý nghĩa"; bấm mới gửi câu đi
    if (row && A.meaning[0]) {
      more = btn('mean-go sd-more', null, A.meaning[0]); more.hidden = true; body.appendChild(more);
      more.addEventListener('click', function () { more.hidden = true; setMode('meaning'); viaButton = true; askMeaning(); inp.focus({ preventScroll: true }); });
    }
    // phương án nghe có khớp tên bài nào (trong phần đang lọc) không
    function named(text) {
      var q = fold(text), toks = words(q), id = q.replace(/\s+/g, '');
      function any(t, i) { return t.length && cat.some(function (c) { return (!scope || c.h.indexOf('/' + scope + '/') >= 0) && rank(c, t, i) >= 0; }); }
      var bare = stripLead(q);
      return !!cat && !!(any(toks, id) || (bare !== q && any(words(bare), bare.replace(/\s+/g, ''))));
    }
    // Gần âm: mọi chữ gõ vào đều trùng khoá âm với một chữ trong tên bài tiếng Việt
    function nearHits() {
      var keys = soundKeys(inp.value), out = [];
      if (keys.length) cat.forEach(function (c, ord) {
        if (c.h.indexOf('/vi/') < 0 || (scope && c.h.indexOf('/' + scope + '/') < 0)) return;
        var own = c.sk || (c.sk = soundKeys(c.raw));
        if (keys.every(function (k) { return own.indexOf(k) >= 0; })) out.push({ c: c, sc: 10, o: ord, near: true });
      });
      return out;
    }
    function offerMeaning(noMatch) {
      if (!more) return;
      var q = inp.value.trim(), han = q.match(/[\u3400-\u9fff]/g);
      var sentence = han ? han.length >= 4 : q.split(/\s+/).length >= 4;
      more.hidden = !(q.length >= 3 && q.length <= 200 && (sentence || noMatch));
    }
    // Đã sang "Tìm theo ý nghĩa" bằng nút ấy thì câu mới lại tìm theo tên bài trước
    function retitle() { if (viaButton && inp.value.trim() !== asked) { viaButton = false; setMode('title'); } }
    var pv = el('div', 'sd-pv'); body.insertBefore(pv, ex);
    // khi chưa gõ gì: hiện bài đã lưu và bài đọc gần đây
    function listSec(k, title, tip, empty) {
      var s = el('section', 'sd-s'); s.setAttribute('data-k', k); var h = el('h3', 'rd-h3'), ii = info(tip, title); h.appendChild(el('span', null, title)); h.appendChild(ii.b); s.appendChild(h); s.appendChild(ii.t);
      var wrapL = el('div'), open = false; s.appendChild(wrapL);
      function draw() {
        wrapL.textContent = ''; if (k === 'recent' && !ron()) return;
        var a = lget(k).map(function (id) { return byId[id]; }).filter(Boolean);
        if (!a.length) { wrapL.appendChild(el('p', 'rd-note', empty)); return; }
        var u = el('ul', 'sd-list');
        (open ? a : a.slice(0, 5)).forEach(function (c) {
          var li = el('li', 'sd-r'), l = el('a'), x = btn('sd-x', (k === 'saved' ? T.rmS : T.rmR) + c.t); l.href = c.h; l.appendChild(el('span', 'sd-t', c.t)); l.appendChild(el('span', 'sd-p', c.p)); x.appendChild(svg('<path d="M7 7l10 10M17 7 7 17"/>'));
          x.addEventListener('click', function () { lput(k, lget(k).filter(function (y) { return y !== c.i; })); svSync(); draw(); (wrapL.querySelector('.sd-x') || inp).focus(); });
          li.appendChild(l); li.appendChild(x); u.appendChild(li);
        });
        wrapL.appendChild(u);
        if (a.length > 5) { var m = btn('sv-l', null, open ? T.less : T.all + ' (' + a.length + ')'); m.addEventListener('click', function () { open = !open; draw(); wrapL.querySelector('.sv-l').focus(); }); wrapL.appendChild(m); }
      }
      return { s: s, draw: draw, h: h, w: wrapL };
    }
    function drawLists(only) {
      pv.textContent = '';
      return loadCat().then(function () {
        pv.textContent = ''; var a = listSec('saved', T.saved_h, T.i.saved, T.sv0), b = listSec('recent', T.rec_h, T.i.rec, T.rec0);
        var lb = el('label', 'sd-on'), cb = el('input'); cb.type = 'checkbox'; cb.checked = ron(); lb.appendChild(cb); lb.appendChild(el('span', null, T.rec_on)); b.s.insertBefore(lb, b.w);
        cb.addEventListener('change', function () { setRon(cb.checked); b.draw(); nl.hidden = okList; });
        a.draw(); b.draw(); var nl = el('p', 'rd-note', T.noL); nl.hidden = okList; pv.appendChild(nl); if (only !== 'recent') pv.appendChild(a.s); if (only !== 'saved') pv.appendChild(b.s);
      }, function () { pv.appendChild(el('p', 'rd-note', T.fail)); });
    }
    // Tìm trong nội dung bài: chỉ tải search.js và chỉ mục khi người đọc bấm nút; đã bấm thì các lần gõ sau tự tìm tiếp
    var fx = el('div', 'ft'), noT = false, on = [], lang = '', timer = 0, kinds = null; fx.hidden = true; body.appendChild(fx);
    var gh = el('h3', 'rd-h3', T.inBtn), gi = info(T.i.inside, T.inBtn), gr = el('div', 'ft-r'), gb = el('div', 'ft-bs'), gn = el('p', 'rd-note'), out = el('div'), fl = el('div', 'ft-c');
    var here = ed ? ed + (pid ? '/' + /[a-z]+/.exec(pid.split('/')[1])[0] : '') : (/\/(vinaya|sutta|abhidhamma)\//.exec(location.pathname) || [])[1];
    // kết quả nằm trong chính bài đang mở thì đóng hộp tìm để thấy đoạn
    out.addEventListener('click', function (e) { var a = e.target.closest('a'); if (!a || !a.hit || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (a.hit.id === pid) { e.preventDefault(); d.close(); history.replaceState(null, '', a.hash); reveal(a.hit); return; }
      try { sessionStorage.setItem('tk-hit', JSON.stringify(a.hit)); } catch (x) { /* không cho lưu thì trang vẫn mở đúng đoạn, chỉ không tô */ } });
    gr.appendChild(gh); gr.appendChild(gi.b); fx.appendChild(gr); fx.appendChild(gi.t); fx.appendChild(gb); fx.appendChild(gn); fx.appendChild(out); gn.setAttribute('aria-live', 'polite');
    // Giới hạn trong một tạng (Trang chủ, "Tìm trong Luật tạng"): lọc cả tên bài, nút tải và kết quả trong nội dung; '' là mọi tạng
    var scope = '', PK = { vp: 'vinaya', ap: 'abhidhamma' };
    function inScope(k) { var p = k.split('/')[1]; return !scope || (p ? PK[p] || 'sutta' : k) === scope; }
    function scopeButtons() {
      gb.querySelectorAll('.ft-b').forEach(function (b) { if (b._k) b.hidden = !inScope(b._k); });
      gb.querySelectorAll('.ft-ed').forEach(function (g) { g.hidden = ![].some.call(g.querySelectorAll('.ft-b'), function (b) { return b._k && !b.hidden; }); });
    }
    function show() { if (!on.length || !inp.value.trim()) return; var part = on.filter(function (x) { return inScope(x.k); }); if (part.length) window.tkSearch.draw(out, inp.value, lang, byId, part); else out.textContent = ''; if (noT && mode === 'title') st.textContent = T.noTitle; offerDpt((noT || mode === 'content') && !out.querySelector('.ft-a')); }
    // Không có kết quả cho một cụm tiếng Việt: gợi ý tìm bên DhammaPāṭha (đủ bốn bộ Kinh bản Việt); chỉ gửi từ khoá khi người đọc bấm liên kết
    var dpt = el('p', 'rd-note'), dl = el('a', null, T.dptHint); dpt.appendChild(dl); dpt.hidden = true; body.insertBefore(dpt, fx);
    function offerDpt(empty) {
      var q = inp.value.trim();
      dpt.hidden = !(empty && (!scope || scope === 'sutta') && ['vi', 'en', 'zh-hant', 'zh-hans'].indexOf(tk.code) >= 0 && q.split(/\s+/).length > 1 &&
        /[àáảãạăằắẳẵặâầấẩẫậđèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵ]/.test(q.toLowerCase().normalize('NFC')));
      if (!dpt.hidden) dl.href = 'https://dhammaware.org/dpt/?tim=' + encodeURIComponent(q);
    }
    function inside() { if (!on.length) return; clearTimeout(timer); timer = setTimeout(show, 120); }
    // Nút của từng phần đã có chỉ mục, phần đang đọc đứng đầu. Ấn bản Pāli có hai bước: bấm ấn bản để hiện các bộ, rồi chọn bộ. Không tự tải phần nào.
    function pitakaButtons() {
      return kinds || (kinds = fetch(assets + 'search-index.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (m) {
        gn.textContent = ''; var all = Object.keys(m.mb), top = function (k) { return k === here ? 0 : ed && k.split('/')[0] === ed ? 1 : 2; }, eds = {};
        var ks = all.slice().sort(function (x, y) { return top(x) - top(y) || all.indexOf(x) - all.indexOf(y); });
        ks.forEach(function (k) {
          var p = k.split('/'), b = btn('ft-b'); b._k = k; b.appendChild(svg('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>')); b.appendChild(el('span', null, p[1] ? T.nikaya[p[1]] : tk.fmt(T.inPk, { t: T.pitaka[k] }))); b.appendChild(el('span', 'ft-mb', tk.fmt(T.inMb, { n: String(m.mb[k]).replace('.', tk.N.decimal) })));
          b.addEventListener('click', function () { choose(k, b, ks); }); (p[1] ? eds[p[0]] || (eds[p[0]] = editionGroup(p[0])) : gb).appendChild(b);
        });
        scopeButtons();
      }).catch(function () { kinds = null; gn.textContent = T.inFail; }));
    }
    function editionGroup(e) {
      var g = el('div', 'ft-ed'), b = btn('ft-b ft-eb'), bs = el('div', 'ft-bs'); b.appendChild(el('span', null, tk.fmt(T.inPk, { t: T.pitaka[e] }))); b.appendChild(el('span', 'ft-mb', T.pickNk));
      b.setAttribute('aria-expanded', 'false'); bs.hidden = true; bs.setAttribute('role', 'group'); bs.setAttribute('aria-label', T.pitaka[e]);
      b.addEventListener('click', function () { bs.hidden = !bs.hidden; b.setAttribute('aria-expanded', String(!bs.hidden)); });
      g.appendChild(b); g.appendChild(bs); gb.appendChild(g); return bs;
    }
    function choose(k, b, ks) {
      b.disabled = true; gn.textContent = T.inLoad;
      new Promise(function (ok, no) { if (window.tkSearch) return ok(); var c = document.createElement('script'); c.src = assets + 'search.js'; c.onload = ok; c.onerror = no; document.head.appendChild(c); }).then(function () { return window.tkSearch.load(k); }).then(function () {
        if (!on.length) langButtons();
        var p = k.split('/'), box = b.parentNode;
        on.push({ k: k, t: p[1] ? T.nikaya[p[1]] + ' · ' + T.pitaka[p[0]] : T.pitaka[k] }); on.sort(function (x, y) { return ks.indexOf(x.k) - ks.indexOf(y.k); });
        b.remove(); if (p[1] && !box.children.length) box.parentNode.remove(); // ấn bản đã chọn hết các bộ thì cất nút
        scopeButtons();
        gn.textContent = ''; gh.tabIndex = -1; gh.focus({ preventScroll: true }); show();
      }).catch(function () { b.disabled = false; gn.textContent = T.inFail; });
    }
    function langButtons() {
      var S = window.tkSearch.T; gh.textContent = S.head; gr.appendChild(fl); fl.setAttribute('role', 'group'); fl.setAttribute('aria-label', S.filter);
      ['', 'vi', 'pi'].forEach(function (v, k) { var b = btn('ft-o', null); b.textContent = S.langs[k]; b.setAttribute('aria-pressed', String(v === lang)); b.addEventListener('click', function () { lang = v; [].forEach.call(fl.children, function (x) { x.setAttribute('aria-pressed', String(x === b)); }); show(); }); fl.appendChild(b); });
    }
    function meaningBox() {
      mx = el('div', 'sd-mean'); mx.hidden = true; var note = el('p', 'rd-note', A.note), go = btn('mean-go', null, A.go);
      mx.ready = function (v) { note.hidden = go.hidden = !v; };     // lời dặn và nút Tìm chỉ hiện khi câu chưa gửi
      mst = el('p', 'rd-note'); mst.setAttribute('aria-live', 'polite'); mlist = el('ul', 'mean-list');
      go.addEventListener('click', askMeaning); mx.appendChild(note); mx.appendChild(go); mx.appendChild(mst); mx.appendChild(mlist); body.appendChild(mx);
    }
    // Chỉ gửi câu hỏi khi người đọc bấm Tìm hoặc Enter; meaning.js chỉ tải lúc ấy
    function askMeaning() {
      var q = inp.value.trim(); if (!q || sending) return;
      sending = true; asked = q; d._open(); mx.ready(false); mlist.textContent = ''; mst.textContent = '';
      new Promise(function (ok, no) { if (window.tkMeaning) return ok(); var c = document.createElement('script'); c.src = assets + 'meaning.js'; c.onload = ok; c.onerror = function () { c.remove(); no(); }; document.head.appendChild(c); })
        .then(function () { return window.tkMeaning.ask(q, mst, mlist, A); }, function () { mst.textContent = A.fail; })
        .then(function () { sending = false; if (inp.value.trim() !== asked) render(); });
    }
    var act = -1, items = [];
    function setAct(i, still) { items.forEach(function (li, k) { li.setAttribute('aria-selected', String(k === i)); li.classList.toggle('on', k === i); }); act = i; if (items[i]) { if (still) body.scrollTop = 0; else items[i].scrollIntoView({ block: 'nearest' }); inp.setAttribute('aria-activedescendant', items[i].id); } }
    function render() {
      list.textContent = ''; items = []; act = -1; var q = fold(inp.value); offerDpt(false);
      if (more) more.hidden = true;
      if (mx) mx.hidden = mode !== 'meaning';
      list.hidden = st.hidden = mode !== 'title';
      if (mode === 'meaning') {
        ex.hidden = pv.hidden = fx.hidden = true; inp.removeAttribute('aria-activedescendant');
        if (inp.value.trim() !== asked && !sending) { mst.textContent = ''; mlist.textContent = ''; mx.ready(true); }
        if (inp.value.trim()) d._open(); else d.close();
        return;
      } ex.hidden = !!q || !!row; pv.hidden = !!q; st.textContent = ''; noT = false; fx.hidden = !q;
      if (row) { if (q) d._open(); else d.close(); }
      if (!q) return;
      pitakaButtons();
      if (mode === 'content') { inside(); return; }
      if (!cat) { loadCat().then(function () { if (!d.hidden) render(); }, function () { st.textContent = T.fail; }); return; }
      var toks = words(q), raw = inp.value.toLowerCase().normalize('NFC').trim(), id = q.replace(/\s+/g, ''), hits = [];
      if (!toks.length) { offerMeaning(true); return; }
      // cùng hạng thì mục khớp đúng dấu đứng trước, rồi theo thứ tự trong sách
      cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; var k = rank(c, toks, id); if (k >= 0) hits.push({ c: c, sc: k * 2 + (c.raw.indexOf(raw) >= 0 ? 0 : 1), o: ord }); });
      // không khớp gì: thử coi khoảng trắng là thừa ("sati patthana" là satipatthana)
      if (!hits.length && toks.length > 1 && id.length > 5 && !/\d/.test(id)) {
        var joined = new RegExp('(^| )' + toks.join(' ?'));
        cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; if (joined.test(c.w.join(' '))) hits.push({ c: c, sc: 10, o: ord }); });
      }
      hits.sort(function (a, b) { return a.sc - b.sc || a.o - b.o; });
      // không khớp: thử lại, bỏ chữ dẫn đầu khi đọc hay gõ kèm ("Kinh Pháp Cú", "bài kinh ...")
      var bare = stripLead(q);
      if (!hits.length) {
        var rest = words(bare), rid = bare.replace(/\s+/g, '');
        cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; var k = rank(c, rest, rid); if (k >= 0) hits.push({ c: c, sc: k * 2 + 1, o: ord }); });
        // tên sách ("Pháp Cú", "Trưởng Lão Kệ") không nằm trong tên chương: khớp cả cụm trong đường dẫn, hiện các chương theo thứ tự sách
        var book = ' ' + rest.join(' ') + ' ';
        if (!hits.length && rest.length > 1) cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; if ((' ' + words(c.p).join(' ') + ' ').indexOf(book) >= 0) hits.push({ c: c, sc: 9, o: ord }); });
        hits.sort(function (a, b) { return a.sc - b.sc || a.o - b.o; });
      }
      // vẫn không khớp: tên bài tiếng Việt đọc gần âm (giọng Bắc, Trung, Nam)
      if (!hits.length && !/\d/.test(q)) hits = nearHits();
      // vẫn không khớp: so tên Pāli theo âm đọc ("ca ca cu pa ma" là Kakacūpama)
      if (!hits.length && !/\d/.test(q)) {
        if (!window.tkPaliSound) { loadSound().then(function () { if (inp.value.trim() && !d.hidden) render(); }, function () { /* không tải được thì thôi phần này */ }); }
        else {
          var pool = cat.filter(function (c) { return !scope || c.h.indexOf('/' + scope + '/') >= 0; });
          hits = window.tkPaliSound.match(inp.value, pool.map(function (c) { return c.t; })).map(function (k) { return { c: pool[k], sc: 11, o: k }; });
        }
      }
      offerMeaning(!hits.length);
      if (!hits.length) { noT = true; st.textContent = on.length ? T.noTitle : T.noTitle + ' ' + T.noneTip; offerDpt(!on.length); inside(); return; }
      hits.slice(0, 12).forEach(function (h, k) {
        var li = el('li'), a = el('a'); li.id = 'sd-o' + k; li.setAttribute('role', 'option'); a.href = h.c.h + (h.sc < 4 && h.c.code === 'dhp' && /^\d+$/.test(toks[toks.length - 1]) ? '#k' + toks[toks.length - 1] : ''); a.appendChild(el('span', 'sd-t', h.c.t)); var p = el('span', 'sd-p'); if (h.c.a) p.appendChild(el('code', 'sd-a', h.c.a)); if (h.near) p.appendChild(el('code', 'sd-a', T.near)); p.appendChild(document.createTextNode(h.c.p)); a.appendChild(p); li.appendChild(a); list.appendChild(li); items.push(li);
      });
      st.textContent = Math.min(hits.length, 12) + (hits.length > 12 ? '/' + hits.length : '') + T.n; setAct(0, true); inside();
    }
    var sound = null;
    function loadSound() {
      if (sound) return Promise.reject();     // chỉ tải một lần; đang tải hoặc đã hỏng thì không gọi lại
      sound = new Promise(function (ok, no) { var c = document.createElement('script'); c.src = assets + 'pali-sound.js'; c.onload = ok; c.onerror = no; document.head.appendChild(c); });
      return sound;
    }
    inp.addEventListener('input', function () { retitle(); render(); });
    inp.addEventListener('keydown', function (e) {
      if (e.isComposing || e.keyCode === 229) return;     // bộ gõ đang ghép chữ thì chưa nhận phím
      if (mode === 'meaning' && e.key === 'Enter') { e.preventDefault(); askMeaning(); return; }
      if (mode !== 'title') {     // mũi tên xuống: từ ô gõ vào phần kết quả
        if (e.key === 'ArrowDown') { e.preventDefault(); if (d.hidden) render(); var f0 = stops()[0]; if (f0) f0.focus(); }
        return;
      }
      if (row && d.hidden && inp.value.trim() && (e.key === 'ArrowDown' || e.key === 'Enter')) { e.preventDefault(); render(); return; }   // khung đã đóng bằng Esc: mở lại
      if (e.key === 'ArrowDown') { e.preventDefault(); if (items.length) setAct((act + 1) % items.length); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (items.length) setAct((act - 1 + items.length) % items.length); }
      else if (e.key === 'Enter') { e.preventDefault(); var a = items[act] && items[act].querySelector('a'); if (a) location.href = a.href; }
    });
    // các chỗ dừng bàn phím trong khung kết quả (bỏ chỗ đang ẩn)
    function stops() { return [].filter.call(body.querySelectorAll('a[href],button:not([disabled])'), function (x) { return x.offsetParent && !x.classList.contains('ibtn'); }); }
    function setMode(m) {
      mode = m; asked = '';
      var tip = document.getElementById('hm-i0'); if (tip) { if (tip._first == null) tip._first = tip.textContent; tip.textContent = m === 'title' ? tip._first : A['tip_' + m]; }
      inp.placeholder = A[m][2]; inp.setAttribute('aria-label', m === 'title' ? T.fLab : A[m][0]);
      if (m === 'meaning') { inp.maxLength = 200; if (!mx) meaningBox(); } else inp.removeAttribute('maxlength');
      row.querySelector('.ao-btn').classList.toggle('on', m !== 'title');
      d.classList.toggle('m-content', m === 'content');
      [].forEach.call(row.querySelectorAll('.ao-opt'), function (o) { o.setAttribute('aria-checked', String(o._m === m)); });
      render();
    }
    // Nút và khay "Tùy chọn nâng cao"; ngôn ngữ để trống tên cách tìm theo ý nghĩa thì khay chỉ có hai cách
    function options(box) {
      row.classList.add('ao');
      var b = btn('ao-btn', A.label), tray = el('div', 'ao-tray'), group = el('div'), opts = [];
      b.title = A.label; b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', 'ao-tray'); b.setAttribute('aria-haspopup', 'menu');
      b.appendChild(svg('<path d="M3.5 5h17l-6.5 7.5V19l-4 2v-8.5z"/>'));     // phễu lọc; tên nút ở aria-label và title
      tray.id = 'ao-tray'; tray.hidden = true; group.setAttribute('role', 'menu'); group.setAttribute('aria-label', A.head);
      var head = el('p', 'ao-head', A.head); head.setAttribute('aria-hidden', 'true'); tray.appendChild(head); tray.appendChild(group);
      function toggle(v) {
        tray.hidden = !v; b.setAttribute('aria-expanded', String(v));
        if (v) { d.close(); (opts.filter(function (o) { return o._m === mode; })[0] || opts[0]).focus({ preventScroll: true }); }
      }
      ['title', 'content', 'meaning'].forEach(function (m) {
        if (!A[m][0]) return;     // để trống: ngôn ngữ này chưa có cách tìm ấy
        var o = btn('ao-opt'), s = el('span'); o._m = m; o.setAttribute('role', 'menuitemradio'); o.setAttribute('aria-checked', String(m === mode)); o.tabIndex = -1;
        s.appendChild(el('b', null, A[m][0])); s.appendChild(el('small', null, A[m][1])); o.appendChild(s);
        o.addEventListener('click', function () { toggle(false); viaButton = false; setMode(m); inp.focus({ preventScroll: true }); if (inp.value.trim() && m !== 'meaning') render(); });
        opts.push(o); group.appendChild(o);
      });
      b.addEventListener('click', function () { toggle(tray.hidden); });
      b.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown') { e.preventDefault(); toggle(true); } });
      tray.addEventListener('keydown', function (e) {
        var i = opts.indexOf(document.activeElement), n = opts.length, to = { ArrowDown: (i + 1) % n, ArrowUp: (i - 1 + n) % n, Home: 0, End: n - 1 }[e.key];
        if (to !== undefined) { e.preventDefault(); opts[to].focus(); }
      });
      row.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !tray.hidden) { e.preventDefault(); toggle(false); b.focus({ preventScroll: true }); } });
      row.addEventListener('focusout', function (e) { if (e.relatedTarget && !row.contains(e.relatedTarget)) toggle(false); });
      d._shut = function () { toggle(false); };     // bấm ra ngoài: inline() gọi
      inp.addEventListener('focus', function () { if (!tray.hidden) toggle(false); });
      d.addEventListener('keydown', function (e) {
        if (mode === 'title' || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
        var all = stops(), i = all.indexOf(document.activeElement); if (i < 0) return;
        e.preventDefault(); if (e.key === 'ArrowUp' && !i) inp.focus(); else (all[i + (e.key === 'ArrowDown' ? 1 : -1)] || all[i]).focus();
      });
      row.appendChild(b); row.appendChild(tray);
    }
    // Trang chủ: thay liên kết bằng ô gõ thật; khung kết quả nằm trong .hm-row, đè lên phần dưới nên không đẩy trang
    function inline() {
      var a = row.querySelector('.hm-find'), f = el('div', 'hm-find'), sp = a.querySelector('span'), vv = window.visualViewport, main = row.closest('main'), inside = false;
      while (a.firstChild) f.appendChild(a.firstChild);
      f.replaceChild(inp, sp); a.replaceWith(f); d.id = 'hm-pop'; d.hidden = true; row.appendChild(d);
      // Vừa phần màn hình còn thấy (trừ bàn phím ảo); chật quá (thường là điện thoại) thì cuộn cho ô tìm lên sát mép trên
      function fit(move) {
        var z = parseFloat(getComputedStyle(main).zoom) || 1, b = f.getBoundingClientRect(), k = z !== 1 && Math.abs(b.width / f.offsetWidth - z) > 0.03 ? z : 1;   // trình duyệt đời cũ trả toạ độ chưa nhân zoom
        var y = vv ? vv.offsetTop : 0, top = b.top * k, low = b.bottom * k + 10 * z, end = y + (vv ? vv.height : window.innerHeight) - 10;
        if (move && (top < y || end - low < (window.matchMedia('(hover:none)').matches ? 300 : 200) * z)) { var dy = top - y - 10, was = window.scrollY; window.scrollBy({ top: dy, behavior: 'instant' }); low -= window.scrollY - was; }
        d.style.maxHeight = Math.max(120, end - low) / z + 'px';
      }
      d._open = function () { if (!d.hidden) return; d.hidden = false; inp.setAttribute('aria-expanded', 'true'); fit(true); };
      d.close = function () { if (mic && !inp.value.trim()) mic.cancel(); d.hidden = true; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); };
      var chip = btn('hm-sc'), name = el('span'); chip.hidden = true; chip.appendChild(name); chip.appendChild(svg('<path d="M7 7l10 10M17 7 7 17"/>')); f.insertBefore(chip, inp);
      function setScope(s) { scope = s; chip.hidden = !s; f.classList.toggle('scoped', !!s); name.textContent = s ? T.scope[s] : ''; chip.title = T.unscope; chip.setAttribute('aria-label', s ? T.scope[s] + '. ' + T.unscope : ''); scopeButtons(); out.textContent = ''; if (inp.value.trim()) render(); }
      chip.addEventListener('click', function () { setScope(''); inp.focus(); });
      options(f);
      d._home = function (sec, s) {
        if (mode !== 'title' && (sec || (s && mode === 'meaning'))) setMode('title');
        if (!sec) { if (s != null) setScope(s); inp.focus(); return; }
        inp.value = ''; render(); d._open();
        drawLists(sec).then(function () { var h = pv.querySelector('[data-k]'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } });
      };
      if (vv) vv.addEventListener('resize', function () { if (!d.hidden) fit(row.contains(document.activeElement)); });
      inp.addEventListener('focus', function () { loadCat().catch(function () { }); });
      inp.addEventListener('click', function () { if (d.hidden && inp.value.trim()) render(); });
      row.addEventListener('keydown', function (e) { if (e.key !== 'Escape' || e.isComposing || d.hidden) return; e.preventDefault(); d.close(); inp.focus({ preventScroll: true }); });
      row.addEventListener('focusout', function (e) { if (e.relatedTarget && !row.contains(e.relatedTarget)) d.close(); });
      // pointerup vì iPhone không gửi click ở chỗ trống; kéo cuộn trang thì không tính là bấm ra ngoài
      document.addEventListener('pointerdown', function (e) { inside = !!e.target.closest('.hm-row,.info-tip'); }, true);
      document.addEventListener('pointerup', function (e) { if (inside || e.target.closest('.hm-row,.info-tip')) return; d._shut(); if (!d.hidden) d.close(); }, true);
    }
    if (!row) d.addEventListener('close', function () { if (mic) mic.cancel(); inp.value = ''; render(); });
    // sec: 'saved' hoặc 'recent' thì đưa danh sách ấy lên đầu tầm nhìn và không bật bàn phím của điện thoại
    d._focus = function (sec) {
      if (!sec) inp.focus();
      drawLists().then(function () { var h = sec && pv.querySelector('[data-k=' + sec + ']'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); body.scrollTop += h.getBoundingClientRect().top - body.getBoundingClientRect().top; } });
    };
    return d;
  }
  var home = document.querySelector('.hm-row'); if (home && home.querySelector('.hm-find')) spd = buildSpot(home); else home = null;
  function openSpot(sec, scope) { if (home) { spd._home(sec, scope); return; } if (!spd) spd = buildSpot(); document.querySelectorAll('.menu').forEach(function (m) { m.hidden = true; }); if (!spd.open) spd.showModal(); spd._focus(sec); }

  // ---- nút trên đầu trang: Tìm và Cài đặt; hai nút nền và cỡ chữ cũ đã nằm trong hộp cài đặt ----
  var anchor = document.getElementById('read-btn') || document.getElementById('skin-btn'), bs = btn('btn', T.find); bs.title = T.findBtn; bs.appendChild(svg('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>'));
  var bg = btn('btn', T.setBtn); bg.title = T.setBtn; bg.setAttribute('aria-haspopup', 'dialog'); bg.appendChild(svg('<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>'));
  bs.addEventListener('click', function (e) { e.stopPropagation(); openSpot(); });
  // Trang chủ: hai lối tắt mở danh sách ngay dưới ô tìm; không có JavaScript thì chúng là liên kết tới mục lục
  document.querySelectorAll('a[data-spot]').forEach(function (a) {
    var k = a.getAttribute('data-spot'); a.setAttribute('role', 'button');
    a.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); e.stopPropagation(); openSpot(k, a.getAttribute('data-scope')); });
    a.addEventListener('keydown', function (e) { if (e.key === ' ') { e.preventDefault(); openSpot(k, a.getAttribute('data-scope')); } });
  }); bg.addEventListener('click', function (e) { e.stopPropagation(); openSettings(); });
  if (anchor) { wrap.insertBefore(bs, anchor); wrap.insertBefore(bg, anchor); } else { wrap.appendChild(bs); wrap.appendChild(bg); }
  ['read-btn', 'skin-btn', 'read-menu', 'skin-menu'].forEach(function (id) { var e = document.getElementById(id); if (e) { e.hidden = true; e.style.display = 'none'; } });
  document.addEventListener('keydown', function (e) {
    // Ctrl + K (máy Mac: Cmd + K) mở ô tìm ở mọi chỗ, trừ khi một hộp khác đang mở
    if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === 'k') { if (!document.querySelector('dialog[open]')) openSpot(); e.preventDefault(); return; }
    if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
    var t = e.target, tag = t && t.tagName; if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable) || document.querySelector('dialog[open]')) return;
    e.preventDefault(); openSpot();
  });
})();
