// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú): chỉ gửi câu hỏi khi người đọc bấm nút hoặc Enter; máy chủ trả số kệ, trang tự lấy nguyên văn.
// Dùng ở trang meaning và ở ô tìm Trang chủ (reader.js gọi window.tkMeaning.ask).
(function () {
  var vi = document.documentElement.lang !== 'en';
  var T = vi ? { wait: 'Đang tìm…', limit: 'Vừa tìm hơi nhiều lượt. Xin đợi một phút rồi bấm lại, hoặc dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang).', length: 'Xin viết câu hỏi từ 3 đến 200 ký tự.', fail: 'Phần tìm theo ý nghĩa đang tạm nghỉ. Mời dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang), hoặc trở lại sau.', none: 'Chưa thấy kệ nào gần nghĩa.', found: 'Những kệ gần nghĩa nhất', verse: 'Kệ ' }
    : { wait: 'Searching…', limit: 'That was quite a few searches. Please wait a minute, or use the keyword search (the magnifier at the top of the page).', length: 'Please write a question of 3 to 200 characters.', fail: 'Search by meaning is resting just now. Please use the keyword search (the magnifier at the top of the page), or come back later.', none: 'No verse close in meaning was found.', found: 'Verses closest in meaning', verse: 'Verse ' };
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
  function show(status, list, by, numbers, M) {
    status.textContent = numbers.length ? M.found : M.none;
    numbers.forEach(function (n) {
      var v = by[n]; if (!v) return;
      var li = el('li'); li.appendChild(el('h2', null, M.verse + n + ' · ' + v.title));
      [['vi', 'vi', '../vi/sutta/kn-dhp-'], ['pi', 'pi', '../pali/bjt/sutta/kn-dhp-']].forEach(function (x) {
        var part = v[x[0]]; if (!part) return;
        var a = el('a', null, part.t); a.lang = x[1]; a.href = x[2] + v.c + '.html' + (code !== 'vi' && x[0] === 'pi' ? '?lang=' + code : '') + '#k' + part.k;
        var p = el('p'); p.appendChild(a); li.appendChild(p);
      });
      list.appendChild(li);
    });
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
      return Promise.all([loadCorpus(), r.json()]).then(function (a) { show(status, list, a[0], a[1].verses, M); });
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
