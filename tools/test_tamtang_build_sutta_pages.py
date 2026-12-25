# Kiểm trang Tạng Kinh: chữ trên trang trùng từng đoạn trong dữ liệu, chú thích đủ, neo đúng và không trùng, liên kết có đích,
# tên bài chỉ khác nguồn ở chữ hoa, trang trong site/ khớp bộ dựng.
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_build_sutta_pages as S


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.rows, self.notes, self.titles, self.ids, self.links, self.controls = [], [], [], [], [], []
        self.into = None
        self.noindex = False
        with open(path, encoding='utf-8') as f:
            self.raw = f.read()
        self.feed(self.raw)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get('class') or '').split()
        if a.get('id'):
            self.ids.append(a['id'])
        if a.get('aria-controls'):
            self.controls.append(a['aria-controls'])
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'meta' and a.get('name') == 'robots':
            self.noindex = 'noindex' in a['content']
        if tag == 'div' and 'rw' in classes:
            self.row = a['id']
        if tag == 'div' and 'vn' in classes:
            self.rows.append([self.row, ''])
            self.into = 'div'
        elif tag == 'p' and 'fn' in classes:
            self.notes.append('')
            self.into = 'p'
        elif tag in ('h1', 'h2'):
            self.titles.append('')
            self.into = tag

    def handle_endtag(self, tag):
        if tag == self.into:
            self.into = None

    def handle_data(self, data):
        if self.into == 'div':
            self.rows[-1][1] += data
        elif self.into == 'p':
            self.notes[-1] += data
        elif self.into:
            self.titles[-1] += data


books = S.all_books()
pages = [p for group in books.values() for p in group]
built = {p['id']: Page(os.path.join(S.OUT, p['id'] + '.html')) for p in pages}
built['index'] = Page(os.path.join(S.OUT, 'index.html'))
assert {n for n in os.listdir(S.OUT) if n.endswith('.html')} == {i + '.html' for i in built}, 'site/vi/sutta thừa hoặc thiếu trang'

used, dropped = set(), set()
for page in pages:
    got = built[page['id']]
    units = [u for t in page['texts'] for u in t['doc']['units']]
    want = [u['vi'] for t in page['texts'] for u in t['rows']]
    assert [text for _, text in got.rows] == want, 'lời dịch trên trang khác dữ liệu: ' + page['id']
    dropped |= {u['vi'] for u in units} - set(want)
    notes = [f for t in page['texts'] for f in t['doc']['footnotes']]
    assert got.notes == ['[%d] %s' % (f['n'], f['vi']) for f in notes], 'chú thích: ' + page['id']
    assert got.raw.count('class="fr"') == len(notes) == got.raw.count('class="fn"'), 'số chú thích trong bài: ' + page['id']
    verses = [u for t in page['texts'] for u in t['rows'] if 'verse_no' in u]
    where = dict(map(reversed, got.rows))
    for u in verses:
        assert where[u['vi']] == 'k%d' % u['verse_no'] and 'k%d' % u.get('verse_to', u['verse_no']) in got.ids, ('neo kệ', page['id'], u['verse_no'])
    for t in page['texts']:
        used.add(t['doc']['id'])
        if t['doc'].get('closing_title_vi'):
            assert t['name'] == S.closing_name(t['doc']['closing_title_vi']) and t['name'].lower() in t['doc']['closing_title_vi'].lower()
        else:
            assert t['name'].upper() == S.strip_number(t['doc']['title_vi']), t['doc']['id']
    assert page['name'] in got.titles[0]

# những dòng không vào phần đọc: chỉ tên Tạng, tên sách, tên nhóm, tên phẩm, tên bài (đã ở đầu trang) và hoa văn
for text in dropped:
    assert text == text.upper() or S.ORNAMENT.match(text), ('dòng bị bỏ', text)
have = {n[:-5] for n in os.listdir(S.DATA) if n.split('-')[1] in S.BOOKS}
assert used == have, have ^ used

for name, got in built.items():
    assert got.noindex and len(got.ids) == len(set(got.ids)), ('trùng neo', name)
    assert set(got.controls) - {'tree'} <= set(got.ids), ('nút (i) không có lời', name)
    for href in got.links:
        if href.startswith(('http', '../')):
            continue
        target, _, anchor = href.partition('#')
        dest = built[target[:-5]] if target else got
        assert not anchor or anchor in dest.ids, ('neo không có', name, href)

# cây thư mục và mục lục dẫn tới đủ mọi bài
with open(S.TREE, encoding='utf-8') as f:
    tree = json.load(f)
assert [n['k'] for n in tree] == ['vinaya', 'sutta'] and tree[1] == S.build_tree(books), 'cây thư mục cũ, chạy lại tamtang_build_sutta_pages.py'
codes, spots = [], []


def walk(nodes):
    for n in nodes:
        if 'p' in n:
            assert n['s'] in built[n['p']].ids, n
            spots.append(n['p'] + '.html#' + n['s'])
        elif 'i' in n and 'c' not in n:
            spots.append(n['i'] + '.html')
        codes.extend([n['a']] if 'a' in n else [])
        walk(n.get('c', []))


walk([tree[1]])
listed = [h for h in built['index'].links if h.startswith('kn-')]
assert listed == spots and len(codes) == len(set(codes)) == len(used), 'mục lục và cây thư mục lệch nhau'

# trang đang có là đúng trang bộ dựng tạo ra
shell = S.template()
for k, page in enumerate(pages):
    fresh = S.build_page(page, pages[k - 1] if k else None, pages[k + 1] if k + 1 < len(pages) else None, shell)
    assert fresh == built[page['id']].raw, 'trang cũ, chạy lại tamtang_build_sutta_pages.py: ' + page['id']
assert S.build_index(books, shell) == built['index'].raw

# kệ liền số từ đầu tới cuối sách; từ 24/12/2026 không còn chỗ trống nào (kệ 326 đến 334 Trưởng Lão Ni Kệ đã có, theo PDF)
gaps = []
for book, last in (('dhp', 423), ('pv', 823), ('thag', 1291), ('thig', 521)):
    numbers = [n for p in books[book] for i in built[p['id']].ids if re.fullmatch(r'k\d+', i) for n in [int(i[1:])] if n < S.OTHER_ROWS]
    lost = [n for p in books[book] for t in p['texts'] for g in t['doc'].get('missing_verses', []) for n in range(g['from'], g['to'] + 1)]
    assert numbers == [n for n in range(1, last + 1) if n not in lost], ('số kệ', book)
    gaps += lost
assert gaps == [], gaps
notes = {name: re.findall(r'(id="k\d+"[^\n]*)<p class="gap ui">([^<]*)</p>\n<div class="rw" id="(k\d+)"', got.raw) for name, got in built.items() if 'class="gap' in got.raw}
assert not notes, notes
assert S.missing_note({'from': 1, 'to': 2}) == '<p class="gap ui">Kệ 1–2: nguồn chưa có lời dịch.</p>'       # cách nhắc vẫn giữ cho sách nạp sau

# vài chỗ dễ sai
assert [S.closing_name(x) for x in ('Chuyện Ngạ Quỷ Người Thợ Săn Thú thứ nhì là thứ tám.', 'Kệ ngôn của vị sa-di của trưởng lão Vanavaccha.', 'Thiên Cung Chiếc Ghế thứ nhất.')] == [
    'Chuyện Ngạ Quỷ Người Thợ Săn Thú thứ nhì', 'Vị sa-di của trưởng lão Vanavaccha', 'Thiên Cung Chiếc Ghế thứ nhất']
assert [len(books[b]) for b in S.BOOKS] == [9, 26, 80, 11, 85, 51, 21, 16]
assert re.search(r'KỆ NGÔN MỞ ĐẦU(?:(?!<h2).)*<h2 id="s1">1\. Trưởng lão Subhūti</h2>', built['kn-thag-1'].raw, re.S)
assert S.readable('SỰ GIÁC NGỘ - KINH THỨ NHẤT') == 'Sự Giác Ngộ - Kinh thứ nhất' and S.readable('PHẨM MAÑJEṬṬHAKA') == 'Phẩm Mañjeṭṭhaka'
assert '<a class="vno" href="#k1">[01]</a> <span class="vl">1. ' in built['kn-dhp-1'].raw
assert [len(p['texts']) for p in books['iti']] == [10, 10, 7, 10, 12, 10, 10, 10, 10, 10, 13]
assert re.search(r'id="s50">3\. 1\. 1\. Kinh Bất Thiện Căn', built['kn-iti-3-1'].raw)
# bài có ở DhammaPāṭha thì chỉ đường đúng bài; sách khác không có dòng ấy
for page in pages:
    links = [h for h in built[page['id']].links if 'dhammaware.org/dpt/' in h]
    want = ['https://dhammaware.org/dpt/kp%s/' % page['id'].rsplit('-', 1)[1]] if page['book'] == 'khp' else []
    assert links == want and 'bản lưu trữ tham khảo' in built[page['id']].raw, page['id']
print('ĐẠT: %d trang, %d bài khớp từng đoạn; chú thích, neo, liên kết, cây thư mục đủ' % (len(pages), len(used)))
