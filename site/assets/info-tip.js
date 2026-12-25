// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// Nút giải thích (i), dùng chung cho dhammaware.org và tipitaka.dhammaware.org: hai kho giữ hai bản giống hệt nhau.
// Máy tính: rê chuột là hiện hộp nổi, rời chuột 180 ms thì ẩn, rê vào hộp thì giữ; bấm hay Enter để ghim, bấm lần nữa để đóng.
// Cảm ứng: chạm để mở, chạm lại để đóng. Esc hoặc bấm ra ngoài thì đóng. Mỗi lúc một hộp, không đẩy bố cục.
// Khai báo, trước hay sau khi tệp này nạp đều được:
//   (window.infoTips = window.infoTips || []).push([".ibtn", function (nút) { return phần tử ẩn chứa lời giải thích, hoặc chuỗi chữ; }]);
(function () {
  'use strict';
  if (window.infoTip) return;
  var DELAY = 180, EDGE = 8, GAP = 6, kinds = window.infoTips = window.infoTips || [], box = null, cur = null, pinned = false, timer = 0, inside = false, raf = 0;
  var me = document.currentScript;
  if (me && me.src) { var css = document.createElement('link'); css.rel = 'stylesheet'; css.href = me.src.replace(/\.js(?=$|\?)/, '.css'); document.head.appendChild(css); }

  function kindOf(b) { for (var i = 0; i < kinds.length; i++) if (b.matches(kinds[i][0])) return kinds[i]; return null; }
  function buttonAt(t) {
    if (!t || !t.closest) return null;
    for (var i = 0; i < kinds.length; i++) { var b = t.closest(kinds[i][0]); if (b) return b; }
    return null;
  }
  function sourceOf(b) {
    var k = kindOf(b), s = k && k[1](b);
    // Trang có thể tự hiện lời giải bằng CSS khi tắt JavaScript: có hộp nổi rồi thì giữ ẩn
    if (s && s.style) s.style.display = 'none';
    return s;
  }
  // Trang phóng cỡ chữ bằng zoom trên main, footer: hộp nằm ngoài các khung ấy nên nhân cỡ chữ theo
  function zoomOf(e) { var z = 1; for (; e && e !== document.body; e = e.parentElement) z *= parseFloat(getComputedStyle(e).zoom) || 1; return z; }
  // Trình duyệt đời cũ (Chrome trước 128, Safari cũ) trả toạ độ chưa nhân zoom
  function rectOf(b, z) {
    var r = b.getBoundingClientRect(), k = z !== 1 && b.offsetWidth && Math.abs(r.width / b.offsetWidth - z) > 0.03 ? z : 1;
    return { left: r.left * k, right: r.right * k, top: r.top * k, bottom: r.bottom * k };
  }

  function place(z) {
    var r = rectOf(cur, z), W = document.documentElement.clientWidth, H = window.innerHeight;
    box.style.left = box.style.top = '0'; box.style.maxHeight = 'none';
    var w = box.offsetWidth, h = box.offsetHeight, below = H - r.bottom - GAP - EDGE, above = r.top - GAP - EDGE;
    var down = h <= below || below >= above, room = Math.max(60, down ? below : above);
    if (h > room) { box.style.maxHeight = room + 'px'; h = room; }
    // Nút ở nửa phải màn hình thì hộp mở về bên trái, để bám sát nút và không vươn ra ngoài thẻ
    var mid = (r.left + r.right) / 2, left = mid > W / 2 ? mid + 24 - w : mid - 24;
    box.style.left = Math.max(EDGE, Math.min(left, W - w - EDGE)) + 'px';
    box.style.top = (down ? r.bottom + GAP : r.top - GAP - h) + 'px';
  }
  function show(b, pin) {
    clearTimeout(timer); timer = 0;
    if (cur === b) { pinned = pinned || pin; return; }
    var src = sourceOf(b);
    if (!src) return;
    close();
    if (!box) { box = document.createElement('div'); box.id = 'info-tip'; box.className = 'info-tip'; box.setAttribute('role', 'tooltip'); }
    box.textContent = '';
    if (typeof src === 'string') box.textContent = src;
    else for (var n = src.firstChild; n; n = n.nextSibling) box.appendChild(n.cloneNode(true));
    // Trong hộp thoại đang mở thì đặt vào chính hộp thoại, nếu không sẽ bị nó che
    (b.closest('dialog[open],[aria-modal=true]') || document.body).appendChild(box);
    var z = zoomOf(b);
    box.style.fontSize = 14 * z + 'px'; box.hidden = false;
    cur = b; pinned = !!pin; box._z = z; place(z); box.scrollTop = 0;
    b.classList.add('on'); b.setAttribute('aria-expanded', 'true'); b.setAttribute('aria-describedby', box.id);
  }
  function close() {
    clearTimeout(timer); timer = 0;
    if (!cur) return;
    cur.classList.remove('on'); cur.setAttribute('aria-expanded', 'false'); cur.removeAttribute('aria-describedby');
    cur = null; pinned = false; box.hidden = true;
  }
  function leave() { if (cur && !pinned && !timer) timer = setTimeout(close, DELAY); }

  document.addEventListener('pointerover', function (e) {
    if (e.pointerType !== 'mouse') return;
    var b = buttonAt(e.target);
    if (b) show(b, false);
    else if (cur && box.contains(e.target)) { clearTimeout(timer); timer = 0; }
    else leave();
  }, true);
  document.documentElement.addEventListener('pointerleave', leave);
  // Bắt ở pha đầu và dừng tại đây: nút có thể nằm trong thẻ bấm được hoặc bảng chọn
  document.addEventListener('click', function (e) {
    if (box && box.contains(e.target)) { e.stopPropagation(); return; }
    var b = buttonAt(e.target);
    if (!b) return;
    e.preventDefault(); e.stopPropagation();
    if (cur === b && pinned) close(); else show(b, true);
  }, true);
  // Bấm ra ngoài: dùng pointerup vì iPhone không gửi click ở chỗ trống; kéo cuộn trang thì không tính
  document.addEventListener('pointerdown', function (e) { inside = !!(cur && (box.contains(e.target) || buttonAt(e.target))); }, true);
  document.addEventListener('pointerup', function (e) { if (cur && !inside && !box.contains(e.target) && !buttonAt(e.target)) close(); }, true);
  document.addEventListener('focusin', function (e) { var b = buttonAt(e.target); if (b) sourceOf(b); if (cur && e.target !== cur && !box.contains(e.target)) close(); });
  document.addEventListener('keydown', function (e) {
    if (cur && e.key === 'Escape') { e.preventDefault(); e.stopImmediatePropagation(); close(); return; }
    var b = (e.key === 'Enter' || e.key === ' ') && buttonAt(e.target);
    if (b && b.tagName !== 'BUTTON') { e.preventDefault(); b.click(); }
  }, true);
  // Cuộn hay đổi cỡ cửa sổ: hộp đi theo nút; nút khuất (ra ngoài màn hình, dưới đầu trang, trong bảng cuộn) thì đóng
  function follow(e) {
    if (!cur || raf || (e.target && box.contains(e.target))) return;
    raf = requestAnimationFrame(function () {
      raf = 0;
      if (!cur) return;
      var r = rectOf(cur, box._z), at = document.elementFromPoint((r.left + r.right) / 2, (r.top + r.bottom) / 2);
      if (!at || !(cur.contains(at) || box.contains(at))) close(); else place(box._z);
    });
  }
  document.addEventListener('scroll', follow, true);
  window.addEventListener('resize', follow);

  window.infoTip = { close: close };
})();
