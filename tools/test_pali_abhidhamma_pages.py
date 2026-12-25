# Kiểm riêng trang Tạng Thắng Pháp BJT ở /pali/bjt/abhidhamma/, đợt 1 (Dhammasaṅgaṇī, Vibhaṅga, Dhātukathā, Puggalapaññatti):
# đủ 94 trang, 284 bài, không bài nào lấy dòng kết làm tên, số chỉ hiện khi nguồn in cho chính bài, cây thư mục, mục lục, chỉ mục tìm.
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_build_pages as P
import search_index

items = P.pages('bjt')
ap = [p for p in items if p['key'] == 'ap']
units = P.bjt_units()
BOOKS = ('dhs', 'vbh', 'dhk', 'pug')
built = {p['id']: P.read(os.path.join(P.OUT, 'bjt/abhidhamma/%s.html' % p['id'])) for p in ap}

# 1. đủ 94 trang, 284 bài, mỗi bài đúng một lần, đúng thứ tự truyền thống của sách (Sư chốt 25/12/2026), không tính tệp kê xếp kvu thứ ba
assert P.NIKAYAS['ap']['books'] == BOOKS and P.NIKAYAS['ap']['last'] == 284 and set(P.NIKAYAS['ap']['books']) <= {u.split('-')[1] for u in units if P.key_of(u) == 'ap'}
assert len(ap) == 94 and sum(len(p['texts']) for p in ap) == 284
ordered = [t['unit'] for p in ap for t in p['texts']]
assert ordered == [u for u in units if P.key_of(u) == 'ap'] and len(set(ordered)) == 284
assert list(dict.fromkeys(u.split('-')[1] for u in ordered)) == list(BOOKS)
assert all(P.pitaka_of(p['key']) == 'abhidhamma' for p in ap) and all(not P.is_built(u) for u in ('ap-yam-1', 'ap-kvu-1-1', 'ap-pat-1-1'))

# 2. dấu trình bày: $$ không lọt ra chữ hiện, chữ nguồn giữ nguyên
for ident, text in built.items():
    assert '$$' not in text and '<hr/>' not in text and '&lt;hr/&gt;' not in text and '------------' not in text, ident
assert P.plain('$$mātikā$$') == 'mātikā' and 'mātikā' in built['ap-dhs-1-1']

# 3. tên bài: mọi bài có tên hoặc số; không bài nào lấy dòng kết ("… niṭṭhitaṃ") hay câu kết làm tên; ba bài TK1 nêu (25/12/2026) đúng tên
by = {t['unit']: t for p in ap for t in p['texts']}
assert all(t['title'] or t['printed'] for t in by.values())
assert not [u for u, t in by.items() if P.CLOSED_LINE.search(t['title'].lower())], [u for u, t in by.items() if P.CLOSED_LINE.search(t['title'].lower())]
assert by['ap-dhs-2-1-1']['title'] == 'Kāmāvacara aṭṭhamahācittāni' and by['ap-vbh-6-13']['title'] == 'Kusalavipākamūlakaṃ' and by['ap-vbh-6-14']['title'] == 'Akusalavipākamūlakaṃ'
assert (by['ap-vbh-18-5']['title'], by['ap-vbh-18-5']['printed']) == ('', '5') and by['ap-dhs-1-1']['title'] == 'Tikamātakā'
assert not any(re.search(r'[()\[\]]|\.$', t['title']) for t in by.values()), [t['title'] for t in by.values() if re.search(r'[()\[\]]|\.$', t['title'])]


# số chỉ hiện khi nguồn in cho chính bài ấy: không sinh từ mã bài, số đoạn của đoạn văn không là số của bài
def source_numbers(t):
    seen = [re.sub(r'\. +', '.', P.plain(' '.join(r.lines)).strip()).rstrip('.') for r in t['rows'] if r.kind in ('ct', 'hd')]
    return {re.match(r'[\d.\-]+', x).group().rstrip('.') for x in seen if re.match(r'\d', x)}


assert all(t['printed'].replace('–', '-') in source_numbers(t) for t in by.values() if t['printed']), [u for u, t in by.items() if t['printed'] and t['printed'].replace('–', '-') not in source_numbers(t)][:5]
assert by['ap-dhk-3']['printed'] == '2' and by['ap-pug-2-4']['printed'] == '4' and by['ap-dhs-2-4-1']['printed'] == ''
print('số in:', sum(1 for t in by.values() if t['printed']), 'bài có số;', sum(1 for t in by.values() if not t['printed']), 'bài không số')

# 4. tầng: sách là tầng trên cùng, kaṇḍa của Dhammasaṅgaṇī và vibhaṅga của Vibhaṅga nằm dưới sách
tiers = {p['id']: p['tiers'] for p in ap}
assert tiers['ap-dhs-1-1'][0] == 'Dhammasaṅgaṇippakaraṇa' and tiers['ap-dhs-3-2-1'] == ('Dhammasaṅgaṇippakaraṇa', '2. Rūpakaṇḍa', 'Mātikā')
assert tiers['ap-vbh-1-1'] == ('Vibhaṅgappakaraṇa', '1. Khandhavibhaṅga') and tiers['ap-dhk-2'] == ('Dhātukathāppakaraṇa',) and tiers['ap-pug-2-1'] == ('Puggalapaññattippakaraṇa', 'Niddesavāra')

# 5. cây thư mục: Tạng Thắng Pháp đứng sau Tạng Kinh, khoá k trùng tên thư mục; mỗi trang một lá, không lá cho sách chưa dựng
tree = json.loads(P.read(os.path.join(P.OUT, 'bjt/tree.json')))
assert [n['k'] for n in tree] == ['vinaya', 'sutta', 'abhidhamma'] and tree[2]['t'] == 'Tạng Thắng Pháp' and tree[2]['e'] == 'Abhidhamma Piṭaka'
leaves = []


def walk(nodes):
    for n in nodes:
        leaves.extend(x for x in (n.get('i'), n.get('p') and n['p'] + '#' + n['s']) if x)
        walk(n.get('c', []))


walk(tree[2]['c'])
assert [x for x in leaves if '#' not in x] == [p['id'] for p in ap] and all(x.startswith('ap-') for x in leaves)
assert 'Tạng Thắng Pháp' not in P.read(os.path.join(P.OUT, 'ms/tree.json')) and not os.path.exists(os.path.join(P.OUT, 'ms/abhidhamma'))

# 6. mục lục: phần Tạng Thắng Pháp đứng sau Tạng Kinh, liên kết tới trang; trang đọc nêu Tạng một lần, không lặp tên; vẫn noindex; mỗi trang không quá 250 KB
index = P.read(os.path.join(P.OUT, 'bjt/index.html'))
assert index.index('id="sutta"') < index.index('id="abhidhamma"') and 'href="abhidhamma/ap-dhs-1-1.html"' in index and 'href="abhidhamma/ap-pug-2-1.html"' in index
assert not re.search(r'href="abhidhamma/ap-(?:yam|kvu|pat)', index)
assert '<p class="kick ui"><span class="lv">Tạng Thắng Pháp · Dhammasaṅgaṇippakaraṇa' in built['ap-dhs-1-1'] and 'Tạng Thắng Pháp · Tạng Thắng Pháp' not in built['ap-dhs-1-1']
assert all('<meta name="robots" content="noindex, nofollow">' in text for text in built.values())
assert max(len(t.encode('utf-8')) for t in built.values()) < 250 * 1024

# 7. chỉ mục tìm: cả đợt 1 nằm ở bjt/ap, một tệp dưới 4 MiB, mã bài đúng, không có chữ Sinhala, vạch ngăn hay $$
texts = search_index.load(P.ROOT, 'bjt/ap')
assert {i.split('#')[0] for i in texts} == {'bjt/' + p['id'] for p in ap} and search_index.index_file('bjt/ap') == 'site/pali/bjt/search/ap.json'
assert search_index.pages_dir('bjt/ap') == 'site/pali/bjt/abhidhamma' and 'ms/ap' not in search_index.PARTS and not search_index.part_files(P.ROOT, 'bjt/ap')
assert os.path.getsize(os.path.join(P.ROOT, search_index.index_file('bjt/ap'))) < 4 * 2 ** 20
assert not [r for rows in texts.values() for r in rows if re.search('[\u0d80-\u0dff]|------------|<hr|\\$\\$', r[2])]
print('ĐẠT: %d trang Tạng Thắng Pháp BJT, %d bài, chỉ mục %d đoạn' % (len(ap), 284, sum(len(r) for r in texts.values())))
