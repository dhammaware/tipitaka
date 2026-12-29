// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú và Trung Bộ): chỉ gửi câu hỏi khi người đọc bấm nút hoặc Enter; máy chủ trả số kệ và số bài, trang tự lấy nguyên văn hoặc đặt liên kết.
// Dùng ở trang meaning và ở ô tìm Trang chủ (reader.js gọi window.tkMeaning.ask).
(function () {
  var vi = document.documentElement.lang !== 'en';
  var T = vi ? { wait: 'Đang tìm…', limit: 'Vừa tìm hơi nhiều lượt. Xin đợi một phút rồi bấm lại, hoặc dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang).', length: 'Xin viết câu hỏi từ 3 đến 200 ký tự.', fail: 'Phần tìm theo ý nghĩa đang tạm nghỉ. Mời dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang), hoặc trở lại sau.', none: 'Chưa thấy đoạn nào gần nghĩa.', found: 'Những đoạn gần nghĩa nhất', verse: 'Kệ ', dhp: 'Kinh Pháp Cú', mn: 'Trung Bộ', more: 'Xem thêm kệ', bjt: 'Nguyên văn Pāli (BJT)', dpt: 'Bản Việt của Hòa thượng Thích Minh Châu (dhammaware.org)' }
    : { wait: 'Searching…', limit: 'That was quite a few searches. Please wait a minute, or use the keyword search (the magnifier at the top of the page).', length: 'Please write a question of 3 to 200 characters.', fail: 'Search by meaning is resting just now. Please use the keyword search (the magnifier at the top of the page), or come back later.', none: 'No passage close in meaning was found.', found: 'Passages closest in meaning', verse: 'Verse ', dhp: 'Dhammapada', mn: 'Majjhima Nikāya', more: 'More verses', bjt: 'Pāli text (BJT)', dpt: 'Vietnamese translation by Ven. Thích Minh Châu (dhammaware.org)' };
  var corpus = null;
  // Trang Việt không thêm ?lang; trang khác mở trang Pāli đúng ngôn ngữ giao diện
  var code = (window.tk && window.tk.code) || document.documentElement.lang;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  // Không chờ mãi: quá hạn thì bỏ lượt và mời người đọc thử lại
  var GIVE_UP = 45000;
  function get(url, opts) { var c = new AbortController(); setTimeout(function () { c.abort(); }, GIVE_UP); opts.signal = c.signal; return fetch(url, opts); }
  function loadCorpus() {
    return corpus || (corpus = get('../assets/dhp-meaning.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      var by = {}; d.verses.forEach(function (v) { by[v.n] = v; }); return by;
    }).catch(function (e) { corpus = null; throw e; }));
  }
  var suttaList = null;
  function loadSuttas() {
    return suttaList || (suttaList = get('../assets/mn-meaning.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) { return d.suttas; })
      .catch(function (e) { suttaList = null; throw e; }));
  }
  function link(text, href, lang) { var a = el('a', null, text); a.href = href; if (lang) a.lang = lang; var p = el('p'); p.appendChild(a); return p; }
  function verseItem(by, n, M) {
    var v = by[n]; if (!v) return null;
    var li = el('li'); li.appendChild(el('h2', null, M.verse + n + ' · ' + v.title));
    [['vi', 'vi', '../vi/sutta/kn-dhp-'], ['pi', 'pi', '../pali/bjt/sutta/kn-dhp-']].forEach(function (x) {
      var part = v[x[0]]; if (!part) return;
      li.appendChild(link(part.t, x[2] + v.c + '.html' + (code !== 'vi' && x[0] === 'pi' ? '?lang=' + code : '') + '#k' + part.k, x[1]));
    });
    return li;
  }
  // Trung Bộ chỉ dẫn đường: Pāli ở đây, bản Việt liên kết sang dhammaware.org (không chép chữ)
  function suttaItem(all, n, M) {
    var s = all[n - 1]; if (!s) return null;
    var li = el('li'), path = s[1].split('#');
    li.appendChild(el('h2', null, 'MN ' + n + ' · ' + s[0]));
    li.appendChild(link(M.bjt, '../pali/bjt/sutta/' + path[0] + (code !== 'vi' ? '?lang=' + code : '') + (path[1] ? '#' + path[1] : '')));
    li.appendChild(link(M.dpt, 'https://dhammaware.org/dpt/mn' + n + '/'));
    return li;
  }
  // Kết quả gom theo bộ; khi có cả hai bộ thì Pháp Cú hiện trước 3 kệ, còn lại nằm sau nút Xem thêm
  function show(status, list, verses, numbers, all, suttas, M) {
    var grouped = suttas.length > 0;
    status.textContent = numbers.length || grouped ? M.found : M.none;
    function add(li) { if (li) list.appendChild(li); return li; }
    if (grouped && numbers.length) add(el('li', 'mean-group', M.dhp));
    var rest = [];
    numbers.forEach(function (n, i) {
      var li = add(verseItem(verses, n, M));
      if (li && grouped && i >= 3) { li.hidden = true; rest.push(li); }
    });
    if (rest.length) {
      var li = el('li', 'mean-group'), more = el('button', 'mean-go', M.more); more.type = 'button';
      more.addEventListener('click', function () { rest.forEach(function (x) { x.hidden = false; }); li.remove(); });
      li.appendChild(more); list.appendChild(li);
    }
    if (grouped) { add(el('li', 'mean-group', M.mn)); suttas.forEach(function (n) { add(suttaItem(all, n, M)); }); }
  }
  // status, list: chỗ hiện lời báo và danh sách kệ; own: chữ riêng của nơi gọi (i18n của ô tìm), thiếu thì dùng chữ ở đây
  function ask(q, status, list, own) {
    var M = Object.assign({}, T, own);
    list.textContent = '';
    if (q.length < 3 || q.length > 200) { status.textContent = M.length; return Promise.resolve(); }
    status.textContent = M.wait;
    return get('../api/meaning', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ q: q }) }).then(function (r) {
      if (r.status === 429) { status.textContent = M.limit; return; }
      if (!r.ok) throw 0;
      return r.json().then(function (d) {
        var suttas = d.suttas || [];
        return Promise.all([d.verses.length ? loadCorpus() : {}, suttas.length ? loadSuttas() : []]).then(function (a) { show(status, list, a[0], d.verses, a[1], suttas, M); });
      });
    }).catch(function () { status.textContent = M.fail; });
  }
  window.tkMeaning = { ask: ask };
  var form = document.getElementById('mean-form');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var button = form.querySelector('[type=submit]');
    button.disabled = true;
    ask(document.getElementById('mean-q').value.trim(), document.getElementById('mean-status'), document.getElementById('mean-list')).then(function () { button.disabled = false; });
  });
})();
