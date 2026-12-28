# Kiểm riêng trang Tạng Luật BJT ở /pali/bjt/vinaya/ (nhẹ hơn test_pali_build_pages.py, chạy trước để thấy lỗi nhanh):
# đủ 641 bài, bài cắt giữa chừng (Mahāvagga chương 1) khớp từng mục, vạch ngăn và $$ không lọt ra chữ hiện, tựa cuối bài của Parivāra, cây thư mục, chỉ mục tìm.
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_build_pages as P
import search_index

items = P.pages('bjt')
vinaya = [p for p in items if p['key'] == 'vp']
units = P.bjt_units()
built = {p['id']: P.read(os.path.join(P.OUT, 'bjt/vinaya/%s.html' % p['id'])) for p in vinaya}

# 1. đủ 163 trang, 641 bài, đúng một lần, đúng thứ tự sách (prj, pct, mv, cv, pv); trang cắt giữa bài là hai trang cùng một bài
assert len(vinaya) == 163 and sum(len(p['texts']) for p in vinaya) == 641 + 1      # bài vp-mv-1 nằm ở hai trang
assert [t['unit'] for p in vinaya if p['part'] == 1 for t in p['texts']] == [u for u in units if P.key_of(u) == 'vp']
assert P.NIKAYAS['vp']['books'] == ('prj', 'pct', 'mv', 'cv', 'pv')
assert [u.split('-')[1] for u in dict.fromkeys(t['unit'] for p in vinaya for t in p['texts'])] == sorted((u.split('-')[1] for u in units if P.key_of(u) == 'vp'), key=P.NIKAYAS['vp']['books'].index)
assert all(P.pitaka_of(p['key']) == 'vinaya' for p in vinaya)

# 2. Mahāvagga chương 1: hai trang web, mỗi mục nguồn đúng một lần, nửa đầu và nửa sau nối liền ở mục thứ 6 của trang sách 126
cut = {p['id']: p for p in vinaya if p['units'] == ['vp-mv-1']}
assert sorted(cut) == ['vp-mv-1', 'vp-mv-1--2'] and [cut[i]['part'] for i in sorted(cut)] == [1, 2]
whole = [e['text'] for _, es, _ in P.bjt_sheets(units, 'vp-mv-1') for e in es if e['text'].strip()]
half = [e['text'] for i in sorted(cut) for _, es, _ in P.bjt_sheets(units, 'vp-mv-1', P.part_of(cut[i], 'vp-mv-1')) for e in es if e['text'].strip()]
assert half == whole and P.part_of(cut['vp-mv-1--2'], 'vp-mv-1')[0] == (126, 6) and P.part_of(cut['vp-mv-1'], 'vp-mv-1') == ((2, 0), (126, 6))
assert cut['vp-mv-1']['rows'][-1].page == 126 == cut['vp-mv-1--2']['rows'][0].page
assert P.part_name(cut['vp-mv-1--2']) == ('Mahākkhandhakaṃ (tiếp)', 'Mahākkhandhakaṃ (continued)') and P.part_name(cut['vp-mv-1']) == ('Mahākkhandhakaṃ', 'Mahākkhandhakaṃ')
assert 'bodhikathā' in built['vp-mv-1'] and 'bodhikathā' not in built['vp-mv-1--2'] and 'tena kho pana samayena aññataro māṇavako' in built['vp-mv-1--2'] and 'tena kho pana samayena aññataro māṇavako' not in built['vp-mv-1']

# 3. dấu trình bày và vạch ngăn: không lọt ra chữ hiện; chữ nguồn giữ nguyên (chỉ bỏ phần trình bày)
for ident, text in built.items():
    assert '$$' not in text and '&lt;hr/&gt;' not in text and '<hr/>' not in text and '------------' not in text, ident
rules = [(n, s['pageNum']) for n in ('vp-prj-2-3', 'vp-prj-3-4') for s in P.load('bjt/%s.json' % n)['pages'] for e in s['entries'] if e['text'] in P.RULES]
assert rules == [('vp-prj-2-3', 204), ('vp-prj-2-3', 224), ('vp-prj-3-4', 388)], rules
assert P.plain('$$sudinnabhāṇavāro$$') == 'sudinnabhāṇavāro' and 'sudinnabhāṇavāro' in built['vp-prj-2-1-1']

# 4. tựa và tầng: mọi bài có tên hoặc số; tựa cuối bài của Parivāra (47 bài) thành tên bài; tựa giữa bài (vinītavatthu) không thành tên bài
by = {t['unit']: t for p in vinaya for t in p['texts']}
assert all(t['title'] or t['printed'] for t in by.values())
# số chỉ hiện khi nguồn in cho chính bài ấy (TK1 phản biện #159): không sinh từ mã bài, không mượn số của kaṇḍa; số hiện ra phải có trong một dòng của chính bài
def source_numbers(t):
    seen = [re.sub(r'\. +', '.', P.plain(' '.join(r.lines)).strip()).rstrip('.') for r in t['rows'] if r.kind in ('ct', 'hd')]
    return {re.match(r'[\d.\-]+', x).group().rstrip('.') for x in seen if re.match(r'\d', x)}
assert all(t['printed'].replace('–', '-') in source_numbers(t) for t in by.values() if t['printed']), [u for u, t in by.items() if t['printed'] and t['printed'].replace('–', '-') not in source_numbers(t)][:5]
# chiều ngược: nguồn in số cho chính bài (đứng trước tựa bài hoặc ngay sau tựa, trước đoạn văn đầu, không kể tầng trên) thì phải hiện
def own_number_rows(t):
    items = [(r.kind, r.level, ' '.join(r.lines)) for r in t['rows']]
    title, ups, _ = P.vinaya_parse(items)
    first = next((i for i, x in enumerate(items) if x[0] not in ('hd', 'ct')), len(items))
    lo = max(ups, default=-1) + 1
    return [i for i in range(lo, first) if items[i][0] == 'ct' and P.NUMBER_LINE.fullmatch(P.plain(items[i][2]).strip()) and (title is None or title >= first or i < title or i > title)]
lost = [u for u, t in by.items() if own_number_rows(t) and not t['printed']]
assert not lost, lost[:5]
# Sekhiya (75 điều, sách Pācittiya 8.1.1 … 8.7.15): số in khớp mã bài và thứ tự tên (paṭhama, dutiya, tatiya …); câu mở chương không chặn số của điều đầu (8.1.1) và của Pāṭidesanīya (7.1)
ORDINALS = ['paṭhama', 'dutiya', 'tatiya', 'catuttha', 'pañcama', 'chaṭṭha', 'sattama', 'aṭṭhama', 'navama', 'dasama', 'ekādasama', 'dvādasama', 'terasama', 'cuddasama', 'paṇṇarasama']
sekhiya = [(u, t) for u, t in by.items() if u.startswith('vp-pct-1-3-')]
assert len(sekhiya) == 75
for u, t in sekhiya:
    vagga, n = u.split('-')[-2:]
    assert t['printed'] == '8.%s.%s' % (vagga, n) and t['label'] == n, (u, t['printed'], t['label'])
    assert t['title'].replace(' ', '').lower() == (ORDINALS[int(n) - 1] + 'sikkhāpada'), (u, t['title'])
assert by['vp-pct-1-3-1-2']['printed'] == '8.1.2' and by['vp-pct-1-3-1-5']['printed'] == '8.1.5' and by['vp-pct-1-3-1-1']['printed'] == '8.1.1'
assert (by['vp-pct-1-2-1']['printed'], by['vp-pct-1-2-1']['title']) == ('7.1', 'Paṭhama pāṭidesanīya sikkhāpada')
four = [by['vp-prj-2-%s' % k] for k in ('1-1', '1-2', '2-1', '3-1', '4-1')]
assert [(t['title'], t['printed']) for t in four] == [('Sudinnabhāṇavāra', ''), ('Makkaṭīvatthu', ''), ('Dutiyapārājikaṃ', ''), ('Tatiyapārājikaṃ', '2.3'), ('Catutthapārājikaṃ', '2.4')], [(t['title'], t['printed']) for t in four]
assert P.part_name(by['vp-prj-2-2-1']) == ('Dutiyapārājikaṃ', 'Dutiyapārājikaṃ') and P.part_name(by['vp-prj-2-3-1'])[0] == '3. Tatiyapārājikaṃ'
print('số in:', sum(1 for t in by.values() if t['printed']), 'bài có số;', sum(1 for t in by.values() if not t['printed']), 'bài không số')
tail = [t for u, t in by.items() if u.startswith('vp-pv-') and t['rows'] and t['rows'][-1].kind == 'hd' and t['rows'][-1].level == 1]
assert len(tail) >= 47 and all(t['title'] for t in tail), len(tail)
assert by['vp-pv-1-1-5-2']['title'] == 'Bhūtagāmavagga' and by['vp-pv-1-1-7-1']['title'] == 'Parimaṇḍalavagga' and by['vp-pv-1-1-7-1']['printed'] == '7.1'
assert by['vp-prj-1']['title'] == 'Verañjakaṇḍa' and by['vp-prj-3-2-1']['title'] == 'Kāyasaṃsaggasikkhāpada' and by['vp-mv-2']['title'] == 'Uposathakkhandhakaṃ'
tiers = {p['id']: p['tiers'] for p in vinaya}
assert tiers['vp-prj-2-1-1'] == ('Pārājikapāḷi', 'Pārājikakaṇḍa', 'Paṭhamapārājikaṃ')
assert tiers['vp-pv-5'] == ('Parivārapāḷi',) and tiers['vp-pv-6-1'] == ('Parivārapāḷi', 'Ekuttarikaṃ'), (tiers['vp-pv-5'], tiers['vp-pv-6-1'])
assert [tiers[i][0] for i in ('vp-prj-1', 'vp-pct-1-1-1-1', 'vp-mv-1', 'vp-cv-1-1', 'vp-pv-2-1-1')] == ['Pārājikapāḷi', 'Pācittiyapāḷi', 'Mahāvaggapāḷi', 'Cullavaggapāḷi', 'Parivārapāḷi']

# 5. cây thư mục: Tạng Luật đứng trước Tạng Kinh, rồi Tạng Thắng Pháp, khoá k trùng tên thư mục trang; mọi trang Luật có đúng một lá trỏ tới
tree = json.loads(P.read(os.path.join(P.OUT, 'bjt/tree.json')))
assert [(n['k'], n['t']) for n in tree] == [('vinaya', 'Tạng Luật'), ('sutta', 'Tạng Kinh'), ('abhidhamma', 'Tạng Thắng Pháp')]
leaves = []


def walk(nodes):
    for n in nodes:
        leaves.extend(x for x in (n.get('i'), n.get('p') and n['p'] + '#' + n['s']) if x)
        walk(n.get('c', []))


walk(tree[0]['c'])
assert [x for x in leaves if '#' not in x] == [p['id'] for p in vinaya] and all(x.startswith('vp-') for x in leaves)
# Mahāsaṅgīti đã có Tạng Luật riêng (160 trang ở ms/vinaya/, mã pli-tv-…); kiểm ở test_pali_build_pages.py
assert 'Tạng Luật' in P.read(os.path.join(P.OUT, 'ms/tree.json')) and len(os.listdir(os.path.join(P.OUT, 'ms/vinaya'))) == 160

# 6. mục lục: phần Tạng Luật đứng trước Tạng Kinh, có liên kết tới trang; trang đọc nêu Tạng một lần, không lặp tên; vẫn noindex
index = P.read(os.path.join(P.OUT, 'bjt/index.html'))
assert index.index('id="vinaya"') < index.index('id="sutta"') and 'href="vinaya/vp-prj-1.html"' in index and 'href="vinaya/vp-mv-1--2.html"' in index
assert '<p class="kick ui"><span class="lv">Tạng Luật · Pārājikapāḷi' in built['vp-prj-1'] and 'Tạng Luật · Tạng Luật' not in built['vp-prj-1']
assert all('<meta name="robots" content="noindex, nofollow">' in text for text in built.values())

# 7. chỉ mục tìm: cả Tạng Luật nằm ở bjt/vp, mã bài đúng, không có chữ Sinhala, vạch ngăn hay $$
texts = search_index.load(P.ROOT, 'bjt/vp')
assert {i.split('#')[0] for i in texts} == {'bjt/' + p['id'] for p in vinaya} and search_index.index_file('bjt/vp') == 'site/pali/bjt/search/vp.json'
assert search_index.pages_dir('bjt/vp') == 'site/pali/bjt/vinaya' and 'ms/vp' in search_index.PARTS
assert not [r for rows in texts.values() for r in rows if re.search('[\u0d80-\u0dff]|------------|<hr|\\$\\$', r[2])]
print('ĐẠT: %d trang Tạng Luật BJT, %d bài, bài cắt giữa chừng khớp từng mục' % (len(vinaya), 641))
