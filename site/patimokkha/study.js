// Trang học thuộc Bhikkhu Pātimokkha. Lời giới, nghĩa Việt lấy từ rules.json (sinh bởi tools/patimokkha_page.py), không sửa chữ nào ở đây.
(function () {
  'use strict';
  var EN = document.documentElement.lang === 'en';
  // Chữ đổi theo lúc dùng; chữ đứng yên nằm sẵn trong trang
  var T = EN ? {
    count: function (a, b) { return a + ' of ' + b + ' rules memorised'; },
    hints: ['Tap the word you are reading and the highlight follows.', 'Only the start of each word is shown. Tap a word to see it in full.', 'All words are covered. Tap a line to open it.'],
    chainNew: 'New word', chainJoin: 'Join from the line start', chainLines: function (n) { return 'Lines 1 to ' + n + ' together'; },
    chainAt: function (a, b) { return 'step ' + a + '/' + b; }, tap: function (n) { return n + ' to go'; }, chainEnd: 'The whole rule is joined.', again: 'Start again',
    play: 'Follow the rhythm', stop: 'Stop', done: 'Memorised', undone: 'Mark as memorised',
    record: 'Record', recordStop: 'Stop', slip: 'Slipped', recordIdle: 'Press Record and recite. Press Slipped wherever you hesitate, to return to that point later.', recordOn: 'Recording…',
    recordDone: function (n) { return n ? n + ' marked. Press a mark to listen from there.' : 'Your recording is ready to play.'; },
    recordNo: 'The browser could not open the microphone. Everything else here works as usual.',
    exported: 'Progress file exported.', imported: function (n) { return 'Imported. Rules now marked as memorised: ' + n + '.'; }, importNo: 'This is not a progress file. Please choose a file exported from this page.',
    loading: 'Loading the rules…', loadNo: 'The rules could not be loaded. Please check the connection and open this page again.',
    offSaving: function (a, b) { return 'Saved ' + a + '/' + b + ' files…'; }, offReady: 'Everything is saved; you can study without a connection.',
    offPart: 'Not everything is saved yet. Press the button to continue when you have a connection.', offNo: 'This browser cannot keep the page for study without a connection.'
  } : {
    count: function (a, b) { return 'Đã thuộc ' + a + ' trên ' + b + ' giới'; },
    hints: ['Chạm vào chữ đang đọc, vệt sáng sẽ theo tới đó.', 'Mỗi chữ chỉ hiện phần đầu. Chạm vào chữ để xem trọn.', 'Chữ đã che hết. Chạm vào một dòng để mở dòng ấy.'],
    chainNew: 'Chữ mới', chainJoin: 'Nối từ đầu dòng', chainLines: function (n) { return 'Gộp dòng 1 đến ' + n; },
    chainAt: function (a, b) { return 'nấc ' + a + '/' + b; }, tap: function (n) { return 'Còn ' + n + ' lần'; }, chainEnd: 'Đã nối trọn giới này.', again: 'Nối lại từ đầu',
    play: 'Chạy theo nhịp', stop: 'Dừng', done: 'Đã thuộc', undone: 'Đánh dấu đã thuộc',
    record: 'Ghi âm', recordStop: 'Dừng ghi', slip: 'Vấp', recordIdle: 'Bấm Ghi âm rồi tụng. Chỗ nào vấp thì bấm Vấp để nghe lại đúng chỗ ấy.', recordOn: 'Đang ghi…',
    recordDone: function (n) { return n ? 'Có ' + n + ' chỗ vấp. Bấm vào mốc để nghe lại.' : 'Bản thu đã sẵn sàng để nghe lại.'; },
    recordNo: 'Trình duyệt chưa mở được micro. Các phần học khác vẫn dùng như thường.',
    exported: 'Đã xuất tệp tiến độ.', imported: function (n) { return 'Đã nhập, hiện thuộc ' + n + ' giới.'; }, importNo: 'Tệp này không phải tệp tiến độ. Xin chọn lại tệp đã xuất từ trang này.',
    loading: 'Đang mở lời giới…', loadNo: 'Chưa mở được lời giới. Xin xem lại đường mạng rồi mở lại trang này.',
    offSaving: function (a, b) { return 'Đã tải ' + a + '/' + b + ' tệp…'; }, offReady: 'Đã tải đủ, tắt mạng vẫn học được.',
    offPart: 'Chưa tải đủ. Khi có mạng, bấm nút dưới đây để tải tiếp.', offNo: 'Trình duyệt này chưa giữ được trang để học khi tắt mạng.'
  };

  var READ = 0, PROMPT = 1, CHAIN = 3;            // cách học; 2 là Tụng kiểm
  var BEAT_MS = [260, 190, 130];                  // một phách ở mức Chậm, Vừa, Nhanh
  var KEY = 'tk-patimokkha';
  var state = { at: 0, mode: 0, speed: 1, script: 0, size: 1, reps: 0, chain: {}, done: [] };
  var sections = [], rules = [];

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) { /* không cho lưu thì chỉ nhớ trong lần mở này */ } }
  function load() {
    var old = {};
    try { old = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { /* như trên */ }
    var limit = { at: rules.length, mode: 4, speed: 3, script: 2, size: 3, reps: 2 };
    Object.keys(limit).forEach(function (k) { if (Number.isInteger(old[k]) && old[k] >= 0 && old[k] < limit[k]) state[k] = old[k]; });
    if (old.chain && typeof old.chain === 'object') state.chain = old.chain;
    if (Array.isArray(old.done)) state.done = known(old.done);
  }
  function known(ids) { return rules.map(function (r) { return r.id; }).filter(function (id) { return ids.indexOf(id) >= 0; }); }

  /* ---------- Chữ của một giới ---------- */
  // Phần mồi: cụm phụ âm đầu và nguyên âm đầu
  var HEAD = /^([^a-zāīūṅñṭḍṇḷṃ]*(?:[kgcjṭḍtdpb]h|[kgṅcjñṭḍṇtdnpbmyrlvshḷ])*[aāiīuūeo]ṃ?)(.*)$/i;
  // Số phách của một chữ: âm nặng (garu) 2, âm nhẹ (lahu) 1
  function beats(word) {
    var s = word.toLowerCase().replace(/[^a-zāīūṅñṭḍṇḷṃ]/g, ''), total = 0, m;
    var syllable = /([aāiīuūeo])(ṃ?)((?:[kgcjṭḍtdpb]h|[kgṅcjñṭḍṇtdnpbmyrlvshḷ])*)/g;
    while ((m = syllable.exec(s))) {
      var consonants = m[3].match(/[kgcjṭḍtdpb]h|./g) || [];
      total += /[āīūeo]/.test(m[1]) || m[2] || consonants.length > 1 ? 2 : 1;
    }
    return total || 1;
  }
  // Ngắt dòng ở dấu câu cho vừa một hơi; chỉ là cách bày, không đổi chữ. Trả về mảng dòng, mỗi dòng là mảng chữ.
  function splitLines(paragraphs) {
    var all = [];
    paragraphs.forEach(function (text) {
      var out = [], line = [];
      text.split(/\s+/).filter(Boolean).forEach(function (w) { line.push(w); if (/[,;—]$/.test(w) && line.length > 2) { out.push(line); line = []; } });
      if (line.length) { if (line.length < 3 && out.length) out[out.length - 1] = out[out.length - 1].concat(line); else out.push(line); }
      all = all.concat(out);
    });
    return all;
  }
  function shown(s) { return state.script ? window.tkPali.myanmar(s) : s; }

  var words = [], current = -1, timer = 0;        // words: {text, node, line, last, hidden}
  function cover(w, hidden) {
    var full = shown(w.text);
    w.hidden = hidden; w.node.className = 'pm-word' + (hidden ? ' hid' : ''); w.node.textContent = '';
    w.node.removeAttribute('aria-label');
    if (!hidden) { w.node.textContent = full; return; }
    if (state.mode !== PROMPT) { w.node.appendChild(el('span', '', full)); w.node.setAttribute('aria-label', '…'); return; }
    var m = w.text.match(HEAD);
    if (!m || !m[2]) { w.node.textContent = full; return; }
    w.node.append(shown(m[1]), el('span', '', m[2].length > 1 ? m[2] : 'aa'));
    w.node.setAttribute('aria-label', shown(m[1]) + '…');
  }
  function reveal(w) { if (w.hidden) { cover(w, false); w.node.classList.add('peek'); } }
  function lineMarks(test) { document.querySelectorAll('.pm-line').forEach(function (e, i) { e.classList.toggle('on', test(i)); }); }
  function keepInView(w, floor) {
    var r = w.node.getBoundingClientRect();
    if (r.bottom > floor || r.top < 10) w.node.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  }
  function highlight(i, running) {
    words.forEach(function (w, k) {
      if (running && k < i) reveal(w);
      w.node.classList.toggle('now', k === i); w.node.classList.toggle('past', !w.hidden && k < i);
    });
    current = i;
    lineMarks(function (l) { return !!words[i] && words[i].line === l; });
    if (running && words[i]) keepInView(words[i], innerHeight - 90);
  }

  /* ---------- Luyện nối chữ ---------- */
  // Trong mỗi dòng: chữ mới, rồi nối từ đầu dòng tới chữ ấy; xong một dòng thì gộp với các dòng trước.
  var plan = [], step = 0, read = 0, pause = 0;   // plan: {from, to, kind: new | join | lines, lines}
  function makePlan() {
    var start = 0; plan = [];
    words.forEach(function (w, i) {
      plan.push({ from: i, to: i, kind: 'new' });
      if (i > start) plan.push({ from: start, to: i, kind: 'join' });
      if (w.last) { if (w.line) plan.push({ from: 0, to: i, kind: 'lines', lines: w.line + 1 }); start = i + 1; }
    });
  }
  function repeats() { return state.reps ? 10 : 5; }
  function drawChain(scroll) {
    var p = plan[step], end = p ? p.to : words.length - 1;
    words.forEach(function (w, i) {
      if (w.hidden !== i > end) cover(w, i > end);
      w.node.className = 'pm-word' + (i > end ? ' hid' : !p ? '' : i < p.from ? ' past' : ' range' + (p.kind !== 'lines' && i === p.to ? ' fresh' : ''));
    });
    lineMarks(function (l) { return !!p && (p.kind === 'lines' ? l < p.lines : words[p.to].line === l); });
    $('text').classList.toggle('pm-joined', !!p && p.kind === 'lines');
    $('chain-state').textContent = p ? (p.kind === 'new' ? T.chainNew : p.kind === 'join' ? T.chainJoin : T.chainLines(p.lines)) + ', ' + T.chainAt(step + 1, plan.length) : T.chainEnd;
    $('chain-tap').textContent = p ? T.tap(repeats() - read) : T.again;
    $('chain-back').disabled = !step; $('chain-next').disabled = !p;
    if (scroll && p) keepInView(words[p.to], $('chain').getBoundingClientRect().top - 8);
  }
  function toStep(i) {
    clearTimeout(pause); pause = 0;
    step = Math.max(0, Math.min(plan.length, i)); read = 0;
    state.chain[rules[state.at].id] = step; save(); drawChain(true);
  }
  function readOnce() {
    if (step >= plan.length) { toStep(0); return; }
    if (pause) return;
    read++; drawChain();
    if (read >= repeats()) pause = setTimeout(function () { toStep(step + 1); }, 350);   // cho thấy số 0 rồi mới sang nấc
  }

  /* ---------- Chạy theo nhịp ---------- */
  function stop() {
    clearTimeout(timer); timer = 0;
    words.forEach(function (w) { w.node.classList.remove('now'); });
    $('play').textContent = T.play; $('play').setAttribute('aria-pressed', 'false');
  }
  function run(i) {
    if (i >= words.length) { highlight(words.length, true); highlight(-1); stop(); return; }
    highlight(i, true);
    var ms = BEAT_MS[state.speed];
    timer = setTimeout(function () { run(i + 1); }, beats(words[i].text) * ms + (words[i].last ? ms * 3 : 0));
  }
  function runChain(i) {
    var p = plan[step];
    if (!p) { stop(); return; }
    words.forEach(function (w, k) { w.node.classList.toggle('now', k === i); });
    if (i > p.to) {
      readOnce();
      timer = setTimeout(function () { if (plan[step]) runChain(plan[step].from); else stop(); }, 500);
    } else timer = setTimeout(function () { runChain(i + 1); }, beats(words[i].text) * BEAT_MS[state.speed]);
  }

  /* ---------- Vẽ trang ---------- */
  function pressWord(i) {
    var w = words[i];
    if (state.mode === CHAIN) { stop(); toStep(plan.findIndex(function (p) { return p.kind === 'new' && p.from === i; })); }
    else if (state.mode === READ) { stop(); highlight(i); }
    else if (state.mode === PROMPT) reveal(w);
    else words.forEach(function (x) { if (x.line === w.line) reveal(x); });
  }
  function drawText() {
    stop(); clearTimeout(pause); pause = 0;
    words = []; current = -1;
    var box = $('text'); box.textContent = ''; box.className = state.script ? 'pm-myanmar' : '';
    splitLines(rules[state.at].pali).forEach(function (line, l) {
      var p = el('p', 'pm-line');
      line.forEach(function (text, k) {
        var node = el('button', 'pm-word'), i = words.length, w = { text: text, node: node, line: l, last: k === line.length - 1 };
        node.type = 'button'; node.onclick = function () { pressWord(i); };
        words.push(w); cover(w, state.mode === PROMPT || state.mode === 2); p.append(node, ' ');
      });
      box.appendChild(p);
    });
    var chain = state.mode === CHAIN;
    $('chain').hidden = !chain; $('hint').hidden = chain; $('hint').textContent = T.hints[state.mode] || '';
    if (chain) { makePlan(); step = Math.min(Math.max(0, state.chain[rules[state.at].id] | 0), plan.length); read = 0; drawChain(); }
  }
  function sectionOf(rule) { return sections.findIndex(function (s) { return rule.id.indexOf(s.code) === 0; }); }
  function optionText(rule) { return (state.done.indexOf(rule.id) >= 0 ? '✓ ' : '') + rule.id.slice(2) + (rule.title ? '. ' + rule.title : ''); }
  function drawRule() {
    var rule = rules[state.at], s = sectionOf(rule);
    $('section').value = s;
    $('rule').textContent = '';
    rules.forEach(function (r, i) { if (sectionOf(r) === s) { var o = el('option', '', optionText(r)); o.value = i; $('rule').appendChild(o); } });
    $('rule').value = state.at;
    $('rule-title').textContent = sections[s].name + ' ' + rule.id.slice(2) + ' ';
    $('rule-title').appendChild(el('small', '', rule.title));
    $('meaning').textContent = '';
    rule.vi.forEach(function (x) { $('meaning').appendChild(el('p', '', x)); });
    rule.notes.forEach(function (n) { $('meaning').appendChild(el('p', 'pm-note', '[' + n[0] + '] ' + n[1])); });
    $('vibhanga').href = '../vi/vinaya/' + rule.vibhanga.replace('#', '.html#');
    $('prev').disabled = !state.at; $('next').disabled = state.at === rules.length - 1;
    clearRecording(); drawText(); drawProgress(); save();
  }
  function drawProgress() {
    var yes = state.done.indexOf(rules[state.at].id) >= 0;
    $('count').textContent = T.count(state.done.length, rules.length);
    $('fill').style.width = 100 * state.done.length / rules.length + '%';
    $('done').textContent = yes ? '✓ ' + T.done : T.undone; $('done').setAttribute('aria-pressed', String(yes));
  }
  function setSize() { document.querySelector('.pm').style.setProperty('--pm-size', [18, innerWidth < 700 ? 20 : 23, 27][state.size] + 'px'); }
  // Một hàng nút chọn một: nút thứ i ứng với giá trị i
  function choice(id, key, changed) {
    var buttons = [].slice.call($(id).children);
    function paint() { buttons.forEach(function (b, i) { b.setAttribute('aria-pressed', String(state[key] === i)); }); }
    buttons.forEach(function (b, i) { b.onclick = function () { state[key] = i; save(); paint(); if (changed) changed(); }; });
    paint();
  }
  function go(at) { state.at = Math.max(0, Math.min(rules.length - 1, at)); drawRule(); }

  /* ---------- Tự ghi âm ---------- */
  var recorder = null, startedAt = 0, slips = [], audioUrl = '';
  function clearRecording() {
    if (recorder && recorder.state === 'recording') { recorder.onstop = null; recorder.stop(); recorder.stream.getTracks().forEach(function (t) { t.stop(); }); }
    recorder = null; slips = [];
    if (audioUrl) URL.revokeObjectURL(audioUrl);
    audioUrl = ''; $('audio').hidden = true; $('audio').removeAttribute('src'); $('marks').textContent = '';
    $('record').textContent = T.record; $('slip').disabled = true; $('record-state').textContent = T.recordIdle;
  }
  function clock(s) { return Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0'); }
  function startRecording() {
    clearRecording();
    var rule = state.at;
    var media = navigator.mediaDevices && window.MediaRecorder ? navigator.mediaDevices.getUserMedia({ audio: true }) : Promise.reject(new Error('no microphone'));
    $('record').disabled = true;
    media.then(function (stream) {
      function close() { stream.getTracks().forEach(function (t) { t.stop(); }); }
      if (rule !== state.at) { close(); return; }   // đã sang giới khác trong lúc chờ cho phép
      var chunks = [], r;
      try { r = new MediaRecorder(stream); } catch (e) { close(); throw e; }
      recorder = r;
      r.ondataavailable = function (e) { chunks.push(e.data); };
      r.onstop = function () {
        close();
        audioUrl = URL.createObjectURL(new Blob(chunks, { type: r.mimeType }));
        var audio = $('audio'); audio.src = audioUrl; audio.hidden = false;
        $('record').textContent = T.record; $('slip').disabled = true; $('record-state').textContent = T.recordDone(slips.length);
        slips.forEach(function (s) {
          var b = el('button', 'btn', clock(s)); b.type = 'button';
          b.onclick = function () { audio.currentTime = Math.max(0, s - 3); audio.play(); };   // lùi 3 giây để nghe cả đoạn trước chỗ vấp
          $('marks').appendChild(b);
        });
      };
      r.start(1000); startedAt = performance.now();
      $('record').textContent = T.recordStop; $('slip').disabled = false; $('record-state').textContent = T.recordOn;
    }).catch(function () { $('record-state').textContent = T.recordNo; }).then(function () { $('record').disabled = false; });
  }

  /* ---------- Xuất, nhập tiến độ ---------- */
  function exportProgress() {
    var a = el('a'), url = URL.createObjectURL(new Blob([JSON.stringify({ type: 'patimokkha-progress', version: 1, memorised: state.done })], { type: 'application/json' }));
    a.href = url; a.download = 'patimokkha-progress.json'; a.click();
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
    $('save-state').textContent = T.exported;
  }
  function importProgress(file) {
    file.text().then(function (text) {
      var data = JSON.parse(text);
      if (data.type !== 'patimokkha-progress' || !Array.isArray(data.memorised)) throw new Error('not a progress file');
      state.done = known(state.done.concat(data.memorised)); save();
      [].forEach.call($('rule').options, function (o) { o.textContent = optionText(rules[o.value]); });
      drawProgress(); $('save-state').textContent = T.imported(state.done.length);
    }).catch(function () { $('save-state').textContent = T.importNo; });
  }

  /* ---------- Học khi không có mạng ---------- */
  // sw.js giữ trang, lời giới và phông chữ trong máy, rồi báo về đã có mấy tệp; chỉ khi đủ mới báo học được khi tắt mạng.
  function offline() {
    var out = $('offline-state'), retry = $('offline-retry');
    if (!('serviceWorker' in navigator) || !window.isSecureContext) { out.textContent = T.offNo; return; }
    var sw = navigator.serviceWorker;
    sw.addEventListener('message', function (e) {
      var m = e.data || {};
      if (m.type !== 'patimokkha-offline') return;
      var full = m.have === m.total;
      out.textContent = full ? T.offReady : m.failed ? T.offPart : T.offSaving(m.have, m.total);
      retry.hidden = full || !m.failed;
    });
    function ask() {
      retry.hidden = true;
      sw.register('sw.js').then(function (reg) {
        var worker = reg.active || reg.installing || reg.waiting;
        if (worker) worker.postMessage('status');
      }).catch(function () { out.textContent = T.offPart; retry.hidden = false; });
    }
    retry.onclick = ask; ask();
  }

  /* ---------- Gắn nút ---------- */
  function start(data) {
    sections = data.sections; rules = data.rules; load();
    sections.forEach(function (s, i) { var o = el('option', '', s.name); o.value = i; $('section').appendChild(o); });
    $('section').onchange = function () { var code = sections[this.value].code; go(rules.findIndex(function (r) { return r.id === code + '1'; })); };
    $('rule').onchange = function () { go(+this.value); };
    $('prev').onclick = function () { go(state.at - 1); scrollTo(0, 0); };
    $('next').onclick = function () { go(state.at + 1); scrollTo(0, 0); };
    $('done').onclick = function () {
      var id = rules[state.at].id, i = state.done.indexOf(id);
      if (i < 0) state.done = known(state.done.concat(id)); else state.done.splice(i, 1);
      save(); drawProgress(); $('rule').selectedOptions[0].textContent = optionText(rules[state.at]);
      // Xin trình duyệt đừng tự dọn tiến độ và phần đã tải; không được thì vẫn học như thường
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(function () {});
    };
    choice('modes', 'mode', function () { drawText(); if (state.mode === CHAIN) document.querySelector('.pm-card').scrollIntoView({ block: 'start' }); });
    choice('speeds', 'speed');
    choice('reps', 'reps', function () { stop(); clearTimeout(pause); pause = 0; read = 0; drawChain(); });
    choice('scripts', 'script', drawText);
    choice('sizes', 'size', setSize);
    window.addEventListener('resize', setSize);
    $('play').onclick = function () {
      if (timer) { stop(); return; }
      $('play').textContent = T.stop; $('play').setAttribute('aria-pressed', 'true');
      if (state.mode === CHAIN) { if (step >= plan.length) toStep(0); runChain(plan[step].from); }
      else run(state.mode === READ && current > 0 && current < words.length ? current : 0);
    };
    $('chain-tap').onclick = function () { stop(); readOnce(); };
    $('chain-back').onclick = function () { stop(); toStep(step - 1); };
    $('chain-next').onclick = function () { stop(); toStep(step + 1); };
    $('record').onclick = function () { if (recorder && recorder.state === 'recording') recorder.stop(); else startRecording(); };
    $('slip').onclick = function () { slips.push((performance.now() - startedAt) / 1000); $('record-state').textContent = T.recordOn + ' ' + T.slip + ': ' + slips.length; };
    $('export').onclick = exportProgress;
    $('import').onclick = function () { $('import-file').click(); };
    $('import-file').onchange = function () { var f = this.files[0]; if (f) importProgress(f); this.value = ''; };
    setSize(); drawRule();
    $('loading').hidden = true; $('study').hidden = false; $('bar').hidden = false;
    offline();
  }
  $('loading').textContent = T.loading;
  fetch('rules.json').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(start).catch(function () { $('loading').textContent = T.loadNo; });
})();
