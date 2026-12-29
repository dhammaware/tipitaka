// Tìm theo ý nghĩa (làm thử: Kinh Pháp Cú, Trung Bộ, điều học Tạng Luật): câu hỏi quen về giới luật được dò ngay trên thiết bị;
// còn lại chỉ gửi khi người đọc bấm nút hoặc Enter; máy chủ trả số kệ, số bài và mã điều học, trang tự lấy nguyên văn hoặc đặt liên kết.
// Dùng ở trang meaning và ở ô tìm Trang chủ (reader.js gọi window.tkMeaning.ask).
(function () {
  var vi = document.documentElement.lang !== 'en';
  var T = vi ? { wait: 'Đang tìm…', limit: 'Vừa tìm hơi nhiều lượt. Xin đợi một phút rồi bấm lại, hoặc dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang).', length: 'Xin viết câu hỏi từ 3 đến 200 ký tự.', fail: 'Phần tìm theo ý nghĩa đang tạm nghỉ. Mời dùng ô tìm bằng từ khóa (nút kính lúp ở đầu trang), hoặc trở lại sau.', none: 'Chưa thấy đoạn nào gần nghĩa.', found: 'Những đoạn gần nghĩa nhất', verse: 'Kệ ', dhp: 'Kinh Pháp Cú', mn: 'Trung Bộ', more: 'Xem thêm kệ', bjt: 'Nguyên văn Pāli (BJT)', dpt: 'Bản Việt của Hòa thượng Thích Minh Châu (dhammaware.org)',
      vinaya: 'Tạng Luật · điều học', bhikkhu: 'Tỳ khưu', bhikkhuni: 'Tỳ khưu ni', read: 'Đọc đoạn này trong Phân Tích Giới', asked: 'Câu hỏi đã soạn gần với câu đang hỏi: ', wider: 'Tìm rộng hơn theo ý nghĩa', near: 'Phần tìm theo ý nghĩa đang tạm nghỉ. Mấy câu hỏi đã soạn dưới đây gần với câu đang hỏi:',
      caution: 'Đây là các điều học gần với câu hỏi. Không thấy điều phù hợp không có nghĩa là được phép; xin xem phần giải thích, các trường hợp không phạm và hỏi vị thầy.' }
    : { wait: 'Searching…', limit: 'That was quite a few searches. Please wait a minute, or use the keyword search (the magnifier at the top of the page).', length: 'Please write a question of 3 to 200 characters.', fail: 'Search by meaning is resting just now. Please use the keyword search (the magnifier at the top of the page), or come back later.', none: 'No passage close in meaning was found.', found: 'Passages closest in meaning', verse: 'Verse ', dhp: 'Dhammapada', mn: 'Majjhima Nikāya', more: 'More verses', bjt: 'Pāli text (BJT)', dpt: 'Vietnamese translation by Ven. Thích Minh Châu (dhammaware.org)',
      vinaya: 'Vinaya · training rules', bhikkhu: 'Bhikkhu', bhikkhuni: 'Bhikkhunī', read: 'Read this passage in the Vibhaṅga (Vietnamese)', asked: 'A prepared question close to yours: ', wider: 'Search more widely by meaning', near: 'Search by meaning is resting just now. These prepared questions are close to yours:',
      caution: 'These are training rules close to your question. Finding no suitable rule does not mean something is allowed; please read the explanation and the non-offence cases, and ask a teacher.' };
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
  // Kho câu hỏi và câu điều học: chỉ tải khi có người hỏi; tải không được thì bỏ qua phần dò trên thiết bị
  var vinaya = null;
  function json(url) { return get(url, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
  function loadVinaya() {
    if (vinaya) return vinaya;
    var script = window.tkVinayaBank ? Promise.resolve() : new Promise(function (ok, no) { var s = el('script'); s.src = '../assets/vinaya-bank.js'; s.onload = ok; s.onerror = function () { s.remove(); no(); }; document.head.appendChild(s); });
    return (vinaya = Promise.all([json('../assets/vinaya-meaning.json'), json('../assets/vinaya-questions.json'), script]).then(function (a) {
      var rules = {}; a[0].rules.forEach(function (r) { rules[r.code] = r; });
      return { rules: rules, note: a[1].noRuleNote, bank: window.tkVinayaBank.make(a[1].questions) };
    }).catch(function (e) { vinaya = null; throw e; }));
  }
  var CLASSES = { pj: 'Pārājika', ss: 'Saṅghādisesa', ay: 'Aniyata', np: 'Nissaggiya Pācittiya', pc: 'Pācittiya', pd: 'Pāṭidesanīya', sk: 'Sekhiya' };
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
  // Điều học: tên, nguyên văn và liên kết tới đúng đoạn; máy không kết luận có phạm hay không
  function ruleItem(r, M) {
    var li = el('li'), part = r.code.split('-'), group = part[1].slice(0, 2);
    li.appendChild(el('h2', null, (part[0] === 'bi' ? M.bhikkhuni : M.bhikkhu) + ' · ' + CLASSES[group] + ' ' + part.slice(1).join('-').slice(2)));
    var text = el('p', null, r.t); text.lang = 'vi'; li.appendChild(text);
    li.appendChild(link(M.read, '../vi/vinaya/' + r.file + '.html' + '#' + r.row));
    return li;
  }
  function showRules(list, data, codes, M) {
    var found = codes.map(function (c) { return data.rules[c]; }).filter(Boolean);
    if (!found.length) return 0;
    list.appendChild(el('li', 'mean-group', M.vinaya));
    found.forEach(function (r) { list.appendChild(ruleItem(r, M)); });
    list.appendChild(el('li', 'mean-caution', M.caution));
    return found.length;
  }
  function button(text, run) { var b = el('button', 'mean-go', text); b.type = 'button'; b.addEventListener('click', run); var li = el('li', 'mean-group'); li.appendChild(b); return li; }
  // Câu đã soạn: cho người đọc thấy máy hiểu câu hỏi ra sao
  function showQuestion(status, list, data, q, M) {
    status.textContent = M.asked + '“' + q.q + '”';
    list.textContent = '';
    if (!showRules(list, data, q.rules, M)) list.appendChild(el('li', 'mean-caution', data.note));
  }

  // Kết quả gom theo bộ; khi có cả hai bộ thì Pháp Cú hiện trước 3 kệ, còn lại nằm sau nút Xem thêm
  function show(status, list, verses, numbers, all, suttas, rules, data, M) {
    var grouped = suttas.length > 0;
    var hasRules = !!(data && rules.length);
    status.textContent = numbers.length || grouped || hasRules ? M.found : M.none;
    function add(li) { if (li) list.appendChild(li); return li; }
    if (hasRules) showRules(list, data, rules, M);
    grouped = grouped || (hasRules && numbers.length > 0);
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
    if (suttas.length) { add(el('li', 'mean-group', M.mn)); suttas.forEach(function (n) { add(suttaItem(all, n, M)); }); }
  }
  // status, list: chỗ hiện lời báo và danh sách kệ; own: chữ riêng của nơi gọi (i18n của ô tìm), thiếu thì dùng chữ ở đây
  function ask(q, status, list, own) {
    var M = Object.assign({}, T, own);
    list.textContent = '';
    if (q.length < 3 || q.length > 200) { status.textContent = M.length; return Promise.resolve(); }
    status.textContent = M.wait;
    return loadVinaya().catch(function () { return null; }).then(function (data) {
      var known = data && data.bank.find(q);
      if (!known) return remote(q, status, list, data, M);
      // trúng câu đã soạn: không gửi gì đi, trừ khi người đọc bấm tìm rộng hơn
      showQuestion(status, list, data, known, M);
      list.appendChild(button(M.wider, function () { list.textContent = ''; status.textContent = M.wait; remote(q, status, list, data, M); }));
    }).catch(function () { status.textContent = M.fail; });
  }
  function remote(q, status, list, data, M) {
    return get('../api/meaning', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ q: q }) }).then(function (r) {
      if (r.status === 429) { status.textContent = M.limit; return; }
      if (!r.ok) throw 0;
      return r.json().then(function (d) {
        var suttas = d.suttas || [], rules = d.rules || [];
        return Promise.all([d.verses.length ? loadCorpus() : {}, suttas.length ? loadSuttas() : []]).then(function (a) { show(status, list, a[0], d.verses, a[1], suttas, rules, data, M); });
      });
    }).catch(function () {
      // máy chủ không trả lời được (mạng, hạn mức): còn kho câu hỏi trên máy
      var near = data ? data.bank.near(q, 3) : [];
      if (!near.length) { status.textContent = M.fail; return; }
      status.textContent = M.near;
      list.textContent = '';
      near.forEach(function (x) { list.appendChild(button(x.q, function () { showQuestion(status, list, data, x, M); })); });
    });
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
