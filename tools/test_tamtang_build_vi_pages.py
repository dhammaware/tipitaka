# Kiểm trang cột Việt: chữ trên trang trùng từng khối trong dữ liệu (không thêm gì), chú thích đủ, noindex, liên kết nội bộ có đích.
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import os, re, sys, json
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_build_vi_pages as P
OUT = P.OUT

class Q(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.vn = []; s.fn = []; s.h1 = ''; s.mode = None; s.buf = ''; s.links = []; s.pl = 0; s.robots = False; s.depth = 0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == 'meta' and a.get('name') == 'robots' and 'noindex' in a.get('content', ''): s.robots = True
        if tag == 'a' and a.get('href'): s.links.append(a['href'])
        c = a.get('class', '')
        if tag == 'div' and 'vn' in c.split(): s.mode = 'vn'; s.buf = ''
        elif tag == 'p' and 'fn' in c.split(): s.mode = 'fn'; s.buf = ''
        elif tag == 'h1': s.mode = 'h1'; s.buf = ''
        if 'pl' in c.split(): s.pl += 1
    def handle_endtag(s, tag):
        if s.mode == 'vn' and tag == 'div': s.vn.append(s.buf); s.mode = None
        elif s.mode == 'fn' and tag == 'p': s.fn.append(s.buf); s.mode = None
        elif s.mode == 'h1' and tag == 'h1': s.h1 = s.buf; s.mode = None
    def handle_data(s, d):
        if s.mode: s.buf += d

P.PAGE = P.template(); ids = P.order(); n = 0
files = set(os.listdir(OUT))
for k, i in enumerate(ids):
    if i in P.PALI_PAGE: continue
    d = P.load(i); q = Q(); q.feed(open(os.path.join(OUT, i + '.html'), encoding='utf-8').read())
    us = d['units']; skip = 1 if (us[0]['kind'] == 'heading' and i not in P.FRONT) else 0
    g = P.group_heading(d)
    if g: skip = 2      # bài đầu phẩm: tên phẩm ở nhãn nhỏ, tên điều học ở h1
    assert q.vn == [u['vi'] for u in us[skip:]], 'lời dịch trên trang khác dữ liệu: ' + i
    if skip: assert q.h1 == us[skip - 1]['vi'], i
    if g: assert '<p class="kick ui">%s</p>' % P.E(us[0]['vi']) in open(os.path.join(OUT, i + '.html'), encoding='utf-8').read(), i
    assert [re.sub(r'^\[\d+\] ', '', x) for x in q.fn] == [f['vi'] for f in d.get('footnotes', [])], 'chú thích: ' + i
    assert q.robots and q.pl == 0, i
    for h in q.links:
        if h.startswith(('http', '#', '../')): continue
        f, _, anc = h.partition('#')
        assert f in files, (i, h)
        if anc: assert 'id="%s"' % anc in open(os.path.join(OUT, f), encoding='utf-8').read(), ('neo không có', i, h)   # liên kết có neo thì neo phải có thật
    n += 1
q = Q(); q.feed(open(os.path.join(OUT, 'index.html'), encoding='utf-8').read())
assert len([h for h in q.links if h.endswith('.html')]) >= len(ids), 'mục lục thiếu liên kết'
# mọi trang đọc nạp cùng một bộ tệp, có đủ tk.js và tree.js; trang chủ viết tay nạp cùng tk.css, tk.js
A = r'(?:src|href|data-tree)="[./]*assets/((?:tk|tree)\.(?:css|js|json)[^"]*)"'
assert sorted(re.findall(A, P.PAGE)) == ['tk.css', 'tk.js', 'tree.js', 'tree.json']
for i in ids + ['index']:
    assert re.findall(A, open(os.path.join(OUT, i + '.html'), encoding='utf-8').read()) == re.findall(A, P.PAGE), ('tệp nạp lệch', i)
for l in ('vi', 'en'):
    assert re.findall(A, open(os.path.join(P.ROOT, 'site', l, 'index.html'), encoding='utf-8').read()) == ['tk.css', 'tk.js'], ('tệp nạp lệch ở trang chủ', l)
# tên bài: tên điều học, không phải tên phẩm
groups = [i for i in ids if P.group_heading(P.load(i))]
assert len(groups) == 22 and P.label(P.load('bu-vb-5-2-1')).startswith('5. 2. 1. '), len(groups)
# tên tắt: mỗi điều học đúng một tên, không trùng, đủ số điều của từng nhóm
codes = P.short_codes(ids); seen = {}
for i, c in codes.items():
    assert (i[:2], c) not in seen, ('tên tắt trùng', i, seen.get((i[:2], c))); seen[(i[:2], c)] = i
last = {}
for i, c in codes.items():
    m = re.match(r'([a-z]+)(\d+)(?:-(\d+))?$', c)
    if m:
        k = i[:2] + ' ' + m[1]; assert int(m[2]) == last.get(k, 0) + 1, i; last[k] = int(m[3] or m[2])
assert last == {'bu pj': 4, 'bu ss': 13, 'bu ay': 2, 'bu np': 30, 'bu pc': 92, 'bu pd': 4, 'bu sk': 75, 'bi pj': 4, 'bi ss': 10, 'bi np': 12, 'bi pc': 96, 'bi pd': 8}, last
assert codes['bu-vb-ay2'] == 'ay2' and codes['bu-vb-5-2-1'] == 'np11'
print('ĐẠT: %d trang khớp từng khối; chú thích đủ; noindex; không có cột Pāli; liên kết nội bộ có đích' % n)
