# Kiểm riêng trang Tạng Thắng Pháp BJT ở /pali/bjt/abhidhamma/, đủ bảy bộ (Dhammasaṅgaṇī, Vibhaṅga, Dhātukathā, Puggalapaññatti, Kathāvatthu, Yamaka, Paṭṭhāna):
# đủ 361 trang, 916 bài, không bài nào lấy dòng kết làm tên, số chỉ hiện khi nguồn in cho chính bài, cây thư mục, mục lục, chỉ mục tìm.
import collections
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
BOOKS = ('dhs', 'vbh', 'dhk', 'pug', 'kvu', 'yam', 'pat')
COUNTS = {'dhs': 160, 'vbh': 89, 'dhk': 15, 'pug': 20, 'kvu': 217, 'yam': 205, 'pat': 210}
built = {p['id']: P.read(os.path.join(P.OUT, 'bjt/abhidhamma/%s.html' % p['id'])) for p in ap}

# 1. đủ 361 trang, 916 bài, mỗi bài đúng một lần, đúng thứ tự truyền thống của sách (Sư chốt 25/12/2026), không tính tệp kê xếp kvu thứ ba
assert P.NIKAYAS['ap']['books'] == BOOKS and P.NIKAYAS['ap']['last'] == 916 and set(P.NIKAYAS['ap']['books']) <= {u.split('-')[1] for u in units if P.key_of(u) == 'ap'}
assert len(ap) == 361 and len(built) == 361
# ap-pat-1-9 cắt giữa bài thành hai trang: bài tính một lần, hai trang cùng tên
ordered = [t['unit'] for p in ap for t in p['texts'] if t['part'] == 1]
assert [p['id'] for p in ap if p['part'] > 1] == ['ap-pat-1-9--2'] and collections.Counter(u.split('-')[1] for u in ordered) == COUNTS
assert ordered == [u for u in units if P.key_of(u) == 'ap'] and len(set(ordered)) == 916
assert list(dict.fromkeys(u.split('-')[1] for u in ordered)) == list(BOOKS)
assert all(P.pitaka_of(p['key']) == 'abhidhamma' for p in ap)

# 2. dấu trình bày: $$ không lọt ra chữ hiện, chữ nguồn giữ nguyên
for ident, text in built.items():
    assert '$$' not in text and '<hr/>' not in text and '&lt;hr/&gt;' not in text and '------------' not in text, ident
assert P.plain('$$mātikā$$') == 'mātikā' and 'mātikā' in built['ap-dhs-1-1']

# 3. tên bài: mọi bài có tên hoặc số; không bài nào lấy dòng kết ("… niṭṭhitaṃ") hay câu kết làm tên; ba bài TK1 nêu (25/12/2026) đúng tên
by = {t['unit']: t for p in ap for t in p['texts'] if t['part'] == 1}
assert all(t['title'] or t['printed'] for t in by.values())
assert not [u for u, t in by.items() if P.CLOSED_LINE.search(t['title'].lower())], [u for u, t in by.items() if P.CLOSED_LINE.search(t['title'].lower())]
assert by['ap-dhs-2-1-1']['title'] == 'Kāmāvacara aṭṭhamahācittāni' and by['ap-vbh-6-13']['title'] == 'Kusalavipākamūlakaṃ' and by['ap-vbh-6-14']['title'] == 'Akusalavipākamūlakaṃ'
assert (by['ap-vbh-18-5']['title'], by['ap-vbh-18-5']['printed']) == ('', '5') and by['ap-dhs-1-1']['title'] == 'Tikamātakā'
assert not any(re.search(r'[()\[\]]|\.$', t['title']) for t in by.values()), [t['title'] for t in by.values() if re.search(r'[()\[\]]|\.$', t['title'])]
assert not any(t['title'].endswith((':', ' ')) or re.match(r'\d', t['title']) for t in by.values())
names = {u: (t['printed'], t['title']) for u, t in by.items()}
assert names['ap-kvu-1-1'] == ('1.1', 'Puggalakathā') and names['ap-kvu-22-5'] == ('22.5–7', 'Tissopi kathā') and names['ap-kvu-23-5'] == ('23.5', 'Aparinipphanna kathā')
assert names['ap-yam-1-1'] == ('1', 'Paññatti uddesavāra') and names['ap-yam-7-1'] == ('', 'Uppattiṭṭhānavāra') and names['ap-yam-10-1-4'] == ('', 'Anulomaṃ')
# tựa thiếu dấu chấm sau số ("11 rūpī dukaṃ.") và tựa mang dải số ("32-37. oghagocchakaṃ")
assert names['ap-pat-2-11'] == ('11', 'Rūpī dukaṃ') and names['ap-pat-2-32'] == ('32–37', 'Oghagocchakaṃ') and names['ap-pat-2-33'] == ('38–43', 'Yogagocchakaṃ')
assert names['ap-pat-1-9'] == ('6', 'Vitakkattikaṃ') and names['ap-pat-24'] == ('24', 'Paccanīyānuloma dukaduka paṭṭhāna')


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
assert tiers['ap-kvu-23-1'] == ('Kathāvatthuppakaraṇa', 'Tevīsatimo vaggo') and tiers['ap-yam-7-1'] == ('Yamakappakaraṇa', '7. Anusayayamakaṃ')
assert tiers['ap-yam-8-2-3-1'] == ('Yamakappakaraṇa', '8. Cittayamakaṃ', '2. Niddesavāra', 'Puggaladhammavāra') and tiers['ap-yam-10-4-4'][-1] == '4. Pariññāvāra'
assert tiers['ap-pat-1-4-12'] == ('Paṭṭhānappakaraṇa', '1. Tikapaṭṭhāna', '1. Kusalattikaṃ') and tiers['ap-pat-1-5'] == ('Paṭṭhānappakaraṇa', '1. Tikapaṭṭhāna') and tiers['ap-pat-5'] == ('Paṭṭhānappakaraṇa',)

# 5. cây thư mục: Tạng Thắng Pháp đứng sau Tạng Kinh, khoá k trùng tên thư mục; mỗi trang một lá
tree = json.loads(P.read(os.path.join(P.OUT, 'bjt/tree.json')))
assert [n['k'] for n in tree] == ['vinaya', 'sutta', 'abhidhamma'] and tree[2]['t'] == 'Tạng Thắng Pháp' and tree[2]['e'] == 'Abhidhamma Piṭaka'
leaves = []


def walk(nodes):
    for n in nodes:
        leaves.extend(x for x in (n.get('i'), n.get('p') and n['p'] + '#' + n['s']) if x)
        walk(n.get('c', []))


walk(tree[2]['c'])
assert [x for x in leaves if '#' not in x] == [p['id'] for p in ap] and all(x.startswith('ap-') for x in leaves)
# Mahāsaṅgīti đã có Tạng Thắng Pháp riêng (278 trang ở ms/abhidhamma/, mã ds…patthana); kiểm ở test_pali_build_pages.py
assert 'Tạng Thắng Pháp' in P.read(os.path.join(P.OUT, 'ms/tree.json')) and len(os.listdir(os.path.join(P.OUT, 'ms/abhidhamma'))) == 278

# 6. mục lục: phần Tạng Thắng Pháp đứng sau Tạng Kinh, liên kết tới trang; trang đọc nêu Tạng một lần, không lặp tên; vẫn noindex; mỗi trang không quá 250 KB
index = P.read(os.path.join(P.OUT, 'bjt/index.html'))
assert index.index('id="sutta"') < index.index('id="abhidhamma"') and 'href="abhidhamma/ap-dhs-1-1.html"' in index and all('href="abhidhamma/%s.html"' % p['id'] in index for p in ap)
assert '<p class="kick ui"><span class="lv">Tạng Thắng Pháp · Dhammasaṅgaṇippakaraṇa' in built['ap-dhs-1-1'] and 'Tạng Thắng Pháp · Tạng Thắng Pháp' not in built['ap-dhs-1-1']
assert all('<meta name="robots" content="noindex, nofollow">' in text for text in built.values())
# Puggalakathā (ap-kvu-1-1) là một bài liền mạch, Sư chốt 25/12/2026 giữ một trang dù quá mức chung
assert [i for i, t in built.items() if len(t.encode('utf-8')) >= 250 * 1024] == ['ap-kvu-1-1'] and len(built['ap-kvu-1-1'].encode('utf-8')) < 270 * 1024

# số in thành dải thì khoảng số ở đầu trang ghi hai đầu của cả khoảng
assert next(p['heading'][0] for p in ap if p['id'] == 'ap-pat-2-29') == '2. Dukapaṭṭhāna (29–43)'
# chữ lạ của nguồn giữ nguyên trên trang: dấu a lẫn vào lời kinh ở ba chỗ đã ghi sổ báo nguồn, không tự sửa thành dấu chú thích
for ident, words in (('ap-kvu-1-6', 'vadāmī”tia'), ('ap-kvu-3-3', 'vimuccati”tia'), ('ap-kvu-10-6', 'ārakā”tia')):
    assert words in built[ident], ident

# 7. chỉ mục tìm: bjt/ap chia tệp con, mỗi tệp dưới 4 MiB, mã bài đúng, không có chữ Sinhala, vạch ngăn hay $$
texts = search_index.load(P.ROOT, 'bjt/ap')
assert {i.split('#')[0] for i in texts} == {'bjt/' + p['id'] for p in ap} and search_index.index_file('bjt/ap') == 'site/pali/bjt/search/ap.json'
assert search_index.pages_dir('bjt/ap') == 'site/pali/bjt/abhidhamma' and 'ms/ap' in search_index.PARTS
assert search_index.part_files(P.ROOT, 'bjt/ap') and all(os.path.getsize(os.path.join(P.ROOT, f)) < 4 * 2 ** 20 for f in search_index.part_files(P.ROOT, 'bjt/ap'))
assert not [r for rows in texts.values() for r in rows if re.search('[\u0d80-\u0dff]|------------|<hr|\\$\\$', r[2])]
print('ĐẠT: %d trang Tạng Thắng Pháp BJT, %d bài, chỉ mục %d đoạn' % (len(ap), 916, sum(len(r) for r in texts.values())))
