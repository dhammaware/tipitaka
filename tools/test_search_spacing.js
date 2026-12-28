// Kiểm thử bước "coi khoảng trắng là thừa" khi tìm trong nội dung bài; chạy: node tools/test_search_spacing.js
const path = require('path');
global.document = { documentElement: { lang: 'vi' }, currentScript: { src: 'http://x/assets/search.js' } };
global.window = {};
// Chữ giao diện của search.js nằm ở i18n/vi.json (nhóm search); tk.js không chạy được ngoài trình duyệt nên chỉ giả lập phần cần dùng
global.tk = { code: 'vi', N: { search: require('../site/assets/i18n/vi.json').search }, fmt: (s, v) => s.replace(/\{(\w+)\}/g, (m, k) => v[k]) };
const rows = [[1, 'bjt', 'cattāro satipaṭṭhānā bhāvetabbā'], [2, 'bjt', 'sati ca sampajaññañca'], [3, 'vi', 'sati patthana trong lời Việt']];
global.fetch = () => Promise.resolve({ ok: true, json: () => Promise.resolve({ texts: { 'bjt/x': rows } }) });
require(path.join(__dirname, '..', 'site', 'assets', 'search.js'));
const S = window.tkSearch, bad = [];
function ok(cond, msg) { if (!cond) bad.push(msg); }
function keys(tier) { return tier.map(h => h.r.k).join(); }
S.load('bjt/dn').then(() => {
  ok(keys(S.search('sati patthana', 'pi', 'bjt/dn')[0]) === '1', 'chữ Pāli tách rời không ra đoạn viết liền');
  ok(keys(S.search('satipatthana', 'pi', 'bjt/dn')[0]) === '1', 'chữ Pāli viết liền phải khớp như cũ');
  ok(keys(S.search('sati ca', 'pi', 'bjt/dn')[0]) === '2', 'cụm khớp đúng thì giữ kết quả cũ');
  ok(S.search('sati patthana', '', 'bjt/dn')[0].every(h => h.r.k === 3), 'đã có cụm khớp thì không ghép chữ');
  console.log(bad.length ? 'LỖI:\n- ' + bad.join('\n- ') : 'ĐẠT'); process.exit(bad.length ? 1 : 0);
});
