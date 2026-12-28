# Kiểm trang /pali/: tệp trong kho đúng bản vừa dựng; đủ và đúng từng chữ của dữ liệu; chữ Sinhala dựng lại từ trang trùng nguồn; neo, liên kết, nhãn hai thứ tiếng đủ.
import collections
import json
import os
import posixpath
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit
import pali_build_pages as P
import pali_load_bjt
import search_index

SITE = os.path.join(P.ROOT, 'site')
SINHALA = re.compile('[\u0D80-\u0DFF]')
VOID = {'br', 'img', 'link', 'meta', 'input', 'path', 'circle', 'rect'}


class Page(HTMLParser):
    """Lấy các ô chữ Pāli (từng mẩu chữ một), neo, liên kết của trang."""

    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.raw, self.ids, self.links, self.cells, self.stack, self.cell = raw, [], [], [], [], None
        self.sign, self.fresh = None, True      # sign: độ sâu của ô bọc dấu Sinhala lạc chỗ; ô ấy không tách mẩu chữ làm đôi
        self.feed(raw)
        assert not self.stack, self.stack

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        self.links += [(a[k], tag) for k in ('href', 'src', 'data-en-href', 'data-tree') if k in a]
        if tag == 'button' and 'ibtn' in a.get('class', ''):
            self.links.append(('#' + a['aria-controls'], tag))
        if a.get('class') == 'la':
            self.cell = {'depth': len(self.stack), 'parts': [], 'marks': [], 'native': json.loads(a['data-native']) if 'data-native' in a else None}
            self.cells.append(self.cell)
        if self.cell and self.sign is None and 'stray' in a.get('class', '').split():
            self.sign = len(self.stack)
        elif self.sign is None:
            self.fresh = True
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        assert self.stack.pop() == tag, tag
        if self.sign is None:
            self.fresh = True
        elif len(self.stack) == self.sign:
            self.sign = None
        if self.cell and len(self.stack) == self.cell['depth']:
            self.cell = None

    def handle_data(self, data):
        if not self.cell or 'button' in self.stack:
            return
        if 'sup' in self.stack:
            self.cell['marks'].append(data)
        elif self.fresh:
            self.cell['parts'].append(data)
            self.fresh = False
        else:
            self.cell['parts'][-1] += data


def squeeze(text):
    return re.sub(r'\s+', ' ', text).strip()


def bare(text):
    return squeeze(P.plain(text))


built = P.build()
assert P.files_on_disk() == set(built), 'tệp thừa hoặc thiếu, chạy lại pali_build_pages.py: %s' % sorted(P.files_on_disk() ^ set(built))
parsed = {}
for name, text in built.items():
    assert P.read(os.path.join(P.OUT, name)) == text, 'trang cũ, chạy lại pali_build_pages.py: ' + name
    if name.endswith('.html'):
        parsed[name] = Page(text)

# 1. bảng khai báo khớp danh sách bài của nguồn; đủ bài mỗi bộ ở mỗi ấn bản, mỗi trang có bài kia để đối chiếu
assert set(P.NIKAYAS) <= set(search_index.NIKAYAS), 'bộ dựng trang mà không có chỉ mục tìm'
for key, nikaya in P.NIKAYAS.items():
    if 'vaggas' not in nikaya:
        continue      # Tương Ưng: xem mục 4g
    every = range(1, nikaya['last'] + 1)
    ids = [u['id'] for u in P.load('units-bjt.json')['units'] if P.key_of(u['id']) == key]
    assert [P.number_of('bjt', i) for i in ids] == list(every) and [P.unit_of('bjt', key, n) for n in every] == ids, key
    assert [P.number_of('ms', P.unit_of('ms', key, n)) for n in every] == list(every), key
    assert [v[1] for v in nikaya['vaggas']] == sorted({v[1] for v in nikaya['vaggas']}), key
items = {ed: P.pages(ed) for ed in P.EDITIONS}
linked = {(key, bjt) for key, bjt, _ in P.crosswalk(items)}      # bài BJT có lối sang Mahāsaṅgīti
for ed, rows in items.items():
    assert [p['key'] for p in rows] == sorted((p['key'] for p in rows), key=list(P.NIKAYAS).index), ed
    for key in P.keys_of(ed):
        nikaya = P.NIKAYAS[key]
        if 'vaggas' not in nikaya:
            continue
        numbers = [t['number'] for p in rows if p['key'] == key for t in p['texts']]
        assert numbers == sorted(numbers) and sorted(set(numbers)) == list(range(1, nikaya['last'] + 1)), (ed, key)
    for p in rows:
        if 'tiers' in p:
            assert [t['unit'] for t in p['texts']] == p['units']
            continue
        assert [P.unit_of(ed, p['key'], t['number']) for t in p['texts']] == p['units']
assert {ed: [sum(p['key'] == key for p in rows) for key in P.NIKAYAS] for ed, rows in items.items()} == {'bjt': [34, 131, 254, 206, 427, 163, 361], 'ms': [35, 149, 293, 256, 550, 160, 278]}
assert [p['title'] for p in items['bjt']][:3] == ['Brahmajālasutta', 'Sāmaññaphalasutta', 'Ambaṭṭhasutta']

# 2. BJT: ghép mọi trang lại ra đúng từng mục và từng chú thích của dữ liệu; dựng ngược từng mẩu chữ ra đúng chữ Sinhala
cells = [c for p in items['bjt'] for c in parsed['bjt/%s/%s.html' % (P.pitaka_of(p['key']), p['id'])].cells]
want, used, shown = [], [], []      # used, shown: (tệp, trang, chữ) của từng mục, từng chú thích, theo thứ tự trên trang web
units = P.bjt_units()
for p in items['bjt']:
    sheets = [(units[u][0], *s) for u in p['units'] for s in P.bjt_sheets(units, u, P.part_of(p, u))]
    # chú thích không có dấu dẫn đứng cuối trang, dưới nhãn riêng
    loose = [{'text': r.lines[0], **({'native': r.native} if r.native is not None else {})} for r in p['unmarked'].values()]
    loose_at = {id(r): next(f for u in p['units'] for f, n, _, _ in sheets if f == units[u][0] and n == r.page) for r in p['unmarked'].values()}
    entries = [(f, n, e['text']) for f, n, es, _ in sheets for e in es if e['text'] and e['text'] not in P.RULES]
    used += entries
    # hai bài cùng trang cùng trỏ tới một chú thích thì trang chỉ hiện một lần, ở chỗ của bài đầu
    unique = {(f, n, e['text']): e for f, n, _, es in sheets for e in es}
    notes = list(unique) + [(loose_at[id(r)], r.page, r.lines[0]) for r in p['unmarked'].values()]
    shown += notes
    want += [e for _, _, es, _ in sheets for e in es if e['text'] and e['text'] not in P.RULES] + list(unique.values()) + loose
source = [(f, s) for f in sorted((f for f in pali_load_bjt.read_scope() if P.is_built(f)), key=P.book_order) for s in P.load('bjt/%s.json' % f)['pages']]      # tệp Tạng Luật nạp hai đợt, không theo thứ tự sách
assert used == [(f, s['pageNum'], e['text']) for f, s in source for e in s['entries'] if e['text'] and e['text'] not in P.RULES], 'mục BJT thiếu, thừa hoặc sai thứ tự'
notes = collections.Counter((f, s['pageNum'], e['text']) for f, s in source for e in s['footnotes'])
twice = collections.Counter(shown) - notes
assert not notes - collections.Counter(shown) and sorted((f, n) for f, n, _ in twice.elements()) == [('an-1', 40), ('an-3-3', 512), ('an-3-3', 544), ('ap-vbh-6', 322), ('kn-ap-1-53', 374), ('kn-mn-6', 344), ('mn-1-5', 672), ('sn-2-2', 320), ('sn-4-1-12', 362)], sorted((f, n) for f, n, _ in twice.elements())
assert len(cells) == len(want), (len(cells), len(want))
for cell, e in zip(cells, want):
    assert squeeze(''.join(cell['parts'])) == bare(e['text']), e['text'][:80]
    assert cell['marks'] == [v for k, v in P.pieces(e['text']) if k == 'n']
    original = pali_load_bjt.to_native(e)['text']
    solid = [x for x in cell['parts'] if x.strip()]
    if cell['native'] is None:
        assert not e.get('native')
        again = [bjt_translit.reverse(x) for x in solid]
    else:
        again = cell['native']
        assert len(again) == len(solid), e['text'][:80]
    assert re.sub(r'\s', '', ''.join(again)) == re.sub(r'\s', '', P.plain(original)), e['text'][:80]

# 3. Mahāsaṅgīti: ghép lại ra đúng mọi câu, đúng thứ tự
got = squeeze(' '.join(squeeze(''.join(c['parts'])) for p in items['ms'] for c in parsed['ms/%s/%s.html' % (P.pitaka_of(p['key']), p['id'])].cells))
full = ''.join(t for key in P.keys_of('ms') for u in P.ms_order(key) for t in P.load_ms(u).values())
assert re.sub(r'\s', '', got) == re.sub(r'\s', '', full)
assert not set(re.split(r'[\s—]+', got)) - set(re.split(r'[\s—]+', full)), 'có chỗ dính chữ'

# 4. xuống dòng của kệ và dòng kết
def verses(n):
    return P.verse_keys(list(P.load_ms('dn%d' % n).items()))


assert not verses(1) and {'dn32:7.27', 'dn32:7.56', 'dn32:12.167', 'dn32:12.196'} <= verses(32)
assert {'dn30:1.9.24'} <= verses(30) and {'dn19:45.16'} <= verses(19)
assert not any(k.startswith(('dn15:', 'dn16:3.33.')) for n in (15, 16) for k in verses(n))
# bài hết bằng dòng kết; bài cuối phẩm của Trung Bộ thì hết bằng kệ tóm tắt; mn142 còn một dòng nhắc tên bài
last = {t['unit']: t['rows'][-1].kind for p in items['ms'] if p['key'] in ('dn', 'mn') for t in p['texts'] if p['id'] != 'dn16'}
assert {u for u, kind in last.items() if kind != 'ct'} == {'mn%d' % n for n in (10, 20, 30, 40, 60, 70, 80, 90, 110, 120, 130, 142)}, last
assert last['mn142'] == 'p' and {kind for u, kind in last.items() if u not in ('mn142',)} == {'ct', 'vs'}
assert all(r.kind == 'p' for p in items['ms'] if p['id'] == 'mn57' for r in p['rows'] if 'samattaṃ samādinnaṃ' in r.lines[0])
split = [p for p in items['ms'] if (p['key'], p['number']) == ('dn', 16)]
assert [p['id'] for p in split] == ['dn16', 'dn16--2'] and split[1]['rows'][0].lines == ['21. Nāgāpalokita']

# 4b. kệ Trung Bộ: đã soi mắt mọi bài có kệ; số dòng kệ từng bài là chốt để thấy ngay khi nguồn hay cách nhận đổi
def mn_verses(n):
    return P.verse_keys(list(P.load_ms('mn%d' % n).items()))


assert not any(mn_verses(n) for n in (6, 73, 77)), 'văn xuôi có nhịp giống kệ'
assert len(mn_verses(12)) == 4 and len(mn_verses(110)) == 4 and 'mn130:31.5' in mn_verses(130)
assert {'mn92:19.2', 'mn92:23.5'} <= mn_verses(92) and {'mn98:8.1', 'mn98:8.3'} <= mn_verses(98)
found = {n: len(mn_verses(n)) for n in range(1, 153) if mn_verses(n)}
assert (len(found), sum(found.values())) == (38, 1299), (len(found), sum(found.values()))
assert all(k in P.load_ms(k.split(':')[0]) for n in P.NIKAYAS.values() for k in n.get('verse', ())), 'mã câu kệ ghi tay không có trong nguồn'
assert all(any(k.startswith(x) for k in P.load_ms(x.split(':')[0])) for n in P.NIKAYAS.values() for x in n.get('prose', ()))

# 4c. bài bắt đầu giữa trang sách: mục và chú thích chia đúng chỗ; hai nửa trang 154 và 308 nằm ở hai trang web
page_of = {u: p for p in items['bjt'] for u in p['units']}
half = [u for u, (_, start, _) in units.items() if start[1] and P.key_of(u) in ('dn', 'mn')]
assert len(half) == 15 and all(u.startswith('mn-1-') for u in half), half
for u in half:
    rows = next(t for t in page_of[u]['texts'] if t['unit'] == u)['rows']
    assert rows[0].kind == 'ct' and re.fullmatch(r'[\d. ]+', rows[0].lines[0]) and rows[1].kind == 'hd', (u, rows[0].lines)
assert {'n18-%d' % k for k in range(1, 7)} <= set(page_of['mn-1-1-1']['notes']) and not {'n18-7', 'n18-13'} & set(page_of['mn-1-1-1']['notes'])
assert {'n18-%d' % k for k in range(7, 14)} <= set(page_of['mn-1-1-2']['notes']) and 'n18-6' not in page_of['mn-1-1-2']['notes']
assert [k for k in page_of['mn-1-5-1']['notes'] if k.startswith('n672-')] == ['n672-%d' % k for k in range(1, 6)]
assert [k for k in page_of['mn-1-5-2']['notes'] if k.startswith('n672-')] == ['n672-3', 'n672-6']
assert {'n82-1', 'n82-2'} <= set(page_of['mn-1-1-6']['notes']) and page_of['mn-1-1-6'] is page_of['mn-1-1-7']
for number, before, after in ((154, 'mn-1-1-10', 'mn-1-2-1'), (308, 'mn-1-2-10', 'mn-1-3-1')):
    assert page_of[before] is not page_of[after]
    assert page_of[before]['rows'][-1].page == page_of[after]['rows'][0].page == number
    assert page_of[before]['rows'][-1].kind == 'vs' and page_of[after]['rows'][0].kind == 'hd'

# 4d. con trỏ {†} và chú thích †: bấm qua lại được hai chiều
for name, number in (('mn-1-3-6', 410), ('mn-1-4-2', 516)):
    raw = parsed['bjt/sutta/%s.html' % page_of[name]['id']].raw
    assert raw.count('<sup><a href="#n%d-dg" id="r%d-dg">†</a></sup>' % (number, number)) == 1, name
    assert raw.count('id="n%d-dg"><div class="la" lang="pi-Latn"><a href="#r%d-dg">†.</a>' % (number, number)) == 1, name

# 4e. trang nhiều bài của Trường Bộ, Trung Bộ: mỗi bài một tựa, một neo; mục lục, cây, dòng đầu trang trỏ tới từng bài; hai ấn bản nối đúng số bài
for ed, rows in items.items():
    other = P.EDITIONS[ed]['other']
    where = {(p['key'], t['number']): (p['id'], t['unit'] if k else None) for p in items[other] for k, t in enumerate(p['texts']) if p['part'] == 1}
    index, tree = parsed[ed + '/index.html'], json.loads(built[ed + '/tree.json'])
    everything, rows = rows, [p for p in rows if 'tiers' not in p]
    leaves = [x for nikaya in next(x for x in tree if x['k'] == 'sutta')['c'] if nikaya['t'] in ('Trường Bộ', 'Trung Bộ') for group in nikaya['c'] for x in group['c']]
    assert [x['t'] for x in leaves] == [P.part_name(t)[0] for p in rows for t in p['texts']], ed
    for p in rows:
        page = parsed['%s/sutta/%s.html' % (ed, p['id'])]
        assert page.raw.count('class="ut"') == len(p['texts']) - 1 and page.raw.count('class="tx-l ui"') == (len(p['texts']) > 1), p['id']
        twins = [h for h, _ in page.links if h.startswith('../../%s/sutta/' % other)]
        assert twins == ['../../%s/sutta/%s.html%s' % (other, i, '#' + a if a else '') for i, a in (where[p['key'], t['number']] for t in p['texts'])], p['id']
        for k, t in enumerate(p['texts']):
            assert page.ids.count(t['unit']) == 1, (p['id'], t['unit'])
            if p['part'] == 1:
                assert ('sutta/%s.html%s' % (p['id'], '#' + t['unit'] if k else ''), 'a') in index.links, t['unit']
assert sum(len(p['texts']) > 1 for p in items['bjt'] if 'tiers' not in p) == 16 and [p['units'] for p in items['ms'] if 'tiers' not in p and len(p['texts']) > 1] == [['mn110', 'mn111'], ['mn131', 'mn132'], ['mn144', 'mn145']]

# 4f. tên bài 26 mỗi ấn bản một khác, giữ tên riêng của từng bên
assert [next(t['title'] for p in items[ed] if p['key'] == 'mn' for t in p['texts'] if t['number'] == 26) for ed in ('bjt', 'ms')] == ['Ariyapariyesanasutta', 'Pāsarāsisutta']

# 4g. Tương Ưng: đủ bài đúng thứ tự nguồn; các tầng lấy từ tựa của nguồn; mục lục mở được mọi trang, cây mở được mọi bài
sn = [p for p in items['bjt'] if p['key'] == 'sn']
assert [t['unit'] for p in sn for t in p['texts']] == [u['id'] for u in P.load('units-bjt.json')['units'] if P.key_of(u['id']) == 'sn'] and sum(len(p['texts']) for p in sn) == P.NIKAYAS['sn']['last'] == 2190
books = P.grouped(sn, 0)
assert [(name, len(P.grouped(rows, 1))) for name, rows in books] == [('Sagāthavagga', 11), ('Nidānavagga', 9), ('Khandhakavagga', 13), ('Saḷāyatanavagga', 10), ('Mahāvagga', 12)]
for number, (book, rows) in enumerate(books, 1):
    for k, (name, group) in enumerate(P.grouped(rows, 1), 1):
        # số của tương ưng và của phẩm trong tựa khớp mã bài
        assert re.fullmatch(r'%d\. \S+( \S+)?' % k, name) and 'saṃyutta' in name.lower() and all(p['id'].split('-')[1:3] == [str(number), str(k)] for p in group), name
        for p in group:
            codes = p['id'].split('-')[3:-1]
            assert [x.split('.')[0] for x in p['tiers'][2:]] == codes, (p['id'], p['tiers'])
places = {p['id']: p for p in sn}
assert places['sn-3-1-1-1-1']['tiers'] == ('Khandhakavagga', '1. Khandhasaṃyutta', '1. Mūlapaṇṇāsaka', '1. Nakulapituvagga') and places['sn-4-4-1']['tiers'] == ('Saḷāyatanavagga', '4. Jambukhādakasaṃyutta')
assert places['sn-2-4-1-9']['heading'][0] == '1. Kassapavagga (9–13)' and places['sn-2-6-1-1']['heading'][0] == '1. Paṭhamo vaggo'
assert places['sn-4-9-2-1']['texts'][72]['label'] == '1558–1613' and places['sn-4-9-2-1']['texts'][72]['title'] == 'Dīpasuttāni'
for p in sn:
    for t in p['texts']:      # số và tên bài đúng là của hai dòng đầu bài trong nguồn
        numbers = [P.plain(r.lines[0]) for r in t['rows'] if r.kind == 'ct' and P.NUMBER_LINE.fullmatch(P.plain(r.lines[0]).strip())]
        assert len(numbers) == 1 and numbers[0].strip().rstrip('.').endswith(t['label'].replace('–', '-')), (t['unit'], numbers)
        assert re.match(r'\[?[A-ZĀĪŪÑṬḌṆḶ]', t['title']) and not SINHALA.search(t['title']), t['unit']
    raw, many = parsed['bjt/sutta/%s.html' % p['id']].raw, len(p['texts'])
    assert P.part_name(p)[0] == P.part_name(p['texts'][0])[0], p['id']      # trang một bài và danh sách bài ghi cùng một số, kể cả dải số
    assert ('heading' in p) == (many > 1) == ('class="ut cp"' in raw) and len(re.findall('<details class="txs(?: num)? ui"', raw)) == (many >= P.LIST_FROM) and ('class="same ui"' in raw) == any((p['key'], t['unit']) in linked for t in p['texts']), p['id']
    assert ('<details class="txs ui" id="texts" open>' in raw) == (P.LIST_FROM <= many <= P.LIST_OPEN), p['id']
index = parsed['bjt/index.html']
toc = [h for h, _ in index.links if h.startswith('sutta/sn-')]
assert toc == ['sutta/%s.html' % p['id'] for p in sn] and index.raw.count('<details class="sg">') == 55 + 11 + 18 + 5 + 7 and 'sn-' not in parsed['ms/index.html'].raw


def walk(nodes):
    for n in nodes:
        yield n
        yield from walk(n.get('c', []))


nodes = [n for n in walk(json.loads(built['bjt/tree.json'])) if P.key_of(n.get('i') or n.get('p') or '') == 'sn']
assert [n['i'] for n in nodes if 'i' in n] == [p['id'] for p in sn]
assert [(n['p'], n['s']) for n in nodes if 'p' in n] == [(p['id'], t['unit']) for p in sn if len(p['texts']) > 1 for t in p['texts']]
# Mahāsaṅgīti: đủ bài đã nạp, đúng thứ tự; số bài ghi ở mục lục khớp dữ liệu; tầng tựa lấy từ câu khép và câu đầu bài
for key, count in (('sn', 1937), ('an', 2033)):
    mine = [t['unit'] for p in items['ms'] if p['key'] == key and p['part'] == 1 for t in p['texts']]
    assert mine == P.ms_order(key) and len(mine) == count == P.NIKAYAS[key]['last_ms'], (key, len(mine))
    assert set(mine) == set(P.ms_units(key)), key
assert [t for t in dict.fromkeys(p['tiers'][0] for p in items['ms'] if p['key'] == 'sn')] == ['Sagāthāvagga', 'Nidānavagga', 'Khandhavagga', 'Saḷāyatanavagga', 'Mahāvagga']
assert len({p['tiers'][1] for p in items['ms'] if p['key'] == 'sn'}) == 56 and len({p['tiers'][0] for p in items['ms'] if p['key'] == 'an'}) == 11
# Tiểu Bộ ở Mahāsaṅgīti: đủ 2.748 bài theo thứ tự tệp kê, 20 sách đúng thứ tự, mỗi bài đúng một trang (bài dài có thêm trang "--2")
kn = [p for p in items['ms'] if p['key'] == 'kn']
mine = [t['unit'] for p in kn if p['part'] == 1 for t in p['texts']]
assert mine == P.ms_order('kn') and len(mine) == P.NIKAYAS['kn']['last_ms'] == 2748 and set(mine) == set(P.ms_units('kn')), len(mine)
assert list(dict.fromkeys(p['tiers'][0] for p in kn)) == list(P.MS_KN_BOOKS.values()), list(dict.fromkeys(p['tiers'][0] for p in kn))
assert len(kn) == 550 and all(p['tiers'] and p['label'] != None for p in kn)
# tên sách, tên bài lấy từ chính nguồn
names = {t['unit']: (p['tiers'], t['label'], t['title']) for p in kn for t in p['texts']}
assert names['ud1.1'] == (('Udāna',), '1.1', 'Paṭhamabodhisutta') and names['ja1'][2] == 'Apaṇṇakajātaka' and names['dhp1'][0] == ('Dhammapada', 'Yamakavagga') and names['dhp2'][2] == ''
assert names['ps1.0'][2] == 'Mātikā' and names['tha-ap10'][0][0] == 'Therāpadāna' and names['mil5.3.12'][1] == '5.3.12'
# lối nối giữa hai ấn bản ở Tương Ưng, Tăng Chi: một đối một, có ở cả hai trang, đi và về đúng bài
pairs = P.crosswalk(items)
assert len({b for _, b, _ in pairs}) == len(pairs) == len({m for _, _, m in pairs}) >= 800
at = {(ed, t['unit']): (p['id'], k) for ed, rows in items.items() for p in rows if p['key'] in P.MS_TIERED and p['part'] == 1 for k, t in enumerate(p['texts'])}
for key, bjt, ms in pairs:
    for here, unit, there, other in (('bjt', bjt, 'ms', ms), ('ms', ms, 'bjt', bjt)):
        page, k = at[there, other]
        link = '../../%s/sutta/%s.html%s' % (there, page, '#' + other if k else '')
        assert link in {h for h, _ in parsed['%s/sutta/%s.html' % (here, at[here, unit][0])].links}, (key, unit, link)

# 4h. Tăng Chi: 11 chương pháp số, tên các tầng khớp mã bài; bài nguồn không đặt tên thì gọi bằng số in đủ
an = [p for p in items['bjt'] if p['key'] == 'an']
assert [t['unit'] for p in an for t in p['texts']] == [u['id'] for u in P.load('units-bjt.json')['units'] if P.key_of(u['id']) == 'an'] and sum(len(p['texts']) for p in an) == P.NIKAYAS['an']['last'] == 1849
chapters = P.grouped(an, 0)
assert [name for name, _ in chapters] == ['1. Ekaka nipāta', '2. Dukanipāta', '3. Tikanipāta', '4. Catukkanipāta', '5. Pañcakanipāta', '6. Chakkanipāta', '7. Sattakanipāta', '8. Aṭṭhakanipāta', '9. Navakanipāta', '10. Dasakanipāta', '11. Ekādasako nipāto']
assert all(p['id'].split('-')[1] == str(k) for k, (_, rows) in enumerate(chapters, 1) for p in rows)
UNLINED = {'an-5-6-3-1', 'an-5-6-3-2', 'an-6-3-3'} | {'an-5-6-2-%d' % k for k in range(1, 8)}
nameless = [t for p in an for t in p['texts'] if not t['title']]
assert len(nameless) == 674 and all(P.part_name(t)[0] == t['printed'] for t in nameless), len(nameless)
assert not any('[' in name for p in an for name in p['tiers']) and not any(re.search(r'^\[|\]$|\d', t['title']) for p in an for t in p['texts'])
odd = {t['unit']: P.part_name(t)[0] for p in an for t in p['texts'] if t['unit'] in ('an-1-10-21', 'an-2-17-1', 'an-4-3-1-7', 'an-4-8-4', 'an-5-6-2-1', 'an-5-6-2-2', 'an-7-3-1', 'an-8-2-5')}
assert odd == {'an-1-10-21': '1.10.21–30', 'an-2-17-1': '1–50. Akusalapeyyāla', 'an-4-3-1-7': '7. Mūsikāsutta', 'an-4-8-4': '4.8.4–30', 'an-5-6-2-1': '1. Bhattuddesaka sutta', 'an-5-6-2-2': '2–5. Dutiyabhattuddesakādisuttāni', 'an-7-3-1': '1–510. Rāgādipeyyāla suttāni', 'an-8-2-5': '8.2.10.1–27'}, odd
for p in an:
    raw, many = parsed['bjt/sutta/%s.html' % p['id']].raw, len(p['texts'])
    assert ('heading' in p) == ('class="ut cp"' in raw) and (many == 1 or 'heading' in p) and raw.count('<details class="txs ui"') + raw.count('<details class="txs num ui"') == (many >= P.LIST_FROM) and ('class="same ui"' in raw) == any((p['key'], t['unit']) in linked for t in p['texts']), p['id']
    for t in p['texts']:      # số in của bài đúng là số trong nguồn: dòng số, hoặc số đứng đầu đoạn văn khi bài không có dòng số
        lines = [re.findall(r'\d+', P.plain(r.lines[-1])) for r in t['rows'] if r.kind in ('ct', 'hd')]      # hai dòng số thì số của bài ở dòng sau
        assert re.findall(r'\d+', t['printed']) in lines or t['unit'] in UNLINED and any(P.plain(r.lines[0]).startswith(t['printed'].replace('–', '-') + '.') for r in t['rows']), t['unit']
    assert ('class="txs num ui"' in raw) == (many >= P.LIST_FROM and not any(t['title'] for t in p['texts'])), p['id']
assert [p['id'] for p in an if 'heading' in p and len(p['texts']) == 1] == ['an-1-16-5-1', 'an-3-8-1', 'an-6-3-3', 'an-8-2-5']
assert [h for h, _ in index.links if h.startswith('sutta/an-')] == ['sutta/%s.html' % p['id'] for p in an]
nodes = [n for n in walk(json.loads(built['bjt/tree.json'])) if P.key_of(n.get('i') or n.get('p') or '') == 'an']
assert [n['i'] for n in nodes if 'i' in n] == [p['id'] for p in an]
assert [(n['p'], n['s']) for n in nodes if 'p' in n] == [(p['id'], t['unit']) for p in an if len(p['texts']) > 1 for t in p['texts']]

# 4i. Tiểu Bộ: 18 sách, tầng ngoài cùng là tên sách; tên bài lấy từ tựa cấp 1, dù tựa đứng ở đầu hay ở cuối bài; bài không có tựa cấp 1 (Buddhavaṃsa, năm truyện Jātaka chương 22) thì từ tựa cấp 2, và nếu cũng không có thì từ tựa cấp thấp nhất của bài (Nettippakaraṇa, Peṭakopadesa)
kn = [p for p in items['bjt'] if p['key'] == 'kn']
assert [t['unit'] for p in kn for t in p['texts']] == sorted((u['id'] for u in P.load('units-bjt.json')['units'] if P.key_of(u['id']) == 'kn' and P.is_built(u['id'])), key=P.book_order) and sum(len(p['texts']) for p in kn) == P.NIKAYAS['kn']['last'] == 2573
ids = [p['id'].split('-') for p in kn]      # Theragāthā liền một mạch, không bị Therīgāthā chen giữa
assert all([int(x) for x in a[2:]] < [int(x) for x in b[2:]] for a, b in zip(ids, ids[1:]) if a[1] == b[1]) and len([1 for a, b in zip(ids, ids[1:]) if a[1] != b[1]]) == 17
books = [(name, len({p['id'].split('-')[1] for p in rows}), sum(len(p['texts']) for p in rows)) for name, rows in P.grouped(kn, 0)]
assert books == [('Khuddakapāṭha', 1, 9), ('Dhammapada', 1, 26), ('Udāna', 1, 80), ('Itivuttaka', 1, 112), ('Suttanipāta', 1, 72), ('Vimānavatthu', 1, 85), ('Petavatthu', 1, 51), ('Theragāthā', 1, 264), ('Therīgāthā', 1, 73),
                 ('Jātaka', 1, 583), ('Apadāna', 1, 601), ('Buddhavaṃsa', 1, 29), ('Cariyāpiṭaka', 1, 35),
                 ('Mahāniddesa', 1, 210), ('Cullaniddesa', 1, 173), ('Paṭisambhidāmagga', 1, 100), ('Nettippakaraṇa', 1, 46), ('Peṭakopadesa', 1, 24)], books
WHOLE = ['kn-jat-22-%d' % k for k in (1, 2, 3, 5, 7)]      # truyện không chia phần: tên truyện vừa là tầng cuối vừa là tên trang
ENDED = 'kn-jat-22-4-2', 'kn-jat-22-6-6', 'kn-jat-22-8-10', 'kn-jat-22-9-17', 'kn-jat-22-10-12'
TAIL = {'khp': 0, 'dhp': 0, 'ud': 0, 'iti': 0, 'snp': 0, 'vv': 85, 'pv': 51, 'thag': 264, 'thig': 73, 'jat': 537, 'ap': 0, 'bv': 0, 'cp': 0}      # số bài có tựa đứng ở cuối
OWN = P.NIKAYAS['kn']['own']
tail, untitled, unnumbered, renumbered = collections.Counter(), [], [], {}
for p in kn:
    raw, many = parsed['bjt/sutta/%s.html' % p['id']].raw, len(p['texts'])
    assert ('heading' in p) == (many > 1 or p['id'] in WHOLE) == ('class="ut cp"' in raw) and len(re.findall('<details class="txs(?: num)? ui"', raw)) == (many >= P.LIST_FROM) and 'class="same ui"' not in raw, p['id']
    for t in p['texts']:
        book, own = t['unit'].split('-')[1], [k for k, r in enumerate(t['rows']) if r.level == 1]
        if book in OWN:
            continue      # năm sách cuối: tựa có thể đứng giữa bài, xem phần kiểm riêng bên dưới
        untitled += [t['unit']] * (not own)
        at, = own or [k for k, r in enumerate(t['rows']) if r.level == 2]
        body = [k for k, r in enumerate(t['rows']) if r.kind in ('p', 'vs')]
        tail[book] += at > body[0]
        # sau dòng tựa ở cuối bài chỉ còn kệ tóm tắt của phẩm (tassuddānaṃ), hay câu đếm số kệ ở cuối Therīgāthā; phần cuối của truyện dài ở Jātaka chương 22 còn vài đoạn kết sau tựa
        assert at < body[0] or at > body[-1] or t['unit'] in ('kn-thig-16-1', *ENDED) or any('uddān' in P.plain(r.lines[0]) for r in t['rows'][at:body[-1]]), ('tựa đứng giữa bài', t['unit'], [P.plain(r.lines[0])[:60] for r in t['rows'][at:at + 4]])
        # tên là chữ của dòng tựa: chỉ bỏ số, ngoặc, đuôi biến cách và thứ tự bằng chữ
        source = P.plain(' '.join(t['rows'][at].lines)).lower()
        assert t['title'].lower().rstrip('a') in source and not re.search(r'[\[\]\d]|\.$', t['title']), (t['unit'], t['title'])
        # số trùng số cuối của mã bài; hai bài kệ mở và kết của Pārāyanavagga không có số
        if t['label'] == '':
            unnumbered.append(t['unit'])
        elif t['label'] != t['unit'].split('-')[-1]:
            renumbered.setdefault(book, []).append(int(t['label']))
assert tail == TAIL, tail
# không có tựa cấp 1: cả Buddhavaṃsa và năm truyện không chia phần
assert untitled == WHOLE + ['kn-bv-%d' % k for k in range(1, 30)], untitled
# không có số: hai bài kệ của Pārāyanavagga, từng phần của truyện dài, bốn bài mở và kết của Buddhavaṃsa
assert [x for x in unnumbered if not x.startswith('kn-jat-22-')] == ['kn-snp-5-0', 'kn-snp-5-17', 'kn-bv-1', 'kn-bv-2', 'kn-bv-28', 'kn-bv-29'] and all(x.count('-') == 4 for x in unnumbered if x.startswith('kn-jat')), unnumbered
# số in khác số cuối của mã bài: Theraapadāna đánh số liền từ phẩm 2 tới 559 (nguồn ghi 391 hai lần, không có 392), Buddhavaṃsa đếm từ vị Phật thứ nhất, Cariyāpiṭaka đếm liền từ phẩm 3
assert renumbered == {'ap': [*range(1, 392), 391, *range(393, 560)], 'bv': [*range(1, 26)], 'cp': [*range(6, 16)]}, renumbered
# năm sách cuối (Mahāniddesa, Cullaniddesa, Paṭisambhidāmagga, Nettippakaraṇa, Peṭakopadesa): tên bài là chữ của dòng tựa cấp thấp nhất, chỉ bỏ số, ngoặc, dấu $$, đuôi biến cách;
# số của bài lấy ở chính dòng tựa hay dòng số liền trước nó, không lấy số của chương đứng ở chỗ khác
blank, bare_count = collections.Counter(), collections.Counter()
for p in kn:
    for t in p['texts']:
        book = t['unit'].split('-')[1]
        if book not in OWN:
            continue
        low = min(r.level for r in t['rows'] if r.kind == 'hd')
        head, = [r for r in t['rows'] if r.level == low]
        source = squeeze(P.plain(' '.join(head.lines))).lower()
        assert '$' not in t['title'] and not re.search(r'[\[\]]|\.$|^\d', t['title']) and squeeze(t['title']).lower().rstrip('a') in source, (t['unit'], t['title'], source)
        blank[book] += not t['title']
        bare_count[book] += t['label'] == ''
assert {k: v for k, v in blank.items() if v} == {'mn': 210, 'nc': 156, 'nett': 10, 'petk': 15} and {k: v for k, v in bare_count.items() if v} == {'nc': 1, 'ps': 1, 'nett': 1}, (blank, bare_count)
assert [(t['label'], t['printed'], t['title']) for p in kn for t in p['texts'] if t['unit'] in ('kn-mn-1-1', 'kn-mn-16-21', 'kn-nc-0-0', 'kn-nc-0-1', 'kn-nc-17-26', 'kn-nc-18-1-1', 'kn-ps-1-1-0', 'kn-ps-1-1-21', 'kn-ps-1-2-15', 'kn-ps-1-3-1', 'kn-ps-1-5', 'kn-ps-2-1', 'kn-ps-2-3',
                                                                               'kn-nett-0', 'kn-nett-3-1-1', 'kn-nett-3-3', 'kn-nett-3-4-10', 'kn-petk-1', 'kn-petk-7-1', 'kn-petk-7-17', 'kn-petk-8')] == [
    ('1', '1.1', ''), ('21', '16.21', ''), ('', '', 'Vatthugāthā'), ('1', '1', 'Ajitamāṇava pucchā'), ('26', '26', ''), ('1', '1', ''), ('', '', 'Mātikā'), ('20–24', '20–24', 'Ñāṇapañcaka'), ('2-15, 2-16', '2-15, 2-16', 'Bhavadiṭṭhi - vibhavadiṭṭhiyo'),
    ('3-1', '3-1', 'Gaṇanuddeso'), ('5', '5', 'Vimokkhakathā'), ('1', '1', 'Yuganaddhakathā'), ('3', '2.3', 'Bojjhaṅgakathā'), ('', '', 'Saṃgahavāra'), ('1', '3.1.1', 'Desanāhāravibhaṅga'), ('3', '3.3', 'Nayasamuṭṭhāna'), ('10', '3.4.10', ''),
    ('1', '1', 'Paṭhamabhūmi - ariyasaccappakāsanā'), ('1', '7.1', 'Pakiṇṇaka niddesa'), ('17', '7.17', ''), ('8', '8', 'Aṭṭhama bhūmi - suttavebhaṅgiyaṃ')]
# tựa chương của Peṭakopadesa có cặp $$ của nguồn: bỏ dấu, giữ chữ; $$ không thành thẻ nào và không lọt ra trang
assert P.pieces('8. $$aṭṭhama bhūmi$$ - x') == [('t', '8. '), ('d', ''), ('t', 'aṭṭhama bhūmi'), ('d', ''), ('t', ' - x')] and P.inline('1. a $$ - b$$', 1, {}, set()) == '1. a  - b'
assert '$$' not in parsed['bjt/sutta/kn-petk-1.html'].raw and '>1. paṭhamabhūmi  - ariyasaccappakāsanā<' in parsed['bjt/sutta/kn-petk-1.html'].raw
# ba dấu gạch dưới ở cuối dòng đang gạch chân là dấu khép cộng một dấu thừa (kn-nett trang 40); không có gì để khép thì vẫn là chữ của nguồn
assert P.pieces('a. __devatāputta – atthavagga___') == [('t', 'a. '), ('u', ''), ('t', 'devatāputta – atthavagga'), ('u', ''), ('t', '_')] and P.pieces('x ___') == [('t', 'x ___')]
# chỉ thứ tự ở cuối tựa mới bỏ; tựa nhiều từ kết bằng chữ thường có đuôi "maṃ" giữ nguyên
assert [P.TITLE_END.sub('', x) for x in ('gūtha dutiyaṃ', 'ubbarī terasamaṃ', 'dānakaṇḍaṃ niṭṭhitaṃ.', 'saddhammaṃ', 'loka dhammaṃ', 'pubba kammaṃ', 'gandhabba nāmaṃ', 'deva vimānaṃ')] == ['gūtha', 'ubbarī', 'dānakaṇḍaṃ', 'saddhammaṃ', 'loka dhammaṃ', 'pubba kammaṃ', 'gandhabba nāmaṃ', 'deva vimānaṃ']
names = {t['unit']: P.part_name(t)[0] for p in kn for t in p['texts']}
assert [names[x] for x in ('kn-khp-2', 'kn-dhp-15', 'kn-snp-5-0', 'kn-snp-5-17', 'kn-vv-3-5', 'kn-pv-1-2', 'kn-thag-1-1-1', 'kn-thig-16-1',
                          'kn-jat-1-1-1', 'kn-jat-2-6-10', 'kn-jat-15-2', 'kn-jat-22-2', 'kn-jat-22-4-1', 'kn-jat-22-9-5', 'kn-ap-1-1-2', 'kn-ap-1-41-9', 'kn-ap-2-1-2', 'kn-bv-3', 'kn-bv-29', 'kn-cp-4-1')] == [
    '2. Dasasikkhāpada', '15. Sukhavagga', 'Vatthugāthā', 'Pārāyanānugītigāthā', '5. Guttila vimāna', '2. Sūkaramukhapetavatthu', '1. Subhūtittheragāthā', '1. Sumedhātherīgāthā',
    '1. Apaṇṇakajātaka', '10. Kandagaḷakajātaka', '2. Cittasambhūtajātaka', '2. Mahājanakajātaka', 'Nirayakaṇḍa', '(Dvādasanipāte) meṇḍakapañha', '2. Pacceka buddhāpadāna', '409. Jatukaṇṇittherāpadāna', '2. Mekhalādāyikāpadāna', '1. Dīpaṅkara buddhavaṃsa', 'Dhātubhājanīya kathā', '6. Temiya paṇḍita cariya'], names
heads = {p['id']: p['heading'][0] for p in kn if 'heading' in p}
assert [heads.get(x) for x in ('kn-jat-14-8', 'kn-jat-22-2', 'kn-jat-22-10-10', 'kn-jat-22-10-3', 'kn-bv-3', 'kn-bv-22', 'kn-ap-2-1-1')] == ['14. Pakiṇṇakanipāta (8–13)', '2. Mahājanakajātaka', '10. Mahāvessantarajātaka (Sakkapabba – Mahārājapabba)', None, 'Buddhavaṃsa (1–6)', 'Buddhavaṃsa (20 – Dhātubhājanīya kathā)', '1. Sumedhāvagga']
# dấu dẫn nằm trong chính lời chú thích 3 trang 110 của kn-jat: hiện dấu, không thành liên kết
assert 'machasaṃ. <sup>*</sup>. “aṭṭhakathā' in parsed['bjt/sutta/kn-jat-2-8-1.html'].raw
# cùng cách ở kn-mn-6 trang 192, chú thích a: con số 1 nằm trong chính lời chú thích, hiện dấu, không thành liên kết (chú thích 1 của trang là chú thích khác, có dấu dẫn riêng trong lời kinh)
assert '(tattha “duṭṭhullaṃ<sup>1</sup> odakantikaṃ' in parsed['bjt/sutta/kn-mn-7-1.html'].raw
# ba dấu gạch dưới ở chú thích 4 trang 76 của kn-dhp là chữ của nguồn, không phải dấu gạch chân; dấu dẫn bằng chữ a, b ở trang 36 bấm được
assert 'C ___ 24' in parsed['bjt/sutta/kn-dhp-15.html'].raw and P.pieces('C ___ 24') == [('t', 'C ___ 24')] and P.pieces('__a__') == [('u', ''), ('t', 'a'), ('u', '')]
assert all(any('href="#n36-%s"' % x in page.raw and 'id="n36-%s"' % x in page.raw for name, page in parsed.items() if name.startswith('bjt/sutta/kn-dhp-')) for x in 'ab')
assert '>Theragāthā · Paṭhamo vaggo <' in parsed['bjt/sutta/kn-pv-4-2.html'].raw and '</span> Petavatthu · 4. Mahāvagga (2–16)<' in parsed['bjt/sutta/kn-thag-1-1-1.html'].raw
assert 'n146-2' in next(p for p in kn if p['id'] == 'kn-pv-4-2')['unmarked']
assert [h for h, _ in index.links if h.startswith('sutta/kn-')] == ['sutta/%s.html' % p['id'] for p in kn]
nodes = [n for n in walk(json.loads(built['bjt/tree.json'])) if P.key_of(n.get('i') or n.get('p') or '') == 'kn']
assert [n['i'] for n in nodes if 'i' in n] == [p['id'] for p in kn]
assert [(n['p'], n['s']) for n in nodes if 'p' in n] == [(p['id'], t['unit']) for p in kn if len(p['texts']) > 1 for t in p['texts']]
# trang sách có chú thích không dấu dẫn: Tương Ưng 18, Tăng Chi 10 (trên 9 trang web), Tiểu Bộ 14 (trên 14 trang web)
loose = {(units[p['id']][0], r.page) for p in items['bjt'] for r in p['unmarked'].values()}
assert collections.Counter(P.key_of(f) for f, _ in loose) == {'sn': 18, 'an': 10, 'kn': 14} and collections.Counter(p['key'] for p in items['bjt'] if p['unmarked']) == {'sn': 20, 'an': 9, 'kn': 14}, loose

# 5. neo không trùng, liên kết và neo đích có thật, trang không cho máy tìm kiếm lập chỉ mục, không gọi gì ngoài trang
strays = {}      # dấu Sinhala lạc chỗ trong nguồn: đúng năm dấu Sư đã chốt giữ nguyên (ba ở bộ đầu, hai ở Tiểu Bộ đợt 3: bjt-114, bjt-115)
for name, page in parsed.items():
    assert len(page.ids) == len(set(page.ids)), ('neo trùng', name)
    assert '<meta name="robots" content="noindex, nofollow">' in page.raw and page.raw.count('<h1') == 1, name
    # Puggalakathā là một bài liền mạch, Sư chốt 25/12/2026 giữ một trang
    # mục lục BJT liệt kê đủ Tam Tạng, 8.355 bài (nén còn khoảng 27 KB khi tải)
    assert len(page.raw.encode('utf-8')) <= {'bjt/abhidhamma/ap-kvu-1-1.html': 270, 'bjt/index.html': 280, 'ms/index.html': 310}.get(name, 250) * 1024, ('trang quá mức cho phép', name)
    assert page.raw.count('class="lv"') == page.raw.count('class="le"'), name
    text = re.sub(r' data-native="[^"]*"', '', page.raw)
    signs = re.findall(r'<span class="stray" lang="pi-Sinh">(.)</span>([^<]*)<span class="stray ui"><button', text)
    if signs:
        strays[name] = signs
    assert ('id="i-stray"' in text) == bool(signs), name
    text = re.sub(r'<span class="stray" lang="pi-Sinh">[\u0dcf\u0dd9\u0dd4]</span>', '', text)
    assert not SINHALA.search(text) and not re.search('[\u1000-\u109f]', text), ('trang chỉ được lưu chữ La-tinh', name)
    for href, tag in page.links:
        assert not re.match('https?:|//', href), (name, href)
        path, _, anchor = href.partition('#')
        path = path.split('?')[0]
        target = posixpath.normpath(posixpath.join('/pali', posixpath.dirname(name), path)) if path and not path.startswith('/') else path
        if target:
            assert os.path.isfile(SITE + target), (name, href)
        if anchor:
            if path and not target.startswith('/pali/'):      # tới đúng hàng của trang bản dịch Việt (vinaya_links.py)
                with open(SITE + target, encoding='utf-8') as f:
                    assert 'id="%s"' % anchor in f.read(), (name, href)
                continue
            other = parsed[posixpath.relpath(target, '/pali')] if path else page
            assert anchor in other.ids, (name, href)

assert strays == {'bjt/sutta/%s.html' % page_of['mn-2-5-1']['id']: [('\u0dd9', 'mathileyyakā')] * 2, 'bjt/sutta/%s.html' % page_of['mn-3-3-10']['id']: [('\u0dd9', 'rādakā')], 'bjt/sutta/%s.html' % page_of['sn-3-1-1-1-1']['id']: [('\u0dd4', 'su')],
                'bjt/sutta/kn-mn-12-1.html': [('\u0dd9', 'ttha')], 'bjt/sutta/kn-ps-1-1-12.html': [('\u0dcf', 'ti')],
                'bjt/vinaya/vp-prj-3-6.html': [('\u0dcf', 'ti.')]}, strays      # vp-prj-3-6: bjt-073, trang sách 394

# 5b. khung cho trang của một phẩm gồm nhiều bài rất ngắn, thử trên dữ liệu giả lập đủ các cỡ
def sample(count, sheet_marks=()):
    """Một tệp BJT giả lập: count bài ngắn, mỗi trang sách ba bài; phẩm đứng giữa trang sách nên trang đầu và trang cuối còn chữ của phẩm khác."""
    entries = [('centered', 'phẩm trước')]
    for n in range(1, count + 1):
        entries += [('centered', '%d.' % n), ('heading', 'bài%dsuttaṃ' % n), ('paragraph', 'evaṃ me sutaṃ')]
    entries.append(('centered', 'phẩm sau'))
    entries[3] = ('paragraph', 'bahu\u0dd4su{‡} evaṃ{1}')
    size, sheets = 9, []
    for i in range(0, len(entries), size):
        sheets.append({'pageNum': 10 + i // size, 'entries': [{'type': k, 'text': x} for k, x in entries[i:i + size]], 'footnotes': []})
    sheets[0]['footnotes'] = [{'type': 'footnote', 'text': x} for x in ('‡. catutthamhi', '1. evaṃ – syā', '*. không dấu dẫn')]
    where = lambda i: (10 + i // size, i % size)
    return {'pages': sheets}, {'sn-9-%d' % n: ('sn-9', where(1 + 3 * (n - 1)), where(1 + 3 * n)) for n in range(1, count + 1)}


def short_page(count, **more):
    data, where = sample(count)
    real, P.load = P.load, lambda path: data if path == 'bjt/sn-9.json' else real(path)
    try:
        ids, notes, texts = list(where), {}, []
        for n, ident in enumerate(ids, 1):
            label = '1558–1613' if n == count else str(n)
            texts.append({'unit': ident, 'number': n, 'label': label, 'title': 'Bài%dsutta' % n, 'part': 1, 'rows': P.bjt_rows(where, {'id': ids[0]}, ident, notes)})
        page = dict({'id': ids[0], 'units': ids, 'key': 'mn', 'number': 1, 'title': texts[0]['title'], 'part': 1, 'heading': ('1. Phẩm thử', '1. Sample vagga'),
                     'texts': texts, 'rows': [r for t in texts for r in t['rows']], 'notes': notes, 'unmarked': P.unmarked_notes(where, ids)}, **more)
        return page, P.page_html('bjt', page, None, page, {})
    finally:
        P.load = real


for count in (2, 12, 13, 77):
    page, raw = short_page(count)
    made = Page(raw)
    assert len(made.ids) == len(set(made.ids)) and all(h[1:] in made.ids for h, _ in made.links if h.startswith('#')), count
    assert raw.count('class="lv"') == raw.count('class="le"') and raw.count('<h1') == 1 and '<title>1. Phẩm thử · BJT' in raw
    # danh sách là <details> của HTML: không cần JavaScript; trên 12 bài thì thu gọn, từ 4 tới 12 bài thì mở sẵn, dưới 4 bài thì một dòng
    found = re.findall('<details class="txs ui" id="texts"( open)?><summary>(.*?)</summary>', raw)
    assert [x[0] for x in found] == {2: [], 12: [' open']}.get(count, ['']) and ('class="tx-l ui"' in raw) == (count < 4), count
    if found:
        assert 'Trang này có %d bài</span>' % count in found[0][1] and 'This page has %d texts</span>' % count in found[0][1]
        assert re.findall('<li><a href="#([^"]+)"><b>([^<]+)</b>', raw) == [(t['unit'], t['label']) for t in page['texts']]
    # mỗi bài một khung có neo, không thêm tựa thứ hai; bộ chưa có ở ấn bản kia thì không bày nút Ấn bản khác
    assert re.findall('<section class="ut cp" id="([^"]+)">', raw) == [t['unit'] for t in page['texts']]
    assert '<h2 lang' not in raw and 'class="same ui"' not in raw and 'id="i-ed"' not in raw
    assert '<a href="sn-9-1.html"><span class="lv">1. Phẩm thử</span><span class="le" lang="en">1. Sample vagga</span> <span aria-hidden' in raw
    # ‡ bấm qua lại được hai chiều; dấu lạc có nút (i); chú thích không có dấu dẫn đứng cuối, dưới nhãn riêng, không có lối quay lại
    assert '<sup><a href="#n10-ddg" id="r10-ddg">‡</a></sup>' in raw and '<a href="#r10-ddg">‡.</a>' in raw
    assert '<span class="stray" lang="pi-Sinh">\u0dd4</span>su' in raw and 'id="i-stray"' in raw
    assert list(page['notes']) == ['n10-ddg', 'n10-1'] and list(page['unmarked']) == ['n10-s']
    tail = raw[raw.index('class="fnu ui"'):]
    assert raw.index('id="n10-1"') < raw.index('class="fnu ui"') and raw.count('không dấu dẫn') == tail.count('*. không dấu dẫn') == 1 and 'href="#r' not in tail
    lines = search_index.Rows('bjt')
    lines.feed(raw)
    assert [x for x, _ in lines.parts] == page['units'] and len(lines.rows) == len(page['rows']), 'chỉ mục tìm chia sai bài'
page, raw = short_page(12, unmarked={})
assert 'fnu' not in raw

# 5c. tên nước đi liền nút (i) trong một ô không ngắt dòng
for name, page in parsed.items():
    ed = P.EDITIONS[name.split('/')[0]]
    assert re.search(r'<p class="src ui">.*?<span class="nw"><span class="lv">%s</span><span class="le" lang="en">%s</span> <button class="ibtn"' % ed['land'], page.raw), name

# 6. Trang chủ: nút "Mở mục lục" của hai ấn bản mở đúng mục lục; Tạng chưa có dữ liệu thì không có nút
for lang, query in (('vi', ''), ('en', '?lang=en')):
    home = P.read(os.path.join(SITE, lang, 'index.html'))
    contents = ['bjt/index.html' + query, 'ms/index.html' + query]
    assert re.findall(r'href="\.\./pali/([^"]*)"', ''.join(re.findall(r'<div class="pk">(.*?)</div>', home))) == contents, lang
    # các liên kết Pāli khác (khung "Đọc theo Tạng", bốn ô) cũng chỉ mở hai mục lục ấy; test_home_build.py kiểm chỗ mở
    assert {x.split('#')[0] for x in re.findall(r'href="\.\./pali/([^"]*)"', home)} == set(contents), lang
    assert not SINHALA.search(home)
    for href in re.findall(r'<a href="([^"#?]+)', home[home.index('<main'):]):
        assert href.startswith('https://') or os.path.isfile(os.path.join(SITE, lang, href)), (lang, href)
print('ĐẠT: %d trang đọc, %d mục và chú thích BJT, %d bài Mahāsaṅgīti khớp từng chữ' % (sum(map(len, items.values())), len(cells), sum(P.NIKAYAS[k].get('last_ms', P.NIKAYAS[k]['last']) for k in P.keys_of('ms'))))
