// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Hộp ghi chú nổi cho mốc chú thích [n] trong bài đọc: máy tính rê chuột là hiện, rời chuột 180 ms thì ẩn,
// rê vào hộp thì giữ mở. Liên kết vẫn bấm để nhảy tới ghi chú như cũ; cảm ứng không đổi gì; tắt JavaScript vẫn đọc được.
// Ở mục lục, tên chương mang data-note="mã khối" thì hộp hiện lời giới thiệu của chương; còn chỗ thì đứng bên phải tên, để không che các chương bên dưới.
// Dùng lại kiểu dáng .info-tip của info-tip.css, không đẩy bố cục.
(function () {
  'use strict';
  var DELAY = 180, EDGE = 8, GAP = 6, box = null, cur = null, timer = 0;
  var me = document.currentScript;
  if (me && me.src && !document.querySelector('link[href$="info-tip.css"]')) {
    var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = me.src.replace(/note-tip\.js.*$/, 'info-tip.css'); document.head.appendChild(css);
  }
  // Trang phóng cỡ chữ bằng zoom trên main: hộp nằm ngoài khung ấy nên nhân cỡ chữ theo
  function zoomOf(e) { var z = 1; for (; e && e !== document.body; e = e.parentElement) z *= parseFloat(getComputedStyle(e).zoom) || 1; return z; }
  function rectOf(a, z) {
    var r = a.getBoundingClientRect(), k = z !== 1 && a.offsetWidth && Math.abs(r.width / a.offsetWidth - z) > 0.03 ? z : 1;
    return { left: r.left * k, right: r.right * k, top: r.top * k, bottom: r.bottom * k };
  }
  function refOf(t) { return t && t.closest ? t.closest('a.fr,[data-note]') : null; }
  // Đi bằng bàn phím thì tiêu điểm nằm ở <summary>, còn data-note ở tên chương bên trong
  function focusRef(t) { return refOf(t) || (t && t.tagName === 'SUMMARY' ? t.querySelector('[data-note]') : null); }
  function owner(a) { return a.closest('summary') || a; }
  function textOf(a) {
    if (a.dataset.note) return document.getElementById(a.dataset.note);
    var id = (a.getAttribute('href') || '').replace(/^#/, ''), n = id && document.getElementById(id);
    return n ? n.querySelector('span') : null;
  }
  function place(z) {
    var r = rectOf(cur, z), W = document.documentElement.clientWidth, H = window.innerHeight;
    box.style.left = box.style.top = '0'; box.style.maxWidth = ''; box.style.maxHeight = 'none';
    var side = W - r.right - GAP * 2 - EDGE;
    if (cur.dataset.note && side >= 280) {
      box.style.maxWidth = side + 'px'; box.style.maxHeight = H - EDGE * 2 + 'px';
      box.style.left = r.right + GAP * 2 + 'px';
      box.style.top = Math.max(EDGE, Math.min(r.top - 11, H - EDGE - box.offsetHeight)) + 'px';
      return;
    }
    var w = box.offsetWidth, h = box.offsetHeight, below = H - r.bottom - GAP - EDGE, above = r.top - GAP - EDGE;
    var down = h <= below || below >= above, room = Math.max(60, down ? below : above);
    if (h > room) { box.style.maxHeight = room + 'px'; h = room; }
    var left = (r.left + r.right) / 2 - 24;
    box.style.left = Math.max(EDGE, Math.min(left, W - w - EDGE)) + 'px';
    box.style.top = (down ? r.bottom + GAP : r.top - GAP - h) + 'px';
  }
  function show(a) {
    clearTimeout(timer); timer = 0;
    if (cur === a) return;
    var src = textOf(a);
    if (!src) return;
    close();
    if (!box) { box = document.createElement('div'); box.id = 'note-tip'; box.className = 'info-tip'; box.setAttribute('role', 'tooltip'); }
    box.textContent = '';
    for (var n = src.firstChild; n; n = n.nextSibling) box.appendChild(n.cloneNode(true));
    box.lang = src.lang || '';
    document.body.appendChild(box);
    var z = zoomOf(a);
    box.style.fontSize = 14 * z + 'px'; box.hidden = false;
    cur = a; place(z); box.scrollTop = 0;
    owner(a).setAttribute('aria-describedby', box.id);
  }
  function close() {
    clearTimeout(timer); timer = 0;
    if (!cur) return;
    owner(cur).removeAttribute('aria-describedby'); cur = null; box.hidden = true;
  }
  function leave() { if (cur && !timer) timer = setTimeout(close, DELAY); }

  document.addEventListener('pointerover', function (e) {
    if (e.pointerType !== 'mouse') return;
    var a = refOf(e.target);
    if (a) show(a);
    else if (cur && box.contains(e.target)) { clearTimeout(timer); timer = 0; }
    else leave();
  }, true);
  document.documentElement.addEventListener('pointerleave', leave);
  // Bấm thì nhảy tới ghi chú: hộp đóng ngay, không chặn liên kết
  document.addEventListener('click', function (e) { if (focusRef(e.target.closest('summary') || e.target)) close(); }, true);
  document.addEventListener('focusin', function (e) { var a = focusRef(e.target); if (a) show(a); else close(); });
  document.addEventListener('focusout', function (e) { if (focusRef(e.target)) leave(); });
  document.addEventListener('keydown', function (e) { if (cur && e.key === 'Escape') close(); }, true);
  // Cuộn trang hay đổi cỡ cửa sổ thì đóng (cuộn ngay trong hộp dài thì giữ)
  document.addEventListener('scroll', function (e) { if (cur && !(e.target && box.contains(e.target))) close(); }, true);
  window.addEventListener('resize', close);
})();
