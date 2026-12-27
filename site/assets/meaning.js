// Tìm theo ý nghĩa (làm thử, Kinh Pháp Cú): chỉ gửi câu hỏi khi người đọc bấm nút; máy chủ trả số kệ, trang tự lấy nguyên văn.
(function () {
  var vi = document.documentElement.lang !== 'en';
  var T = vi ? { wait: 'Đang tìm…', slow: 'Vẫn đang tìm. Lần đầu có thể lâu hơn, xin đợi thêm chút.', preparing: 'Đang chuẩn bị chỉ mục lần đầu, trang sẽ tự tìm lại sau ít giây.', later: 'Chỉ mục chưa sẵn. Xin đợi khoảng một phút rồi bấm lại.', limit: 'Vừa tìm hơi nhiều lượt. Xin đợi một phút rồi bấm lại, hoặc dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang).', length: 'Xin viết câu hỏi từ 3 đến 200 ký tự.', fail: 'Phần tìm theo ý nghĩa đang tạm nghỉ. Mời dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang), hoặc trở lại sau.', none: 'Chưa thấy kệ nào gần nghĩa.', head: 'Những kệ gần nghĩa nhất', verse: 'Kệ ' }
    : { wait: 'Searching…', slow: 'Still searching. The first time can take longer; please wait a little.', preparing: 'The index is being prepared for the first time; the page will search again in a few seconds.', later: 'The index is not ready yet. Please wait about a minute and press again.', limit: 'That was quite a few searches. Please wait a minute, or use the keyword search (the magnifier at the top of the page).', length: 'Please write a question of 3 to 200 characters.', fail: 'Search by meaning is resting just now. Please use the keyword search (the magnifier at the top of the page), or come back later.', none: 'No verse close in meaning was found.', head: 'Verses closest in meaning', verse: 'Verse ' };
  var form = document.getElementById('mean-form'), box = document.getElementById('mean-q'), status = document.getElementById('mean-status'), list = document.getElementById('mean-list'), corpus = null;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  // Không chờ mãi: quá hạn thì bỏ lượt và mời người đọc thử lại
  var SLOW_AFTER = 8000, GIVE_UP = 45000;
  function get(url, opts) { var c = new AbortController(); setTimeout(function () { c.abort(); }, GIVE_UP); opts.signal = c.signal; return fetch(url, opts); }
  function loadCorpus() {
    return corpus || (corpus = get('../assets/dhp-meaning.json', { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      var by = {}; d.verses.forEach(function (v) { by[v.n] = v; }); return by;
    }).catch(function (e) { corpus = null; throw e; }));
  }
  function show(by, numbers) {
    status.textContent = numbers.length ? T.head : T.none;
    numbers.forEach(function (n) {
      var v = by[n]; if (!v) return;
      var li = el('li'); li.appendChild(el('h2', null, T.verse + n + ' · ' + v.title));
      [['vi', 'vi', '../vi/sutta/kn-dhp-'], ['pi', 'pi', '../pali/bjt/sutta/kn-dhp-']].forEach(function (x) {
        var part = v[x[0]]; if (!part) return;
        var a = el('a', null, part.t); a.lang = x[1]; a.href = x[2] + v.c + '.html' + (!vi && x[0] === 'pi' ? '?lang=en' : '') + '#k' + part.k;
        var p = el('p'); p.appendChild(a); li.appendChild(p);
      });
      list.appendChild(li);
    });
  }
  // Lần tìm đầu tiên máy chủ còn nạp chỉ mục (503): trang tự hỏi lại vài lần, người đọc không phải bấm
  var RETRIES = 3, RETRY_WAIT = 15000;
  function ask(q, left) {
    var slow = setTimeout(function () { status.textContent = T.slow; }, SLOW_AFTER);
    return get('../api/meaning', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ q: q }) }).then(function (r) {
      clearTimeout(slow);
      if (r.status === 503) {
        if (!left) { status.textContent = T.later; return; }
        status.textContent = T.preparing;
        return new Promise(function (ok) { setTimeout(ok, RETRY_WAIT); }).then(function () { return ask(q, left - 1); });
      }
      if (r.status === 429) { status.textContent = T.limit; return; }
      if (!r.ok) throw 0;
      return Promise.all([loadCorpus(), r.json()]).then(function (a) { show(a[0], a[1].verses); });
    }, function (e) { clearTimeout(slow); throw e; });
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var q = box.value.trim(), button = form.querySelector('[type=submit]');
    list.textContent = '';
    if (q.length < 3 || q.length > 200) { status.textContent = T.length; return; }
    status.textContent = T.wait; button.disabled = true;
    ask(q, RETRIES).catch(function () { status.textContent = T.fail; }).then(function () { button.disabled = false; });
  });
})();
