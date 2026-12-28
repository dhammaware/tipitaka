// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Trang Các kỳ Kết tập: khung tóm tắt khi rê chuột (hoặc đi bằng phím Tab) vào liên kết có data-summary="mã khối".
// Tên nhân vật (span.who) không dẫn đi đâu: rê chuột, Tab, chạm hoặc Enter để mở khung; chạm lại, chạm ra ngoài hoặc Esc thì đóng.
// Khung đứng phía trên dòng có liên kết để không che các dòng bên dưới. Bấm vẫn mở trang như cũ; cảm ứng không đổi gì;
// tắt JavaScript thì chỉ còn liên kết. Dùng lại kiểu dáng .info-tip của info-tip.css.
(function () {
  'use strict';
  var DELAY = 180, EDGE = 8, GAP = 6, box = null, cur = null, timer = 0;
  function linkOf(t) { return t && t.closest ? t.closest('a[data-summary],.who[data-summary]') : null; }
  // Trang phóng cỡ chữ bằng zoom trên main: khung nằm ngoài main nên nhân cỡ chữ theo
  function zoomOf(e) { var z = 1; for (; e && e !== document.body; e = e.parentElement) z *= parseFloat(getComputedStyle(e).zoom) || 1; return z; }
  function place(z) {
    // Trình duyệt đời cũ trả toạ độ chưa nhân zoom
    var all = cur.getBoundingClientRect(), k = z !== 1 && cur.offsetWidth && Math.abs(all.width / cur.offsetWidth - z) > 0.03 ? z : 1;
    var lines = cur.getClientRects(), first = lines[0], last = lines[lines.length - 1];
    var W = document.documentElement.clientWidth, bar = document.querySelector('header.top');
    var ceiling = Math.max(EDGE, bar ? bar.getBoundingClientRect().bottom + 2 : 0);
    box.style.left = box.style.top = '0';
    var top = first.top * k - GAP - box.offsetHeight;
    // Liên kết sát đầu trang, phía trên không đủ chỗ: đành mở xuống dưới
    if (top < ceiling) top = last.bottom * k + GAP;
    box.style.left = Math.max(EDGE, Math.min(first.left * k, W - box.offsetWidth - EDGE)) + 'px';
    box.style.top = top + 'px';
  }
  function show(a) {
    clearTimeout(timer); timer = 0;
    if (cur === a) return;
    var src = document.getElementById(a.dataset.summary);
    if (!src) return;
    close();
    if (!box) { box = document.createElement('div'); box.id = 'summary-tip'; box.className = 'info-tip'; box.setAttribute('role', 'tooltip'); }
    box.textContent = '';
    for (var n = src.firstChild; n; n = n.nextSibling) box.appendChild(n.cloneNode(true));
    document.body.appendChild(box);
    var z = zoomOf(a);
    box.style.fontSize = 14 * z + 'px'; box.hidden = false;
    cur = a; place(z);
    a.setAttribute('aria-describedby', box.id);
  }
  function close() {
    clearTimeout(timer); timer = 0;
    if (!cur) return;
    cur.removeAttribute('aria-describedby'); cur = null; box.hidden = true;
  }
  function leave() { if (cur && !timer) timer = setTimeout(close, DELAY); }

  document.addEventListener('pointerover', function (e) {
    if (e.pointerType !== 'mouse') return;
    var a = linkOf(e.target);
    if (a) show(a);
    else if (cur && box.contains(e.target)) { clearTimeout(timer); timer = 0; }
    else leave();
  }, true);
  document.documentElement.addEventListener('pointerleave', leave);
  // Chỉ mở theo tiêu điểm khi đi bằng bàn phím: chạm tay cũng đặt tiêu điểm vào liên kết
  document.addEventListener('focusin', function (e) { var a = linkOf(e.target); if (a && a.matches(':focus-visible')) show(a); else if (!a) close(); });
  // Tên nhân vật: bấm bằng chuột giữ khung đang mở, chạm tay hoặc phím thì mở rồi đóng
  function toggle(a) { if (cur === a) close(); else show(a); }
  document.addEventListener('click', function (e) {
    var a = linkOf(e.target);
    if (a && a.matches('.who')) { if (e.pointerType === 'mouse') show(a); else toggle(a); }
    else if (cur && !a && !box.contains(e.target)) close();
  });
  document.addEventListener('focusout', function (e) { if (linkOf(e.target)) leave(); });
  document.addEventListener('keydown', function (e) { 
    if (cur && e.key === 'Escape') close();
    else if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('.who')) { e.preventDefault(); toggle(e.target); }
  }, true);
  document.addEventListener('scroll', close, true);
  window.addEventListener('resize', close);
  window.addEventListener('pagehide', close);
})();
