# Kiểm phần BJT đã nạp, không cần kho nguồn: dựng ngược ra đúng chữ Sinhala gốc, đủ bài, khớp tệp kê, bjt-sync theo dõi đủ.
import copy
import json
import os
import sys
import tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_load_bjt as B

ok = True


def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)


def entry(text, **more):
    return dict({'type': 'paragraph', 'text': text}, **more)


# Đi và về từng ký tự; chỗ nào không về được đúng thì phải kèm chữ gốc.
plain = B.to_latin(entry('**සුප්පියො**’පි ඛො{1}', level=1))
check('chữ thường không kèm chữ gốc', plain == {'type': 'paragraph', 'text': '**suppiyo**’pi kho{1}', 'level': 1})
for text, latin in (('{a} බුද්ධො', '{a} buddho'), ('බෞසස', 'bausasa'), ('PTS-n', 'PTS-n'), ('ක්\u200dය', 'kya')):
    e = B.to_latin(entry(text))
    check('phải kèm chữ gốc: ' + latin, e['text'] == latin and e.get('native') == text)
    check('về đúng chữ gốc: ' + latin, B.to_native(e) == entry(text))

manifest, bad = B.check()
for b in bad:
    check(b, False)
plan = B.load_json(B.UNITS)
for prefix, count, title in (('dn-', 34, 'Trường Bộ'), ('mn-', 152, 'Trung Bộ'), ('sn-', 2190, 'Tương Ưng Bộ'), ('an-', 1849, 'Tăng Chi Bộ'),
                             # Tiểu Bộ đợt 1
                             ('kn-khp-', 9, 'Khuddakapāṭha'), ('kn-dhp-', 26, 'Dhammapada'), ('kn-ud-', 80, 'Udāna'), ('kn-iti-', 112, 'Itivuttaka'), ('kn-snp-', 72, 'Suttanipāta'),
                             ('kn-vv-', 85, 'Vimānavatthu'), ('kn-pv-', 51, 'Petavatthu'), ('kn-thag-', 264, 'Theragāthā'), ('kn-thig-', 73, 'Therīgāthā'),
                             # Tiểu Bộ đợt 2
                             ('kn-jat-', 583, 'Jātaka'), ('kn-ap-', 601, 'Apadāna'), ('kn-bv-', 29, 'Buddhavaṃsa'), ('kn-cp-', 35, 'Cariyāpiṭaka'),
                             # Tiểu Bộ đợt 3
                             ('kn-mn-', 210, 'Mahāniddesa'), ('kn-nc-', 173, 'Cūḷaniddesa'), ('kn-ps-', 100, 'Paṭisambhidāmagga'), ('kn-nett-', 46, 'Nettippakaraṇa'), ('kn-petk-', 24, 'Peṭakopadesa'),
                             ('kn-', 2573, 'Tiểu Bộ'),
                             # Tạng Luật đợt 1
                             ('vp-mv-', 10, 'Mahāvagga'), ('vp-cv-', 85, 'Cullavagga'), ('vp-pv-', 198, 'Parivāra'),
                             # Tạng Luật đợt 2
                             ('vp-prj-', 53, 'Pārājika'), ('vp-pct-1-', 171, 'Pācittiya tỳ khưu'), ('vp-pct-2-', 124, 'Pācittiya tỳ khưu ni'),
                             ('vp-', 641, 'Tạng Luật'),
                             # Tạng Thắng Pháp đợt 1
                             ('ap-dhs-', 160, 'Dhammasaṅgaṇī'), ('ap-vbh-', 89, 'Vibhaṅga'), ('ap-kvu-', 217, 'Kathāvatthu'), ('ap-dhk-', 15, 'Dhātukathā'), ('ap-pug-', 20, 'Puggalapaññatti'),
                             # Tạng Thắng Pháp đợt 2
                             ('ap-yam-', 205, 'Yamaka'), ('ap-pat-', 210, 'Paṭṭhāna'),
                             ('ap-', 916, 'Tạng Thắng Pháp')):
    suttas = [u for u in plan['units'] if u['id'].startswith(prefix)]
    check('đủ %d bài %s, đều nằm trong tệp đã nạp' % (count, title), len(suttas) == count and all(u['start'][0] in manifest['files'] for u in suttas))
check('đủ 190 tệp Tam Tạng BJT, đúng các tệp trong tệp kê', len(manifest['files']) == 190 and set(manifest['files']) == set(plan['source_sha256']))
for name in manifest['files']:
    doc = B.load_json(os.path.join(B.OUT, name + '.json'))
    nums = [p['pageNum'] for p in doc['pages']]
    check('số trang tăng dần, không trùng: ' + name, nums == sorted(set(nums)))
    # Chữ Sinhala duy nhất được còn trong bản La-tinh là dấu nguyên âm nguồn đặt lạc (TRANSLITERATION.md mục 1), và mục ấy phải kèm chữ gốc.
    for p in doc['pages']:
        for e in (e for s in B.SIDES for e in p[s]):
            left = [c for c in e['text'] if B.V2.V1.is_sinhala(c)]
            if left:
                check('chữ La-tinh còn lẫn chữ Sinhala: %s trang %d' % (name, p['pageNum']), 'native' in e and left == [c for _, c in B.V2.orphan_signs(e['native'])])
    check('không nạp bản dịch tiếng Sinhala: ' + name, all(set(p) - set(B.PAGE_EXTRA) == {'pageNum', *B.SIDES} for p in doc['pages']))

# Tệp mở đầu giữa trang sách: con số sequenceStart của nguồn phải còn nguyên. Trường lạ khác vẫn phải dừng.
starts = {n: [k for k, p in enumerate(B.load_json(os.path.join(B.OUT, n + '.json'))['pages']) if 'sequenceStart' in p] for n in manifest['files']}
check('sequenceStart chỉ ở trang đầu tệp', all(s in ([], [0]) for s in starts.values()) and any(starts.values()))
page = {'pageNum': 154, 'sequenceStart': 8, 'entries': [entry('x')], 'footnotes': []}
kept = B.native_pages({'pages': [{'pageNum': 154, 'pali': {'sequenceStart': 8, 'entries': [entry('x')]}}]})
check('giữ sequenceStart, và có tính vào mã băm', kept == B.rebuild(kept) == [page] and B.pali_sha256(kept) != B.pali_sha256([{k: v for k, v in page.items() if k != 'sequenceStart'}]))
for odd in ({'la': 1}, {'sequenceStart': '8'}):
    try:
        B.native_pages({'pages': [{'pageNum': 1, 'pali': dict(odd, entries=[])}]})
        check('phải dừng khi gặp trường lạ: %s' % odd, False)
    except SystemExit:
        pass

# keyOffset: con số của nguồn ở tiêu đề gộp nhiều bài phải còn nguyên; không phải số nguyên thì dừng.
heading = entry('උක්කොටනාදිසුත්තානි', type='heading', keyOffset=7, level=1)
check('giữ keyOffset', B.to_native(B.to_latin(heading)) == heading)
offsets = [(n, e['type']) for n in manifest['files'] for p in B.load_json(os.path.join(B.OUT, n + '.json'))['pages'] for e in p['entries'] if 'keyOffset' in e]
check('keyOffset chỉ ở tiêu đề', offsets and all(t == 'heading' for _, t in offsets))
for odd in ('7', True, None):
    try:
        B.native_pages({'pages': [{'pageNum': 1, 'pali': {'entries': [dict(heading, keyOffset=odd)]}}]})
        check('phải dừng khi keyOffset không phải số nguyên: %r' % odd, False)
    except SystemExit:
        pass

# Các dấu nguyên âm nguồn đặt lạc, đủ và đúng chỗ. Nguồn sửa thì bjt-sync mở PR nháp, lúc ấy sửa danh sách này (sổ gốc: bjt-114, 115, 108, 109, 113, 073).
strays = [(n, p['pageNum'], s, k, len(B.V2.orphan_signs(e['native']))) for n in sorted(manifest['files'])
          for p in B.load_json(os.path.join(B.OUT, n + '.json'))['pages'] for s in B.SIDES for k, e in enumerate(p[s]) if 'native' in e and B.V2.orphan_signs(e['native'])]
check('dấu lạc đúng như đã ghi sổ: %s' % strays, strays == [('kn-mn-6', 412, 'entries', 1, 1), ('kn-ps-1-1-17', 148, 'entries', 3, 1), ('mn-2-5', 588, 'entries', 0, 2), ('mn-3-3', 394, 'footnotes', 2, 1), ('sn-3', 10, 'footnotes', 0, 1), ('vp-prj-3-4', 394, 'entries', 0, 1)])

# Chú thích nguồn chỉ ghi "missing": giữ nguyên, đủ và đúng chỗ (sổ gốc: bjt-110, 111, 112). Nguồn điền lại thì sửa danh sách này.
missing = [(n, p['pageNum'], k) for n in sorted(manifest['files']) for p in B.load_json(os.path.join(B.OUT, n + '.json'))['pages']
           for k, e in enumerate(p['footnotes']) if 'missing' in e['text']]
check('chú thích "missing" đúng như đã ghi sổ: %s' % missing, missing == [('an-6', 118, 2), ('an-7-2', 394, 0), ('mn-3-4', 526, 3)])

# changed: chỉ báo khi cột Pāli đổi, không báo khi nguồn sửa bản dịch tiếng Sinhala.
with tempfile.TemporaryDirectory() as tmp:
    os.makedirs(os.path.join(tmp, B.TEXT_DIR))
    docs = {}
    for name in B.read_scope():
        data = B.load_json(os.path.join(B.OUT, name + '.json'))
        docs[name] = {'filename': name, 'bookId': data['book_id'],
                      'pages': [{'pageNum': p['pageNum'], 'pali': {k: v for k, v in p.items() if k != 'pageNum'}, 'sinh': {}} for p in B.rebuild(data['pages'])]}

    def put(name, doc):
        with open(os.path.join(tmp, B.TEXT_DIR, name + '.json'), 'w', encoding='utf-8') as f:
            json.dump(doc, f, ensure_ascii=False)
    for name, doc in docs.items():
        put(name, doc)
    check('nguồn không đổi thì không báo', B.changed(tmp) == [])
    name = B.read_scope()[0]
    doc = copy.deepcopy(docs[name])
    doc['pages'][0]['sinh'] = {'entries': [entry('x')]}
    put(name, doc)
    check('chỉ đổi bản dịch tiếng Sinhala thì không báo', B.changed(tmp) == [])
    doc['pages'][0]['pali']['entries'][0]['text'] += '.'
    put(name, doc)
    check('đổi một dấu ở cột Pāli thì báo đúng tệp', B.changed(tmp) == [name])

with open(os.path.join(B.ROOT, '.github', 'workflows', 'bjt-sync.yml'), encoding='utf-8') as f:
    flow = f.read()
check('bjt-sync đọc danh sách tệp của /pali/', 'data/pali/bjt/SCOPE.txt' in flow and 'pali_load_bjt.py changed' in flow)
# Commit và ngày hiện hành nằm ở MANIFEST (bjt-sync tự cập nhật), nên không bắt ghi lại ở LICENSE-NOTE.
with open(os.path.join(B.OUT, 'LICENSE-NOTE.md'), encoding='utf-8') as f:
    note = f.read()
for need in ('CC BY-ND 4.0', B.REPO, 'tipitaka.lk', 'pitaka.lk', 'MANIFEST.json'):
    check('LICENSE-NOTE phải ghi: ' + need, need in note)
if not ok:
    sys.exit(1)
print('ĐẠT (%d tệp)' % len(manifest['files']))
