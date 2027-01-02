// Dò kho câu hỏi về giới luật ngay trên thiết bị: không gửi câu hỏi đi đâu.
// Chỉ nhận là trúng khi hai câu có cùng những chữ mang nghĩa; khác đi thì để máy tìm theo ý nghĩa.
(function (root) {
  // Chữ đệm, không phân biệt được câu này với câu kia. "không" giữ riêng: là phủ định khi đứng giữa câu.
  var FILLER = 'thì là mà có bị được phạm giới tội gì sao thế nào ạ dạ thưa sư con xin hỏi cho cái vị tỳ khưu tì kheo một các những của và hay với ra vào đã đang sẽ cũng rồi lại nữa nếu khi lúc việc chuyện điều phải nên chăng'.split(' ');
  var SAME = { 'tì': 'tỳ', 'kheo': 'khưu', 'đt': 'thoại', 'phụ': 'nữ', 'đàn': 'nữ' };
  function words(text) {
    var s = String(text).normalize('NFC').toLowerCase().replace(/[.,;:!?"'“”‘’()\-–]/g, ' ').replace(/\s+/g, ' ').trim();
    // bỏ tiếng thưa, tiếng đệm cuối câu rồi mới tới đuôi hỏi
    s = s.replace(/( (ạ|vậy|thế|nhỉ|con|sư))+$/, '');
    // bỏ đuôi hỏi "… không", "… hay không", "… được không" trước khi so
    s = s.replace(/( (có|hay|được|bị|phạm( giới)?|sao))* (không|chăng|chứ)$/, '');
    return s.split(' ').filter(function (w) { return w && FILLER.indexOf(w) < 0; });
  }
  function unique(list) { return list.filter(function (x, i) { return list.indexOf(x) === i; }); }
  function keyOf(list) { return list.slice().sort().join(' '); }
  function make(questions) {
    var items = questions.map(function (q) { return { q: q, w: unique(words(q.q)) }; }), count = {};
    items.forEach(function (it) { it.w.forEach(function (w) { count[w] = (count[w] || 0) + 1; }); });
    // chữ càng hiếm trong kho càng nặng
    function weight(w) { return Math.log(1 + items.length / (1 + (count[w] || 0))); }
    function total(list) { return list.reduce(function (a, w) { return a + weight(w); }, 0); }
    function rank(text) {
      var w = unique(words(text));
      if (!w.length) return [];
      return items.map(function (it) {
        var both = total(w.filter(function (x) { return it.w.indexOf(x) >= 0; }));
        var mine = both / total(w), theirs = both / (total(it.w) || 1);
        return { q: it.q, score: mine && theirs ? 2 * mine * theirs / (mine + theirs) : 0 };
      }).sort(function (a, b) { return b.score - a.score; });
    }
    return {
      // Trúng: hai câu có đúng cùng những chữ mang nghĩa. Lệch một chữ ("bát" với "y", "người" với "muỗi") là không nhận.
      find: function (text) {
        var key = keyOf(unique(words(text)));
        if (!key) return null;
        var same = items.filter(function (it) { return keyOf(it.w) === key; });
        // nhiều câu trùng chữ mà chỉ sang điều khác nhau thì không đoán
        return same.length && same.every(function (it) { return it.q.rules.join() === same[0].q.rules.join(); }) ? same[0].q : null;
      },
      // Khi máy chủ không trả lời được: vài câu gần nhất, để người đọc tự chọn.
      near: function (text, n) { return rank(text).filter(function (x) { return x.score >= 0.35; }).slice(0, n || 3).map(function (x) { return x.q; }); }
    };
  }
  var api = { make: make, words: words };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.tkVinayaBank = api;
})(this);
