// SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
// So tên Pāli theo âm đọc: máy nghe giọng (và người gõ theo tai) hay tách vần, bỏ h, lẫn c với k. Chỉ dùng khi không tên nào khớp đúng chữ.
(function () {
  // Rút gọn: bỏ dấu và khoảng trắng, c như k, x như s, w như v, bỏ h sau phụ âm tắc, gộp chữ lặp
  function key(text) {
    return String(text).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/[^a-z]/g, '')
      .replace(/c/g, 'k').replace(/x/g, 's').replace(/w/g, 'v').replace(/([kgjtdpb])h/g, '$1').replace(/(.)\1+/g, '$1');
  }
  // Số chữ sai ít nhất khi tìm cụm needle ở bất cứ đâu trong hay
  function distance(needle, hay) {
    var row = [], i, j, diag, up, best;
    for (i = 0; i <= needle.length; i++) row[i] = i;
    best = needle.length;
    for (j = 0; j < hay.length; j++) {
      diag = 0;
      for (i = 1; i <= needle.length; i++) {
        up = row[i];
        row[i] = Math.min(diag + (needle[i - 1] === hay[j] ? 0 : 1), up + 1, row[i - 1] + 1);
        diag = up;
      }
      best = Math.min(best, row[needle.length]);
    }
    return best;
  }
  // Chữ dẫn đầu kiểu "bài kinh ...", không phải phần của tên
  var LEAD = /^(\s*(bài|kinh|bai|sutta|the|discourse)\s+)+/i;
  // Trả về chỉ số các tên gần giống nhất; tên ngắn phải đúng hẳn, từ 6 chữ cho sai 1, từ 10 chữ cho sai 2
  function match(query, names) {
    var q = key(String(query).replace(LEAD, '')), allow = q.length >= 10 ? 2 : q.length >= 6 ? 1 : 0, found = [], least = allow;
    if (q.length < 5 || q.length > 30) return [];
    names.forEach(function (name, i) {
      var d = distance(q, key(name));
      if (d < least) { least = d; found = []; }
      if (d <= least) found.push(i);
    });
    return found;
  }
  var api = { key: key, match: match };
  if (typeof module === 'object' && module.exports) module.exports = api; else window.tkPaliSound = api;
})();
