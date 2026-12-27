/* Tìm trong nội dung bài: tệp này và chỉ mục (vi/<tạng>/search.json, pali/<ấn bản>/search/<bộ>.json) chỉ tải khi người đọc bấm nút của phần ấy. Chữ gõ không rời trình duyệt. */
(function () {
  var vi = document.documentElement.lang !== 'en', base = document.currentScript.src.replace(/assets\/[^/]*$/, '');
  var T = vi ? { head: 'Trong nội dung bài', langs: ['Tất cả', 'Việt', 'Pāli'], filter: 'Chọn lớp chữ', layer: { vi: 'Việt', bjt: 'Pāli · BJT', ms: 'Pāli · Mahāsaṅgīti' }, none: function (q, many, p) { return 'Không thấy đúng ' + (many ? 'cụm' : 'chữ') + ' “' + q + '” trong các sách ' + p + ' đang có.'; }, count: function (p, t) { return p + ' đoạn trong ' + t + ' bài'; }, tier: ['', 'Chỉ khớp khi bỏ dấu', 'Có đủ các từ, không liền nhau', 'Khớp một phần của từ'], again: 'Câu này lặp lại trong bài: ', place: function (n) { return 'chỗ ' + n; }, more: function (n) { return 'Thêm ' + n + ' đoạn trong bài này'; }, texts: function (n) { return 'Hiện thêm bài (còn ' + n + ')'; } }
    : { head: 'Inside the texts', langs: ['All', 'Vietnamese', 'Pāli'], filter: 'Choose the text layer', layer: { vi: 'Vietnamese', bjt: 'Pāli · BJT', ms: 'Pāli · Mahāsaṅgīti' }, none: function (q, many, p) { return 'The exact ' + (many ? 'phrase' : 'word') + ' “' + q + '” was not found in the books available here: ' + p + '.'; }, count: function (p, t) { return p + (p === 1 ? ' passage in ' : ' passages in ') + t + (t === 1 ? ' text' : ' texts'); }, tier: ['', 'Matches only without diacritics', 'All the words, not side by side', 'Matches part of a word'], again: 'Repeated in this text: ', place: function (n) { return 'place ' + n; }, more: function (n) { return n + ' more in this text'; }, texts: function (n) { return n === 1 ? 'Show 1 more text' : 'Show more texts (' + n + ' left)'; } };
  var loaded = {}, loading = {}, PER_TEXT = 2, PER_TIER = 10;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  // Bỏ dấu từng ký tự để vị trí chữ khớp trùng với nguyên văn
  function fold(s) { return s.toLowerCase().replace(/[^\x00-\x7f]/g, function (c) { return c === 'đ' ? 'd' : c.normalize('NFD').charAt(0); }); }
  // Mỗi Tạng (vinaya) hay mỗi bộ của một ấn bản Pāli (bjt/dn) một chỉ mục; chỉ tải phần người đọc đã chọn
  function load(pitaka) {
    var url = base + (/\//.test(pitaka) ? 'pali/' + pitaka.replace('/', '/search/') + '.json' : 'vi/' + pitaka + '/search.json');
    function get(u) { return fetch(u, { cache: 'no-cache' }).then(function (r) { if (!r.ok) throw 0; return r.json(); }); }
    // Chỉ mục lớn chia nhiều tệp: tệp chính chỉ liệt kê tên các tệp con nằm cạnh nó, gộp lại theo đúng thứ tự
    return loading[pitaka] || (loading[pitaka] = get(url).then(function (d) {
      if (!d.parts) return d;
      return Promise.all(d.parts.map(function (n) { return get(url.replace(/[^/]*$/, '') + n); })).then(function (all) { var texts = {}; all.forEach(function (x) { Object.keys(x.texts).forEach(function (id) { texts[id] = x.texts[id]; }); }); return { texts: texts }; });
    }).then(function (d) {
      var rows = []; Object.keys(d.texts).forEach(function (id) { d.texts[id].forEach(function (r) { rows.push({ id: id, pk: pitaka, k: r[0], layer: r[1], text: r[2], low: r[2].toLowerCase(), flat: fold(r[2]) }); }); }); loaded[pitaka] = rows;
    }).catch(function (e) { delete loading[pitaka]; throw e; }));
  }
  function esc(s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }
  // Ranh giới từ theo Unicode: \b của JavaScript chỉ hiểu chữ ASCII nên cắt ngang chữ có dấu
  var START = '(^|[^\\p{L}\\p{N}\\p{M}])', GAP = '[^\\p{L}\\p{N}\\p{M}]+', END = '(?![\\p{L}\\p{N}\\p{M}])';
  // Tiếng Việt khớp trọn từng tiếng. Chữ Pāli đổi đuôi theo biến cách, nên từ 4 chữ cái trở lên thì khớp phần đầu là đủ.
  function phrase(ws, pali) { return new RegExp(START + ws.map(function (w) { return esc(w) + (pali && w.length > 3 ? '[\\p{L}\\p{N}\\p{M}]*' : END); }).join(GAP), 'gu'); }
  // last: từ cuối đã gõ; phần đuôi biến cách khớp thêm sau nó thì không tô
  function spans(re, s, last) { var out = [], m; re.lastIndex = 0; while ((m = re.exec(s))) { var a = m.index + (m[1] || '').length, b = m.index + m[0].length; if (last) { var w = m[0].match(/[\p{L}\p{N}\p{M}]+$/u); b = b - w[0].length + last.length; } out.push([a, b]); if (re.lastIndex === m.index) re.lastIndex++; } return out; }
  function typed(q) { return q.replace(/\u00ad/g, '').normalize('NFC').toLowerCase().replace(/ṁ/g, 'ṃ').match(/[\p{L}\p{N}\p{M}]+/gu) || []; }
  // Bậc: 0 đúng chữ đã gõ, liền nhau; 1 chỉ khớp khi bỏ dấu; 2 đủ các từ nhưng không liền nhau; 3 khớp một phần của từ.
  // Gõ có dấu thì bậc 0 và 2 phải đúng dấu; gõ không dấu thì mọi bậc đều so chữ bỏ dấu.
  function search(q, lang, pitaka) {
    var raw = typed(q), flat = raw.map(fold), marked = raw.join() !== flat.join(), tiers = [[], [], [], []], end = flat[flat.length - 1];
    if (flat.join('').length < 2) return tiers;
    var want = marked ? raw : flat, set = [false, true].map(function (pali) { return { main: phrase(want, pali), loose: marked ? phrase(flat, pali) : null, each: want.map(function (w) { return phrase([w], pali); }) }; });
    // Tiếng Việt dài nhất 7 chữ cái (nghiêng); dài hơn là chữ Pāli nằm trong lời Việt
    var inside = flat.length === 1 && end.length > 3 ? new RegExp(esc(end), 'g') : null, long = end.length > 7;
    (loaded[pitaka] || []).forEach(function (r) {
      var pali = r.layer !== 'vi', x = set[pali ? 1 : 0], own = marked ? r.low : r.flat;
      if (lang && (lang === 'vi') === pali) return;
      if (flat.some(function (w) { return r.flat.indexOf(w) < 0; })) return;
      var hit = spans(x.main, own, end), tier = 0;
      if (!hit.length && marked) { hit = spans(x.loose, r.flat, end); tier = 1; }
      if (!hit.length && flat.length > 1) { var a = x.each.map(function (re, i) { return spans(re, own, want[i]); }); if (a.every(function (y) { return y.length; })) { hit = [].concat.apply([], a).sort(function (y, z) { return y[0] - z[0]; }); tier = 2; } }
      if (!hit.length && inside && (pali || long)) { hit = spans(inside, r.flat); tier = 3; }
      if (hit.length) tiers[tier].push({ r: r, hit: hit });
    });
    // Pāli viết liền mà người tìm (hay máy nghe giọng) tách rời: không có cụm nào khớp thì coi khoảng trắng là thừa
    if (!tiers[0].length && !tiers[1].length && lang !== 'vi' && flat.length > 1 && flat.join('').length > 5 && !/\d/.test(flat.join(''))) {
      var joined = new RegExp(START + flat.map(esc).join('[^\\p{L}\\p{N}\\p{M}]*') + '[\\p{L}\\p{M}]*', 'gu');
      (loaded[pitaka] || []).forEach(function (r) {
        if (r.layer === 'vi' || flat.some(function (w) { return r.flat.indexOf(w) < 0; })) return;
        var hit = spans(joined, r.flat); if (hit.length) tiers[0].push({ r: r, hit: hit });
      });
    }
    if (tiers[0].length) tiers[2] = [];     // đã có cụm liền nhau thì không kéo thêm đoạn rời rạc
    return tiers;
  }
  function snippet(h) {
    var t = h.r.text, a = Math.max(0, h.hit[0][0] - 50), b = Math.min(t.length, h.hit[0][1] + 100), p = el('span', 'ft-s'); p.lang = h.r.layer === 'vi' ? 'vi' : 'pi';
    if (a) a = Math.min(t.indexOf(' ', a) + 1 || a, h.hit[0][0]); if (b < t.length) b = Math.max(t.lastIndexOf(' ', b), h.hit[0][1]);
    var at = a; p.appendChild(document.createTextNode(a ? '… ' : ''));
    h.hit.forEach(function (s) { if (s[0] < at || s[1] > b) return; p.appendChild(document.createTextNode(t.slice(at, s[0]))); p.appendChild(el('mark', null, t.slice(s[0], s[1]))); at = s[1]; });
    p.appendChild(document.createTextNode(t.slice(at, b) + (b < t.length ? ' …' : ''))); return p;
  }
  function group(hits) { var by = {}, out = []; hits.forEach(function (h) { if (!by[h.r.id]) out.push(by[h.r.id] = { id: h.r.id, hits: [] }); by[h.r.id].hits.push(h); }); return out; }
  function textBox(g, c, tag) {
    var s = el('section', 'ft-g'), list = el('div'); s.appendChild(el(tag, 'sd-t', c ? c.t : g.id)); if (c) { var p = el('p', 'sd-p'); if (c.a) p.appendChild(el('code', 'sd-a', c.a)); p.appendChild(document.createTextNode(c.p.split(' › ').slice(1).join(' › '))); s.appendChild(p); }
    s.appendChild(list);
    function link(h, cls) { var a = el('a', cls); var page = g.id.split('#')[0]; a.href = (c ? c.h.split('#')[0] : base + 'vi/' + h.r.pk + '/' + page + '.html') + '#k' + h.r.k; a.hit = { id: page, k: h.r.k, layer: h.r.layer, words: h.hit.map(function (s) { return h.r.text.slice(s[0], s[1]); }) }; return a; }
    // Kinh hay lặp nguyên câu ở nhiều đoạn: câu trích giống hệt nhau thì hiện một lần, kèm lối tới từng chỗ lặp
    var once = [], seen = {}; g.hits.forEach(function (h) { h.cut = snippet(h); var key = h.r.layer + h.cut.textContent; if (seen[key]) seen[key].push(h); else once.push(seen[key] = [h]); });
    function add(sets) {
      sets.forEach(function (same) {
        var box = el('div'), a = link(same[0], 'ft-a'); a.appendChild(el('span', 'ft-l', T.layer[same[0].r.layer])); a.appendChild(same[0].cut); box.appendChild(a);
        if (same.length > 1) { var p = el('p', 'ft-d', T.again); same.slice(1).forEach(function (h, i) { if (i) p.appendChild(document.createTextNode(', ')); var b = link(h, 'ft-e'); b.textContent = T.place(i + 2); p.appendChild(b); }); box.appendChild(p); }
        list.appendChild(box);
      });
    }
    add(once.slice(0, PER_TEXT));
    if (once.length > PER_TEXT) { var m = el('button', 'sv-l', T.more(once.slice(PER_TEXT).reduce(function (n, x) { return n + x.length; }, 0))); m.type = 'button'; m.addEventListener('click', function () { m.remove(); add(once.slice(PER_TEXT)); list.children[PER_TEXT].querySelector('a').focus(); }); s.appendChild(m); }
    return s;
  }
  // Vẽ kết quả vào box. pitakas: [{ k: khoá, t: tên }] đã tải; có từ hai phần thì chia theo phần, mỗi phần xếp bậc riêng
  function draw(box, q, lang, byId, pitakas) {
    box.textContent = '';
    pitakas.forEach(function (p) { if (pitakas.length > 1) box.appendChild(el('h4', 'ft-pk', p.t)); tiersOf(box, search(q, lang, p.k), byId, pitakas.length > 1 ? 'h5' : 'h4', q.trim(), p.t); });
  }
  // Bậc 0 hiện thẳng; các bậc sau chỉ hiện số lượng trên một nút, bấm mới mở
  function tiersOf(box, tiers, byId, tag, q, name) {
    if (typed(q).join('').length < 2) return;
    if (!tiers[0].length) box.appendChild(el('p', 'rd-note', T.none(q, typed(q).length > 1, name)));
    tiers.forEach(function (hits, i) {
      if (!hits.length) return;
      var gs = group(hits), sec = el('div', 'ft-t'), cnt = T.count(hits.length, gs.length), shown = 0, body = el('div');
      function more() { gs.slice(shown, shown += PER_TIER).forEach(function (g) { body.appendChild(textBox(g, byId[g.id], tag)); }); if (gs.length > shown) { var m = el('button', 'sv-l', T.texts(gs.length - shown)); m.type = 'button'; m.addEventListener('click', function () { m.remove(); var at = body.children.length; more(); var a = body.children[at].querySelector('a'); if (a) a.focus(); }); body.appendChild(m); } }
      if (i) {
        var b = el('button', 'ft-n', T.tier[i] + ' · ' + cnt); b.type = 'button'; b.setAttribute('aria-expanded', 'false'); body.hidden = true;
        b.addEventListener('click', function () { body.hidden = !body.hidden; b.setAttribute('aria-expanded', String(!body.hidden)); if (!shown) more(); });
        sec.appendChild(b);
      } else { sec.appendChild(el('p', 'rd-note', cnt)); more(); }
      sec.appendChild(body); box.appendChild(sec);
    });
  }
  window.tkSearch = { T: T, load: load, draw: draw, search: search };
})();
