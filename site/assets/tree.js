// Cây thư mục Tam tạng: nạp tree.json tĩnh, gập mở bằng <details>, ô lọc nhanh chạy cục bộ (không gửi chữ gõ đi đâu, không lưu gì).
(function () {
  var box = document.getElementById('tree'), btn = document.getElementById('tree-btn'), shell = document.querySelector('.shell');
  if (!box || !shell) return;
  var vi = document.documentElement.lang !== 'en';
  var T = vi ? { ph: 'Lọc theo tên', lab: 'Lọc cây thư mục', all: 'Tất cả', none: 'Không có mục khớp', n: ' mục khớp', open: 'Mở cây thư mục', close: 'Đóng cây thư mục', nav: 'Cây thư mục Tam tạng', lang: 'Tiếng Việt', texts: ' bài', textsL: 'Mở danh sách bài của trang này', two: 'Pāli – Việt', pos: 'Vị trí của trang đang đọc', ilab: 'Về ô lọc và hai nút bên cạnh', cl: 'Thu gọn tất cả', ex: 'Mở rộng tất cả', tip: 'Gõ một phần tên bài hoặc chương để lọc cây; có dấu hay không dấu đều được, nhiều từ thì mục phải có đủ các từ. Thư mục có bài khớp tự mở; xoá chữ thì cây thu gọn lại. Hai nút bên cạnh thu gọn về tên các bộ hoặc mở rộng mọi thư mục; không đổi trang đang đọc. Chữ gõ chỉ xử lý trong trình duyệt của quý vị, không gửi đi đâu và không được lưu.' }
              : { ph: 'Filter by name', lab: 'Filter the tree', all: 'All', none: 'No match', n: ' matches', open: 'Open the tree', close: 'Close the tree', nav: 'Tipiṭaka tree', lang: 'Vietnamese', texts: ' texts', textsL: 'Open the list of texts on this page', pos: 'Where this page sits', ilab: 'About the filter and the two buttons beside it', cl: 'Collapse all', ex: 'Expand all', tip: 'Type part of a book or chapter name to filter the tree; with or without diacritics; with several words, an entry must have all of them. Folders with a match open by themselves; clearing the box folds the tree again. The two buttons beside it fold the tree back to the book names or expand every folder; they do not change the page you are reading. What you type stays in your browser: it is not sent anywhere or saved.' };
  // Bỏ dấu để lọc "pārājika" bằng "parajika"; cùng quy tắc foldKey của website (ṃ ṁ về m, đ về d).
  function fold(x) { return x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/\s+/g, ' ').trim(); }
  var here = location.pathname.split('/').pop().replace(/\.html$/, '') || 'index';
  // Cây riêng của một ấn bản Pāli (/pali/): data-root là gốc của các trang ấy, tên tiếng Anh nằm ở khoá e, bản Anh giữ ?lang=en
  var own = shell.getAttribute('data-root'), query = own && !vi ? '?lang=en' : '';
  var items = [], root = new URL(own || '../vi/', new URL(shell.getAttribute('data-tree'), location.href)).href;
  function build(nodes, ul, depth, dir) {   // dir: thư mục của Tạng, lấy theo khoá k ở tầng trên cùng
    nodes.forEach(function (n) {
      if (!vi && n.e) n.t = n.e;
      if (depth === 0) dir = root + (n.k || 'vinaya') + '/';
      var li = document.createElement('li'); if (depth === 0) { li.className = 't0'; if (n.k) li.setAttribute('data-k', n.k); }
      var rec = { li: li, key: fold((n.g ? n.g + ' ' : '') + n.t), t: n.t, depth: depth };
      if (n.g) { var g = document.createElement('span'); g.className = 'tg'; g.textContent = n.g; li.appendChild(g); }   // tên phẩm, trên bài đầu phẩm
      var link = null;
      if (n.i) { link = document.createElement('a'); link.href = dir + n.i + '.html' + query; link.textContent = n.t; if (n.i === here) link.setAttribute('aria-current', 'page'); }
      else if (n.p) { link = document.createElement('a'); link.href = dir + n.p + '.html' + query + '#' + n.s; link.textContent = n.t; }   // bài nằm trong trang gộp: p là mã trang, s là neo
      if (n.c && n.c.length) {
        var d = document.createElement('details'), sm = document.createElement('summary');
        if (link) sm.appendChild(link); else sm.appendChild(document.createTextNode(n.t));
        if (n.i === here) sm.className = 'cur';
        d.appendChild(sm); var u2 = document.createElement('ul'); d.appendChild(u2); li.appendChild(d);
        rec.det = d; rec.sub = build(n.c, u2, depth + 1, dir);
      } else if (link) li.appendChild(link); else li.appendChild(document.createTextNode(n.t));
      rec.cur = n.i === here; rec.n = n; rec.dir = dir; ul.appendChild(li); items.push(rec); rec.parent = null; rec.sub = rec.sub || [];
      rec.sub.forEach(function (c) { c.parent = rec; });
      ul._recs = (ul._recs || []).concat([rec]);
    });
    return ul._recs;
  }
  // Địa chỉ của một mục cấp trên: có trang riêng thì tới trang ấy; không có thì tới mục lục, đúng chỗ của mục (#<bài đầu của mục>~<tầng>)
  function firstText(n) { return n.i || n.p || (n.c || []).reduce(function (id, c) { return id || firstText(c); }, ''); }
  function upHref(r) {
    if (r.n.i) return r.dir + r.n.i + '.html' + query;
    var index = (own ? root : r.dir) + 'index.html' + query;
    return r.depth ? index + '#' + firstText(r.n) + '~' + r.depth : index + (own ? '#' + r.n.k : '');
  }
  // Ở trang mục lục: mở các khung chứa mục ghi trong địa chỉ rồi cuộn tới tên mục; không thấy tên thì tới bài đầu của mục
  function goToEntry() {
    var h = /^#([\w-]+)~(\d)$/.exec(location.hash), main = document.getElementById('main'); if (!h || !main) return;
    var link = [].slice.call(main.querySelectorAll('a[href]')).filter(function (a) { return a.getAttribute('href').split(/[?#]/)[0].split('/').pop() === h[1] + '.html'; })[0];
    if (!link) return;
    var r = items.filter(function (x) { return x.depth === +h[2] && x.sub.length && firstText(x.n) === h[1]; })[0], to = link;
    if (r) [].slice.call(main.querySelectorAll('.vwork,.vgrp,.pg,.bk-g,.bk-p,.bk-n,.bk-n .lv,.bk-n .le,.sg summary > span,.sg-p > span,.sg-v > span')).forEach(function (e) {
      if (e.compareDocumentPosition(link) & 4 && e.textContent.split(' › ').some(function (t) { return fold(t) === fold(r.t); })) to = e;   // tên phẩm ở mục lục có thể ghép nhiều tầng: "A › B"
    });
    for (var d = link.parentElement; d; d = d.parentElement) if (d.tagName === 'DETAILS') d.open = true;
    to.style.scrollMarginTop = '16px'; to.scrollIntoView({ block: 'start', behavior: 'instant' });
  }
  // Trang của một phẩm gồm nhiều bài ngắn (khung danh sách #texts): thanh vị trí nói đang ở bài nào, kèm nút "77 bài" mở danh sách.
  function textList(bar) {
    var list = document.getElementById('texts'), name = bar.querySelector('.rl'); if (!list) return;
    var rows = [].slice.call(list.querySelectorAll('a')).map(function (a) { var s = a.querySelector('span'); return { e: document.getElementById(a.hash.slice(1)), t: [a.querySelector('b').textContent, s && s.textContent].filter(Boolean).join('. ') }; });      // bài nguồn không đặt tên thì chỉ có số; vatthugāthā thì chỉ có tên
    var h1 = document.querySelector('.read h1'), first = ((vi && h1.querySelector('.lv')) || h1.querySelector('.le') || h1).textContent, go = document.createElement('a'), wait = false;
    go.className = 'rn'; go.href = '#texts'; go.textContent = rows.length + T.texts; go.setAttribute('aria-label', T.textsL);
    go.addEventListener('click', function () { list.open = true; });      // mở khung trước, rồi trình duyệt tự cuộn tới neo
    if (location.hash === '#texts') list.open = true;
    bar.appendChild(go);
    function show() {
      wait = false; var t = first;
      // bài đang đọc: bài cuối cùng có mép trên đã lên tới một phần tư màn hình; ở đầu trang (còn thấy danh sách) thì để tên phẩm
      if (rows[0].e.getBoundingClientRect().top < 60) rows.every(function (r) { if (r.e.getBoundingClientRect().top > Math.min(160, innerHeight / 4)) return false; t = r.t; return true; });
      if (name.textContent !== t) name.textContent = t;
    }
    addEventListener('scroll', function () { if (!wait) { wait = true; requestAnimationFrame(show); } }, { passive: true });
    show();
  }
  function init(tree) {
    var f = document.createElement('div'); f.className = 'tf';
    var inp = document.createElement('input'); inp.type = 'search'; inp.placeholder = T.ph; inp.setAttribute('aria-label', T.lab); inp.autocomplete = 'off';
    var cnt = document.createElement('span'); cnt.className = 'cnt'; cnt.setAttribute('aria-live', 'polite');
    var ib = document.createElement('button'); ib.type = 'button'; ib.className = 'ibtn'; ib.textContent = 'i'; ib.setAttribute('aria-expanded', 'false'); ib.setAttribute('aria-controls', 'tree-i'); ib.setAttribute('aria-label', T.ilab);
    function tb(cls, label, path) { var b = document.createElement('button'); b.type = 'button'; b.className = 'tbtn ' + cls; b.setAttribute('aria-label', label); b.title = label; b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + path + '</svg>'; return b; }
    // Hai nút: thu gọn (hai mũi tên hướng vào nhau) và mở rộng (hai mũi tên hướng ra)
    var bc = tb('tcl', T.cl, '<path d="M7 4l5 5 5-5M7 20l5-5 5 5"/>'), be = tb('tex', T.ex, '<path d="M7 9l5-5 5 5M7 15l5 5 5-5"/>');
    var row = document.createElement('div'); row.style.cssText = 'display:flex;gap:6px;align-items:center'; inp.style.flex = '1'; inp.style.minWidth = '0'; row.appendChild(inp); row.appendChild(bc); row.appendChild(be); row.appendChild(ib);
    // Thu gọn: Tạng mở sẵn để thấy tên các Bộ, các tầng dưới gập. Mở rộng: mở hết.
    function setAll(o) { items.forEach(function (r) { if (r.det) r.det.open = o || r.depth === 0; }); }
    // Trạng thái gọn lúc vào trang và sau khi xoá ô lọc: thêm nhánh chứa bài đang đọc
    function rest() { setAll(false); items.forEach(function (r) { if (r.cur) for (var p = r; p; p = p.parent) if (p.det) p.det.open = true; }); }
    function toCur() { var c = box.querySelector('[aria-current=page]'); if (c && box.scrollTo) { var y = c.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop - box.clientHeight / 3; box.scrollTop = Math.max(0, y); } }
    bc.addEventListener('click', function () { setAll(false); });
    be.addEventListener('click', function () { setAll(true); });
    var tip = document.createElement('div'); tip.className = 'itip'; tip.id = 'tree-i'; tip.hidden = true; tip.textContent = T.tip;
    f.appendChild(row); f.appendChild(tip); f.appendChild(cnt); box.appendChild(f);
    var top = document.createElement('ul'); box.appendChild(top); build(tree, top, 0);
    rest();
    function filter() {
      var q = fold(inp.value), hits = 0;
      if (!q) { items.forEach(function (r) { r.li.hidden = false; }); cnt.textContent = ''; rest(); toCur(); return; }
      var toks = q.split(' ');
      items.forEach(function (r) { r.m = toks.every(function (t) { return r.key.indexOf(t) >= 0; }); r.below = false; if (r.m) hits++; });
      items.forEach(function (r) { if (r.m || r.below) { if (r.parent) r.parent.below = true; } });   // con đứng trước cha trong mảng
      items.forEach(function (r) {
        var up = false; for (var p = r.parent; p; p = p.parent) if (p.m) up = true;
        r.li.hidden = !(r.m || r.below || up);   // thư mục có tên khớp thì vẫn xem được các bài bên trong
        if (r.det) r.det.open = r.below;         // chỉ mở khi có mục khớp nằm bên trong
      });
      cnt.textContent = hits ? hits + T.n : T.none; box.scrollTop = 0;
    }
    inp.addEventListener('input', filter);
    // Cây về sau khi trang đã cuộn tới #neo hoặc chỗ đang đọc: cột chữ hẹp lại, trang dài thêm. Nhớ đoạn đang nằm đầu màn hình để trả nó về đúng chỗ.
    var keep = scrollY > 0 && [].slice.call(document.querySelectorAll('.rw,.tx h2')).filter(function (e) { return e.getBoundingClientRect().bottom > 48; })[0], keepY = keep && keep.getBoundingClientRect().top;
    box.classList.add('on'); shell.classList.add('has-tree'); box.setAttribute('aria-label', T.nav);
    // Thanh vị trí cố định khi cuộn: Tạng › tập › chương › bài (các tầng trên là liên kết, bài đang đọc thì không), kèm nhãn ngôn ngữ của bản đọc (học từ cách TipitakaPali.org đặt đường dẫn dưới thanh tab).
    var here_r = items.filter(function (r) { return r.cur; })[0], main = document.getElementById('main');
    if (here_r && main) {
      var path = []; for (var q = here_r; q; q = q.parent) path.unshift(q);
      var bar = document.createElement('nav'); bar.className = 'rbar'; bar.setAttribute('aria-label', T.pos);
      var tag = document.createElement('span'); tag.className = 'rtag'; tag.textContent = T.two && document.querySelector('.read.bi') ? T.two : (shell.getAttribute('data-tag') || T.lang); bar.appendChild(tag);
      // Tương Ưng có tới bảy tầng, Tập Yếu có sáu: chỉ giữ Tạng, tầng ngay trên và trang đang đọc; các tầng giữa gộp thành "…", rê chuột thì hiện tên
      var mid = path.length > 4 ? path.splice(1, path.length - 3, null).map(function (r) { return r.t; }) : [];
      path.forEach(function (r, k) {
        var last = k === path.length - 1;
        if (k) { var sp = document.createElement('span'); sp.className = 'rsep'; sp.setAttribute('aria-hidden', 'true'); sp.textContent = '›'; if (!last) sp.className += k < path.length - 2 ? ' rx' : ' ry'; bar.appendChild(sp); }
        var e = document.createElement(last || !r ? 'span' : 'a'); if (!last && r) e.href = upHref(r); e.className = 'rc' + (last ? ' rl' : (k === path.length - 2 ? ' rp' : (k ? ' rx' : ' rf'))); e.textContent = r ? r.t : '…'; if (mid.length && k === 1) e.title = mid.join(' › '); if (last) e.setAttribute('aria-current', 'page'); bar.appendChild(e);
      });
      main.insertBefore(bar, main.firstChild);
      textList(bar);
    }
    toCur(); goToEntry();
    if (keep) scrollBy({ top: keep.getBoundingClientRect().top - keepY, behavior: 'instant' });
  }
  var bd = document.createElement('div'); bd.className = 'tree-bd'; bd.hidden = true; document.body.appendChild(bd);
  function set(o) { box.classList.toggle('open', o); bd.hidden = !o; if (btn) { btn.setAttribute('aria-expanded', String(o)); btn.setAttribute('aria-label', o ? T.close : T.open); } }
  if (btn) { btn.hidden = false; btn.setAttribute('aria-label', T.open); btn.addEventListener('click', function (e) { e.stopPropagation(); set(!box.classList.contains('open')); }); }
  bd.addEventListener('click', function () { set(false); });
  box.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
  // để reader.js (ô Tìm bài) dùng lại, không tải tree.json lần thứ hai; cây riêng của một ấn bản thì không đưa sang, ô Tìm bài cần cây chung
  var tree = fetch(shell.getAttribute('data-tree'), { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); });
  if (!own) window.tkTree = tree;
  tree.then(init).catch(function () { if (btn) btn.hidden = true; });
})();
