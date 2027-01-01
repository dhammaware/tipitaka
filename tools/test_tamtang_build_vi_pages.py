# Kiểm trang cột Việt: chữ trên trang trùng từng khối trong dữ liệu (không thêm gì), chú thích đủ, mở lập chỉ mục, liên kết nội bộ có đích.
import html, os, re, sys, json
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_build_vi_pages as P
OUT = P.OUT

class Q(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.vn = []; s.fn = []; s.h1 = ''; s.mode = None; s.buf = ''; s.links = []; s.pl = 0; s.robots = False; s.depth = 0
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == 'meta' and a.get('name') == 'robots' and a.get('content') == 'index, follow': s.robots = True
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
# mục lục: mỗi bài đúng một liên kết; mọi khung đóng sẵn; Sekhiya gom đủ bảy phẩm; nhãn đối chiếu không lặp trong khung đã ghi nhãn
index = open(os.path.join(OUT, 'index.html'), encoding='utf-8').read(); toc = index[index.index('<main'):index.index('</main>')]
assert sorted(re.findall(r'href="([\w-]+)\.html"', toc)) == sorted(ids), 'mục lục thiếu hoặc lặp bài'
assert toc.count('<details class="bk">') == 9 and '<details' in toc and not re.search(r'<details[^>]* open', toc)
assert [len(re.findall('<a ', x)) for x in re.findall(r'<ul class="sg-n">(.*?)</ul>', toc)] == [10, 10, 10, 10, 10, 10, 15]
assert 'aria-label="8. 7. 15."' in toc and '8. 7. Phẩm Giày Dép' in toc
class Marks(HTMLParser):      # told: mỗi khung đang mở đã có nhãn hay chưa; seen: các bài nằm dưới một nhãn
    def __init__(s): super().__init__(); s.told = []; s.href = None; s.seen = {}
    def handle_starttag(s, tag, a):
        if tag == 'details': s.told.append(''); s.href = None
        if tag == 'a': s.href = dict(a)['href'][:-5]; s.seen[s.href] = [x for x in s.told if x]
    def handle_endtag(s, tag):
        if tag == 'details': s.told.pop()
        if tag == 'li' or tag == 'div': s.href = None
    def handle_data(s, d):
        m = re.search('có đối chiếu Pāli.*', d)
        if not m or not s.told: return
        if s.href: s.seen[s.href].append(m[0])
        else: s.told[-1] = m[0]
marks = Marks(); marks.feed(toc[toc.index('<details'):])
for i in ids:
    if i not in P.FRONT and i + '-1' not in ids and i + '-1-1' not in ids: assert len(marks.seen[i]) == (i in P.PALI_PAGE), ('nhãn đối chiếu lệch', i, marks.seen[i])
# hộp nổi tên chương: đủ mọi chương, chữ nguyên văn của khối trong Lời giới thiệu, không có hộp rỗng
used = re.findall(r'data-note="([^"]+)"', toc); texts = dict(re.findall(r'<p id="(lead-[^"]+)" lang="vi">(.*?)</p>', toc))
assert set(used) == set(texts) and len(used) == 59, (len(used), set(used) ^ set(texts))
# đoạn dùng cho hai chương thì chương sau có dòng báo lời dẫn gộp, và chỉ những chỗ ấy có
assert toc.count('data-note-about=') == len(used) - len(texts) == 2
assert all(re.search(r'data-note="%s" data-note-about=' % k, toc) for k in used if used.count(k) > 1)
for key, text in texts.items():
    fid, block = key[5:].rsplit('-', 1); source = next(u['vi'] for u in P.load(fid)['units'] if u['n'] == int(block))
    plain = html.unescape(re.sub('<[^>]+>', '', text))
    assert len(plain) > 10 and source.strip().endswith(plain) and len(source.strip()) - len(plain) <= 4, key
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
print('ĐẠT: %d trang khớp từng khối; chú thích đủ; mở lập chỉ mục; không có cột Pāli; liên kết nội bộ có đích' % n)
