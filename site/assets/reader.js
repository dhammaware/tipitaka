// Hộp "Cài đặt đọc", ô tìm Spotlight (lọc cục bộ trên danh mục bài) và công tắc bố cục Cột | Thẻ | Đơn.
// Mọi thứ chạy trong trình duyệt; lựa chọn chỉ lưu ở bộ nhớ cục bộ của trình duyệt (xem Chính sách mục 2); không gọi máy chủ nào ngoài tệp tĩnh tree.json.
(function () {
  var R = document.documentElement, tk = window.tk, wrap = document.querySelector('header.top .wrap');
  if (!tk || !wrap || typeof HTMLDialogElement !== 'function') return;
  var vi = R.lang !== 'en';
  var T = vi ? {
    set: 'Cài đặt đọc', setBtn: 'Mở cài đặt đọc', find: 'Tìm bài', findBtn: 'Tìm bài (phím / hoặc Ctrl + K)', close: 'Đóng', done: 'Xong', saved: 'Lựa chọn tự lưu trong trình duyệt của quý vị.', nosave: 'Trình duyệt không cho lưu; lựa chọn chỉ dùng trong lần xem này.',
    skin: 'Giao diện', text: 'Chữ', size: 'Cỡ chữ', font: 'Kiểu chữ', lay: 'Bố cục', backup: 'Sao lưu',
    lays: ['Cột', 'Thẻ', 'Đơn'], auto: 'Tự động', layNar: 'Màn hình này hẹp nên kiểu Cột hiện như kiểu Đơn.', layNoBi: 'Bố cục áp dụng cho bài có cả Pāli và tiếng Việt.', layVo: 'Trang này chỉ có tiếng Việt nên dùng kiểu Đơn.',
    exp: 'Xuất cài đặt', imp: 'Nhập cài đặt', rst: 'Khôi phục mặc định', rst2: 'Bấm lần nữa để xác nhận',
    okExp: 'Đã tạo tệp cài đặt.', okImp: 'Đã nhập cài đặt.', badImp: 'Tệp không đúng dạng; không có gì thay đổi.', bigImp: 'Tệp quá lớn (tối đa 256 KB); không có gì thay đổi.', okRst: 'Đã khôi phục mặc định.',
    tabs: ['Pāli', 'Việt'], tabsLab: 'Chọn thứ tiếng để đọc',
    scope: { vinaya: 'Luật tạng', sutta: 'Kinh tạng', abhidhamma: 'Thắng pháp' }, unscope: 'Bỏ giới hạn, tìm trong mọi tạng',
    ph: 'Tên bài, chương', fLab: 'Tìm trong danh mục bài', fail: 'Chưa tải được danh mục; xin thử lại sau.', exHead: 'Cách gõ', ex: [['parajika', 'có dấu hay không dấu đều được'], ['uong ru', 'nhiều từ, chỉ cần gõ đầu mỗi từ'], ['aniyata 2', 'tên nhóm và số điều học'], ['bu np 11', 'tên tắt; bu là Tỳ khưu, bi là Tỳ khưu ni'], ['5.2.1', 'số mục in trong sách'], ['dhp 21', 'kệ 21 của Pháp Cú; iti 3, ud 1.4 cũng được'], ['dn 16', 'bài số 16 của Trường Bộ, chữ Pāli; mn 10 là bài số 10 của Trung Bộ']], noneTip: 'Xin mời tìm chữ này trong nội dung bài ở bên dưới.', n: ' mục', noTitle: 'Chưa thấy tên bài khớp.', inBtn: 'Tìm trong nội dung bài', pitaka: { vinaya: 'Tạng Luật', sutta: 'Tạng Kinh', abhidhamma: 'Tạng Thắng pháp', bjt: 'Pāli Tích Lan (BJT)', ms: 'Pāli Miến Điện (Mahāsaṅgīti)' }, nikaya: { dn: 'Trường Bộ', mn: 'Trung Bộ', sn: 'Tương Ưng Bộ', an: 'Tăng Chi Bộ', kn: 'Tiểu Bộ', vp: 'Tạng Luật', ap: 'Tạng Thắng Pháp' }, pickNk: 'chọn bộ', inPk: function (t) { return 'Tìm trong ' + t; }, inMb: function (n) { return 'khoảng ' + String(n).replace('.', ',') + ' MB'; }, inLoad: 'Đang tải chỉ mục…', inFail: 'Chưa tải được chỉ mục; xin thử lại sau.', hit: 'Chữ khớp từ ô tìm', hitOff: 'Bỏ tô', hitPane: ['Tạm hiện thẻ Pāli', 'Tạm hiện thẻ Việt'], hitI: 'Trang tới đúng đoạn quý vị vừa chọn và tô chữ khớp. Khi đoạn ấy thuộc bản Pāli hoặc thẻ đang ẩn, trang tạm chuyển sang cho lần xem này; lựa chọn đã lưu của quý vị giữ nguyên. Bấm “Bỏ tô” để trở lại như cũ. Chữ khớp đã được xoá khỏi bộ nhớ tạm ngay khi trang mở.',
    sv: 'Lưu bài này', svP: 'Lưu trang này', svd: 'Đã lưu', svl: 'Xem danh sách', saved_h: 'Bài đã lưu', rec_h: 'Đọc gần đây', sv0: 'Chưa có bài nào. Mở một bài rồi bấm “Lưu bài này” hoặc “Lưu trang này”.', rec_on: 'Nhớ bài đọc gần đây', rec0: 'Chưa có bài nào. Từ nay, bài quý vị mở sẽ hiện ở đây.', all: 'Hiện tất cả', less: 'Thu gọn', rmS: 'Bỏ lưu: ', rmR: 'Bỏ khỏi danh sách: ', full: 'Đã đủ 200 bài; xin bỏ bớt một bài trước khi lưu thêm.', noL: 'Trình duyệt không cho lưu nên danh sách chỉ giữ tới khi rời trang này.', rstN: 'Việc này xoá cả bài đã lưu và bài đọc gần đây.',
    i: { saved: 'Danh sách này được lưu trong trình duyệt này. Bấm dấu nhân để bỏ một bài. Tệp “Xuất cài đặt” có kèm danh sách này.', rec: 'Khi bật, trình duyệt nhớ 20 bài mở gần nhất, không ghi ngày giờ. Danh sách được lưu trên máy này và không có trong tệp xuất. Tắt thì danh sách được xoá.', sv: 'Đánh dấu bài để tìm lại nhanh: danh sách nằm trong ô Tìm bài (nút kính lúp ở đầu trang). Bấm lần nữa để bỏ lưu.', svP: 'Nút này lưu cả trang. Danh sách nằm trong ô Tìm bài (nút kính lúp ở đầu trang), ghi tên đầu trang. Bấm lần nữa để bỏ lưu.', skin: 'Chọn màu nền cho trang. “Tự động” theo chế độ sáng hoặc tối của thiết bị.', text: 'Chỉnh cỡ chữ và kiểu chữ của phần đọc. Có chân hợp với đọc lâu; Không chân gọn hơn; Phông của máy dùng chữ sẵn có trên thiết bị.', lay: 'Cột: Pāli và Việt đặt cạnh nhau (màn hình rộng). Thẻ: xem một thứ tiếng mỗi lần, chuyển bằng hai thẻ. Đơn: một cột, Pāli rồi đến Việt ở từng đoạn.', backup: 'Xuất ghi các lựa chọn trên và bộ chữ Pāli thành một tệp ngay trên máy của quý vị. Nhập đọc lại tệp ấy và thay các lựa chọn hiện có; bài đã lưu thì gộp thêm, không mất bài nào. Không có gì được tải lên. Khôi phục mặc định xoá các lựa chọn đã nhớ, bài đã lưu và bài đọc gần đây.', inside: 'Tìm trong chữ Việt và chữ Pāli của các bài đã đăng. Chưa tìm trong chú thích cuối bài. Với hai bản Pāli, xin bấm tên ấn bản rồi chọn bộ kinh. Mỗi Tạng và mỗi bộ có một tệp chỉ mục riêng, chỉ tải khi quý vị chọn tìm phần ấy; dung lượng ghi trên nút. Trình duyệt tìm ngay trên thiết bị của quý vị. Gõ có dấu thì tìm đúng dấu, gõ không dấu cũng được. Tiếng Việt khớp trọn từng tiếng; chữ Pāli dài khớp cả khi đuôi từ đổi. Gõ nhiều tiếng thì chỉ hiện chỗ có đúng cụm ấy; các chỗ khớp ít hơn nằm sau nút ghi sẵn số lượng, bấm để mở.', find: 'Ô này lọc tên bài và chương trong danh mục. Tên tắt của tám nhóm điều học: pj pārājika, ss saṅghādisesa, ay aniyata, np nissaggiya, pc pācittiya, pd pāṭidesanīya, sk sekhiya, as adhikaraṇasamatha. Số điều đếm liền trong cả nhóm. Muốn tìm chữ trong bài, xin chọn Tạng hoặc ấn bản Pāli ở mục “Tìm trong nội dung bài” bên dưới.' },
    il: 'Giải thích: '
  } : {
    set: 'Reading settings', setBtn: 'Open reading settings', find: 'Find a text', findBtn: 'Find a text (/ or Ctrl + K)', close: 'Close', done: 'Done', saved: 'Choices are saved automatically in your browser.', nosave: 'Your browser does not allow saving; choices last only for this visit.',
    skin: 'Appearance', text: 'Text', size: 'Text size', font: 'Typeface', lay: 'Layout', backup: 'Backup',
    lays: ['Columns', 'Tabs', 'Single'], auto: 'Auto', layNar: 'On this narrow screen, Columns looks the same as Single.', layNoBi: 'Layout applies to texts that have both Pāli and Vietnamese.', layVo: 'This page has Vietnamese only, so it uses the Single layout.',
    exp: 'Export settings', imp: 'Import settings', rst: 'Restore defaults', rst2: 'Press again to confirm',
    okExp: 'The settings file was created.', okImp: 'Settings imported.', badImp: 'The file is not in the right form; nothing was changed.', bigImp: 'The file is too large (256 KB at most); nothing was changed.', okRst: 'Defaults restored.',
    tabs: ['Pāli', 'Vietnamese'], tabsLab: 'Choose the language to read',
    scope: { vinaya: 'Vinaya', sutta: 'Suttas', abhidhamma: 'Abhidhamma' }, unscope: 'Search every Piṭaka again',
    ph: 'Text or chapter', fLab: 'Search the catalogue', fail: 'The catalogue could not be loaded; please try again later.', exHead: 'How to type', ex: [['parajika', 'with or without diacritics'], ['uong ru', 'several words; the first letters of each are enough'], ['aniyata 2', 'the group and the number of the rule'], ['bu np 11', 'short name; bu is for monks, bi is for nuns'], ['5.2.1', 'the section number printed in the book'], ['dhp 21', 'verse 21 of the Dhammapada; iti 3 and ud 1.4 also work'], ['dn 16', 'text 16 of the Dīgha Nikāya, in Pāli; mn 10 is text 10 of the Majjhima']], noneTip: 'You can search for this inside the texts below.', n: ' entries', noTitle: 'No matching title.', inBtn: 'Search inside the texts', pitaka: { vinaya: 'Vinaya Piṭaka', sutta: 'Sutta Piṭaka', abhidhamma: 'Abhidhamma Piṭaka', bjt: 'Pāli of Sri Lanka (BJT)', ms: 'Pāli of Myanmar (Mahāsaṅgīti)' }, nikaya: { dn: 'Dīgha Nikāya', mn: 'Majjhima Nikāya', sn: 'Saṃyutta Nikāya', an: 'Aṅguttara Nikāya', kn: 'Khuddaka Nikāya', vp: 'Vinaya Piṭaka', ap: 'Abhidhamma Piṭaka' }, pickNk: 'books', inPk: function (t) { return 'Search the ' + t; }, inMb: function (n) { return 'about ' + n + ' MB'; }, inLoad: 'Loading the index…', inFail: 'The index could not be loaded; please try again later.', hit: 'Match from the Find box', hitOff: 'Clear', hitPane: ['For now: Pāli tab', 'For now: Vietnamese tab'], hitI: 'The page opens at the passage you chose and highlights the matching words. If the passage is in a Pāli edition or tab that is hidden, the page switches to it for this visit only; your saved choice stays as it was. Press “Clear” to go back. The matching words were removed from temporary storage as soon as the page opened.',
    sv: 'Save this text', svP: 'Save this page', svd: 'Saved', svl: 'View list', saved_h: 'Saved texts', rec_h: 'Recently read', sv0: 'Nothing here yet. Open a text and press “Save this text” or “Save this page”.', rec_on: 'Remember recently read texts', rec0: 'Nothing here yet. From now on, texts you open will appear here.', all: 'Show all', less: 'Show fewer', rmS: 'Remove from saved: ', rmR: 'Remove from the list: ', full: 'The list has 200 texts; please remove one before saving another.', noL: 'Your browser does not allow saving, so the list lasts only until you leave this page.', rstN: 'This also clears your saved and recently read texts.',
    i: { saved: 'This list stays in this browser. Press the cross to remove a text. The “Export settings” file includes this list.', rec: 'When on, your browser remembers the last 20 texts opened, without dates or times. The list stays on this device and is not in the export file. Turning this off clears the list.', sv: 'Mark a text to find it again quickly: the list is in the Find box (the magnifier at the top of the page). Press again to remove it.', svP: 'This saves the whole page. The list is in the Find box (the magnifier at the top of the page), under the name at the top of this page. Press again to remove it.', skin: 'Choose the page colours. “Auto” follows the light or dark mode of your device.', text: 'Adjust the size and typeface of the reading text. Serif suits long reading; Sans is plainer; Device font uses the font already on your device.', lay: 'Columns: Pāli and Vietnamese side by side (wide screens). Tabs: one language at a time, switched with two tabs. Single: one column, Pāli then Vietnamese for each passage.', backup: 'Export writes the choices above and your Pāli script choice to a file on your own device. Import reads that file back and replaces your current choices; saved texts are added to yours, none are lost. Nothing is uploaded. Restore defaults clears the remembered choices, your saved texts and recently read texts.', inside: 'Searches the Vietnamese and Pāli of the texts posted here. The notes at the end of each text are not searched yet. For the two Pāli editions, press the edition and then choose a book. Each Piṭaka and each book has its own index file, downloaded only when you choose to search that part; the size is on the button. Your browser searches it on your device. If you type diacritics, they must match; you may also type without them. Vietnamese is matched by whole words; longer Pāli words also match when their ending changes. For several words, only the exact phrase is shown; looser matches sit behind a button that gives their number.', find: 'This box filters the names of texts and chapters in the catalogue. Short names of the eight groups of rules: pj pārājika, ss saṅghādisesa, ay aniyata, np nissaggiya, pc pācittiya, pd pāṭidesanīya, sk sekhiya, as adhikaraṇasamatha. Rules are counted through the whole group. The texts of the Pāli editions are in Pāli; the others are in Vietnamese. To find words inside the texts, choose a Piṭaka or a Pāli edition under “Search inside the texts” below.' },
    il: 'About: '
  };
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
      armed = 0; br.textContent = T.rst; ['skin', 'zoom', 'font', 'layout'].forEach(function (k) { drop(k); cur[k] = DEF[k]; }); lput('saved', []); setRon(false); putScript('latn'); svSync(); pane = 'vn'; applyAll(); groups.forEach(function (g) { g(); }); msg.textContent = T.okRst;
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
  // ---- tìm bằng giọng nói: chỉ có nút ở trình duyệt nhận dạng được giọng nói; tự dừng sau 8 giây ----
  var Speech = window.SpeechRecognition || window.webkitSpeechRecognition, VOICE_LIMIT = 8000;
  var VT = vi ? { start: 'Tìm bằng giọng nói', stop: 'Dừng nghe', prep: 'Đang chuẩn bị. Lần đầu, có trình duyệt cần tải bộ nhận giọng nói; xin đợi đến khi hiện “Đang nghe”.', nopack: 'Trình duyệt chưa sẵn bộ nhận giọng nói. Xin thử lại, hoặc gõ vào ô.', wait: 'Đang nghe…', none: 'Chưa nghe rõ. Xin bấm nút micro và đọc lại.', deny: 'Trình duyệt chưa được phép dùng micro. Xin mở quyền micro rồi bấm lại.', fail: 'Chưa nhận được giọng nói. Xin thử lại sau, hoặc gõ vào ô.',
      tip: ' Nút micro: bấm rồi đọc tên bài, máy tự dừng sau 8 giây, hoặc bấm lần nữa để dừng. Tùy trình duyệt, giọng nói có thể được chuyển thành chữ qua máy chủ của Google, Microsoft hoặc Apple. Riêng Firefox nhận giọng ngay trên máy: lần đầu phải tải một gói lớn (tiếng Việt khoảng 750 MB), nếu hủy giữa chừng thì lần sau tải lại từ đầu. Tên Pāli có khi nghe chưa đúng; xin sửa lại trong ô.' }
    : { start: 'Search by voice', stop: 'Stop listening', prep: 'Getting ready. The first time, some browsers need to download a speech recogniser; please wait for “Listening”.', nopack: 'The browser’s speech recogniser is not ready. Please try again, or type in the box.', wait: 'Listening…', none: 'Nothing was heard clearly. Please press the microphone and say it again.', deny: 'The browser is not yet allowed to use the microphone. Please allow it and press again.', fail: 'Speech could not be recognised. Please try again later, or type in the box.',
      tip: ' Microphone: press it and say the name of a text; it stops after 8 seconds, or press again to stop. Depending on the browser, speech may be turned into text on servers of Google, Microsoft or Apple. Firefox recognises speech on your device: the first time, it downloads a large package (about 750 MB for Vietnamese, 150 MB for English), and a cancelled download starts over. Pāli names may be misheard; you can correct them in the box.' };
  // say(chữ): báo trạng thái; heard(chữ): đưa chữ nghe được vào ô tìm
  function voiceButton(say, heard) {
    var b = btn('tk-mic', VT.start), rec = null, timer = 0;
    b.title = VT.start; b.appendChild(svg('<rect x="9" y="3.5" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>'));
    function mark(on) { b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); b.setAttribute('aria-label', on ? VT.stop : VT.start); b.title = on ? VT.stop : VT.start; }
    function end() { clearTimeout(timer); rec = null; mark(false); }
    b.cancel = function () { if (rec) { var r = rec; end(); r.abort(); say(''); } };
    mark(false);
    b.addEventListener('click', function () {
      if (rec) { if (timer) rec.stop(); else b.cancel(); return; }
      var r = new Speech(), got = false, bad = '';
      r.lang = vi ? 'vi-VN' : 'en-US'; r.interimResults = true; r.continuous = false; r.maxAlternatives = 1;
      r.onresult = function (e) { if (rec !== r) return; var t = [].map.call(e.results, function (x) { return x[0].transcript; }).join(' ').replace(/[.,!?…]+\s*$/, '').trim(); if (t) { got = true; heard(t); } };
      // 8 giây tính từ lúc máy thật sự nghe: Firefox còn hỏi và tải bộ nhận giọng trước đó
      r.onstart = function () { if (rec !== r || timer) return; say(VT.wait); timer = setTimeout(function () { if (rec === r) r.stop(); }, VOICE_LIMIT); };
      r.onerror = function (e) { if (rec !== r) return; bad = e.error === 'not-allowed' ? VT.deny : e.error === 'service-not-allowed' || e.error === 'language-not-supported' ? VT.nopack : e.error === 'no-speech' ? VT.none : VT.fail; };
      r.onend = function () { if (rec !== r) return; end(); say(got ? '' : bad || VT.none); };
      rec = r; timer = 0; mark(true); say(VT.prep);
      try { r.start(); } catch (x) { end(); say(VT.fail); return; }
    });
    return b;
  }
  function fold(x) { return x.toLowerCase().normalize('NFD').replace(/[\u00ad\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/\s+/g, ' ').trim(); }
  // tách thành từ: bỏ dấu câu, tách chữ và số dính nhau (ay2 thành ay 2)
  function words(x) { return fold(x).replace(/[^a-z0-9]+/g, ' ').replace(/([a-z])(?=\d)/g, '$1 ').replace(/(\d)(?=[a-z])/g, '$1 ').trim().split(' ').filter(Boolean); }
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
      var t = !vi && n.e || n.t, m = /^(\d+)\. /.exec(t);
      var g = n.i || n.p, pre = g && /^[a-z]+/.exec(g)[0]; if (g) { var c = entry({ i: n.i, p: n.p, s: n.s, t: t, a: m && GR[pre] ? pre + m[1] : '' }, path, ''); c.i = e + '/' + c.i; c.side = ''; c.h = root + 'pali/' + e + '/' + k + '/' + g + '.html' + (vi ? '' : '?lang=en') + (n.s ? '#' + n.s : ''); out.push(c); }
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
    var d = row ? el('div', 'sd-pop') : dlg('rd-spot'); d.setAttribute('aria-label', T.find);
    var top = el('div', 'sd-top'), inp = el('input'); inp.type = 'search'; inp.placeholder = T.ph; inp.setAttribute('aria-label', T.fLab); inp.autocomplete = 'off'; inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-expanded', String(!row)); inp.setAttribute('aria-controls', 'sd-list');
    if (row) inline(); else {
    var ii = info(T.i.find, T.find), x = btn('btn', T.close); x.appendChild(svg('<path d="M6 6l12 12M18 6 6 18"/>')); x.addEventListener('click', function () { d.close(); });
    top.appendChild(inp); top.appendChild(ii.b); top.appendChild(x); d.appendChild(top); var tw = el('div', 'sd-tip'); tw.appendChild(ii.t); d.appendChild(tw);
    }
    var mic = null;
    if (Speech) {
      // lời báo nằm ngay dưới ô, để trên điện thoại vẫn thấy khi danh sách dài
      var vs = el('p', 'rd-note tk-vs'); vs.setAttribute('aria-live', 'polite');
      mic = voiceButton(function (msg) { vs.textContent = msg; if (row) { if (msg) d._open(); else if (!inp.value.trim()) d.close(); } }, function (t) { inp.value = t; render(); });
      if (row) { inp.parentNode.appendChild(mic); var hmTip = document.getElementById('hm-i0'); if (hmTip) hmTip.appendChild(document.createTextNode(VT.tip)); }
      else { top.insertBefore(mic, ii.b); ii.t.appendChild(document.createTextNode(VT.tip)); }
    }
    var ex = el('div', 'sd-ex'), list = el('ul', 'sd-list'); list.id = 'sd-list'; list.setAttribute('role', 'listbox'); var st = el('p', 'rd-note'); st.setAttribute('aria-live', 'polite');
    ex.appendChild(el('p', 'rd-lab', T.exHead)); T.ex.forEach(function (e) { var p = el('p', 'sd-exr'); p.appendChild(el('code', null, e[0])); p.appendChild(document.createTextNode(' — ' + e[1])); ex.appendChild(p); });
    var body = el('div', 'sd-body'); if (vs) body.appendChild(vs); body.appendChild(ex); body.appendChild(list); body.appendChild(st); d.appendChild(body);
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
    function show() { if (!on.length || !inp.value.trim()) return; var part = on.filter(function (x) { return inScope(x.k); }); if (part.length) window.tkSearch.draw(out, inp.value, lang, byId, part); else out.textContent = ''; if (noT) st.textContent = T.noTitle; }
    function inside() { if (!on.length) return; clearTimeout(timer); timer = setTimeout(show, 120); }
    // Nút của từng phần đã có chỉ mục, phần đang đọc đứng đầu. Ấn bản Pāli có hai bước: bấm ấn bản để hiện các bộ, rồi chọn bộ. Không tự tải phần nào.
    function pitakaButtons() {
      return kinds || (kinds = fetch(assets + 'search-index.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (m) {
        gn.textContent = ''; var all = Object.keys(m.mb), top = function (k) { return k === here ? 0 : ed && k.split('/')[0] === ed ? 1 : 2; }, eds = {};
        var ks = all.slice().sort(function (x, y) { return top(x) - top(y) || all.indexOf(x) - all.indexOf(y); });
        ks.forEach(function (k) {
          var p = k.split('/'), b = btn('ft-b'); b._k = k; b.appendChild(svg('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>')); b.appendChild(el('span', null, p[1] ? T.nikaya[p[1]] : T.inPk(T.pitaka[k]))); b.appendChild(el('span', 'ft-mb', T.inMb(m.mb[k])));
          b.addEventListener('click', function () { choose(k, b, ks); }); (p[1] ? eds[p[0]] || (eds[p[0]] = editionGroup(p[0])) : gb).appendChild(b);
        });
        scopeButtons();
      }).catch(function () { kinds = null; gn.textContent = T.inFail; }));
    }
    function editionGroup(e) {
      var g = el('div', 'ft-ed'), b = btn('ft-b ft-eb'), bs = el('div', 'ft-bs'); b.appendChild(el('span', null, T.inPk(T.pitaka[e]))); b.appendChild(el('span', 'ft-mb', T.pickNk));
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
    var act = -1, items = [];
    function setAct(i, still) { items.forEach(function (li, k) { li.setAttribute('aria-selected', String(k === i)); li.classList.toggle('on', k === i); }); act = i; if (items[i]) { if (still) body.scrollTop = 0; else items[i].scrollIntoView({ block: 'nearest' }); inp.setAttribute('aria-activedescendant', items[i].id); } }
    function render() {
      list.textContent = ''; items = []; act = -1; var q = fold(inp.value); ex.hidden = !!q || !!row; pv.hidden = !!q; st.textContent = ''; noT = false; fx.hidden = !q;
      if (row) { if (q) d._open(); else d.close(); }
      if (!q) return;
      pitakaButtons();
      if (!cat) { loadCat().then(function () { if (!d.hidden) render(); }, function () { st.textContent = T.fail; }); return; }
      var toks = words(q), raw = inp.value.toLowerCase().normalize('NFC').trim(), id = q.replace(/\s+/g, ''), hits = [];
      if (!toks.length) return;
      // cùng hạng thì mục khớp đúng dấu đứng trước, rồi theo thứ tự trong sách
      cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; var k = rank(c, toks, id); if (k >= 0) hits.push({ c: c, sc: k * 2 + (c.raw.indexOf(raw) >= 0 ? 0 : 1), o: ord }); });
      // không khớp gì: thử coi khoảng trắng là thừa ("sati patthana" là satipatthana), vì máy nghe hay tách từ Pāli
      if (!hits.length && toks.length > 1 && id.length > 5 && !/\d/.test(id)) {
        var joined = new RegExp('(^| )' + toks.join(' ?'));
        cat.forEach(function (c, ord) { if (scope && c.h.indexOf('/' + scope + '/') < 0) return; if (joined.test(c.w.join(' '))) hits.push({ c: c, sc: 10, o: ord }); });
      }
      hits.sort(function (a, b) { return a.sc - b.sc || a.o - b.o; });
      if (!hits.length) { noT = true; st.textContent = on.length ? T.noTitle : T.noTitle + ' ' + T.noneTip; inside(); return; }
      hits.slice(0, 12).forEach(function (h, k) {
        var li = el('li'), a = el('a'); li.id = 'sd-o' + k; li.setAttribute('role', 'option'); a.href = h.c.h + (h.sc < 4 && h.c.code === 'dhp' && /^\d+$/.test(toks[toks.length - 1]) ? '#k' + toks[toks.length - 1] : ''); a.appendChild(el('span', 'sd-t', h.c.t)); var p = el('span', 'sd-p'); if (h.c.a) p.appendChild(el('code', 'sd-a', h.c.a)); p.appendChild(document.createTextNode(h.c.p)); a.appendChild(p); li.appendChild(a); list.appendChild(li); items.push(li);
      });
      st.textContent = Math.min(hits.length, 12) + (hits.length > 12 ? '/' + hits.length : '') + T.n; setAct(0, true); inside();
    }
    inp.addEventListener('input', render);
    inp.addEventListener('keydown', function (e) {
      if (e.isComposing || e.keyCode === 229) return;     // bộ gõ đang ghép chữ thì chưa nhận phím
      if (row && d.hidden && inp.value.trim() && (e.key === 'ArrowDown' || e.key === 'Enter')) { e.preventDefault(); render(); return; }   // khung đã đóng bằng Esc: mở lại
      if (e.key === 'ArrowDown') { e.preventDefault(); if (items.length) setAct((act + 1) % items.length); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (items.length) setAct((act - 1 + items.length) % items.length); }
      else if (e.key === 'Enter') { e.preventDefault(); var a = items[act] && items[act].querySelector('a'); if (a) location.href = a.href; }
    });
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
      d._home = function (sec, s) {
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
      document.addEventListener('pointerup', function (e) { if (!d.hidden && !inside && !e.target.closest('.hm-row,.info-tip')) d.close(); }, true);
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
