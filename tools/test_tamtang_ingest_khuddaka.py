# Kiểm bộ nạp Tiểu Bộ: chữ trong JSON trùng từng ký tự với tệp gốc (đọc lại bằng cách khác, không dùng bộ đọc của công cụ), đúng số bài, số kệ, dòng kệ, chú thích.
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import glob
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_khuddaka as K


def squeeze(text):
    return re.sub(r'\s+', '', text)


def strip_tags(raw):
    return squeeze(html.unescape(re.sub(r'<[^>]+>', '', raw))).replace('\u00d0', 'Đ').replace('\u00f0', 'đ')


on_disk = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(K.OUT, '*.json'))}
built = set()
for book, spec in K.BOOKS.items():
    docs, dropped = K.build_book(book)
    built |= {d['id'] for d in docs}
    for d in docs:
        with open(os.path.join(K.OUT, d['id'] + '.json'), encoding='utf-8') as f:
            assert f.read() == K.dump(d), 'dữ liệu trên đĩa khác công cụ nạp: ' + d['id']
        assert d['status'] == 'draft' and d['translation']['verbatim'] is True
        assert [u['n'] for u in d['units']] == list(range(1, len(d['units']) + 1))
        for u in d['units']:
            assert ('lines' in u) == (u['kind'] == 'verse') and u['vi'] == ' '.join(u.get('lines', [u['vi']])), (d['id'], u['n'])
            for n in u.get('footnotes', []):
                assert '[%d]' % n in u['vi'], (d['id'], u['n'], n)
    # so với bản chưa sửa: chỉ khác đúng những chỗ đã ghi trong tech-fixes-khuddaka.json và pdf-text.json
    plain = K.build_book(book, [], [])[0]
    for d, p in zip(docs, plain):
        listed = [t for t in K.TECH if t['id'] == d['id']]
        done = [f for f in d['translation']['fixes'] if f['kind'] != 'missing_space']
        assert [(f['find'], f['replace']) for f in done] == [(t['find'], t['replace']) for t in listed], d['id']
        for f in d['translation']['fixes']:
            assert f['before'] != f['after'] and (f['kind'] != 'missing_space' or squeeze(f['before']) == squeeze(f['after']))
        # khối PDF không có thì bỏ, kệ HTML bỏ sót thì thêm: phần còn lại vẫn phải trùng từng khối với tệp gốc
        changes = [c for c in K.pdf_text.CHANGES if c['id'] == d['id']]
        gone = {c['unit']: c['remove'] for c in changes if 'remove' in c}
        assert all(next(u['vi'] for u in p['units'] if u['n'] == n) == vi for n, vi in gone.items()), d['id']
        more = [vi for c in changes if 'insert' in c for vi in c['insert']]
        notes = [f for c in changes if 'insert' in c for f in c['footnotes']]
        old = {'units': [u for u in p['units'] if u['n'] not in gone], 'footnotes': p['footnotes']}
        now = {'units': [u for u in d['units'] if u['vi'] not in more], 'footnotes': [f for f in d['footnotes'] if f['n'] not in [x['n'] for x in notes]]}
        assert [u['vi'] for u in d['units'] if u['vi'] in more] == more and [(f['n'], f['vi']) for f in d['footnotes'][len(now['footnotes']):]] == [(f['n'], f['vi']) for f in notes], d['id']
        for key in ('units', 'footnotes'):
            assert len(now[key]) == len(old[key]), (d['id'], key)
            for a, b in zip(now[key], old[key]):
                name = b['n'] if key == 'units' else 'ct%d' % b['n']
                text = b['vi']
                for t in listed:
                    if t['unit'] == name:
                        text = text.replace(t['find'], t['replace'])
                for c in K.pdf_text.CHANGES:
                    if 'find' in c and (c['id'], c['unit']) == (d['id'], name):
                        text = text.replace(c['find'], c['replace'])
                assert a['vi'] == text, (d['id'], name)
    # đọc lại tệp gốc bằng biểu thức chính quy: thân bài từ tiêu đề đầu tới gạch ngang, rồi tới phần chú thích
    body = notes = ''
    for rel in spec['files']:
        with open(os.path.join(K.RAW, rel), 'rb') as f:
            raw = f.read().decode('cp1252')
        raw = raw[re.search(r'<h[123]\b' if spec.get('head') == 'h4' else r'<h[12]\b', raw).start():]
        text, rest = re.split(r'<hr\b', raw, maxsplit=1)
        body += strip_tags(text)
        notes += strip_tags('<hr' + rest[:rest.index('</td>')])
    assert squeeze(''.join(u['vi'] for d in plain for u in d['units'])) == body, book + ': chữ thân bài khác tệp gốc'
    kept = ''.join('[%d]' % f['n'] + squeeze(f['vi']) for d in plain for f in d['footnotes'])
    stray = ''.join('[%d]' % n + squeeze(text) for _, n, text in K.stray_notes(book))
    # dấu ngăn cuối trang của nguồn nằm sau chú thích, không phải lời
    assert kept + stray == notes.replace('--ooOoo--', ''), book + ': chú thích khác tệp gốc'

assert {t['id'] for t in K.TECH} <= built, 'chỗ sửa ghi cho bài không có'
assert on_disk == built, 'tệp thừa hoặc thiếu trong khuddaka/: %s' % sorted(on_disk ^ built)

# Chỗ Sư quyết giữ nguyên văn thì còn nguyên
lists = json.load(open(os.path.join(K.DATA, 'tech-fixes-khuddaka.json'), encoding='utf-8'))
for k in lists['kept'] + lists['open']:
    with open(os.path.join(K.OUT, k['id'] + '.json'), encoding='utf-8') as f:
        assert k['text'] in next(u['vi'] for u in json.load(f)['units'] if u['n'] == k['unit']), k['id']

# Dấu ngoặc đã trả về nguyên văn PDF (Sư quyết 24/12/2026): 49 chỗ, không chỗ nào còn được máy sửa
# và 27 chỗ khác chờ ngài Indacanda xác nhận (Sư quyết 24/12/2026, 18:56)
returned, unconfirmed = lists['returned']['items'], lists['returned_unconfirmed']['items']
assert len(returned) == 49 and all(t['kind'] != 'quotation_mark' for t in K.TECH)
assert len(unconfirmed) == 27 and not [t for t in unconfirmed if t in K.TECH]
for k in returned + unconfirmed:
    with open(os.path.join(K.OUT, k['id'] + '.json'), encoding='utf-8') as f:
        doc = json.load(f)
    note = str(k['unit']).startswith('ct')
    text = next(u['vi'] for u in doc['footnotes' if note else 'units'] if u['n'] == (int(k['unit'][2:]) if note else k['unit']))
    assert text.count(k['find']) == 1, (k['id'], k['unit'])
    # kn-ud-5-2: tên Ānanda còn đứng ở chỗ khác trong cùng đoạn
    assert k['id'] == 'kn-ud-5-2' or k['find'] in k['replace'] or k['replace'] not in text or k['replace'] in k['find'], (k['id'], k['unit'])

# Tiểu Tụng: 9 bài, số kệ liên tục, số dòng kệ theo sách
khp = {d['id']: d for d in K.build_book('kn-khp')[0]}
assert list(khp) == ['kn-khp-%d' % i for i in range(1, 10)]
assert [d['translation']['source_anchor'] for d in khp.values()] == ['%02d' % i for i in range(1, 10)]


def verses(i):
    return [u for u in khp['kn-khp-%d' % i]['units'] if u['kind'] == 'verse']


def numbers(i):
    return [u['para_no'] for u in khp['kn-khp-%d' % i]['units'] if 'para_no' in u]


assert [len(v['lines']) for v in verses(1)] == [3, 3, 3]
assert not verses(4) and sum(u['kind'] == 'body' for u in khp['kn-khp-4']['units']) == 10      # mười câu hỏi, mỗi câu một hàng
assert numbers(5) == list(range(1, 13)) and numbers(6) == list(range(1, 16)) and numbers(9) == list(range(1, 11))
assert len(verses(6)) == 14 and [len(v['lines']) for v in verses(9)] == [4] * 10
assert [f['n'] for d in khp.values() for f in d['footnotes']] == list(range(1, 10))

# Pháp Cú: 26 phẩm, đủ 423 kệ, số trong phẩm liên tục và khớp bảng tóm lược cuối sách
dhp = K.build_book('kn-dhp')[0]
assert [d['id'] for d in dhp] == ['kn-dhp-%d' % i for i in range(1, 27)]
rows = [[u for u in d['units'] if 'verse_no' in u] for d in dhp]
assert [u['verse_no'] for r in rows for u in r] == list(range(1, 424))
assert all([u['para_no'] for u in r] == list(range(1, len(r) + 1)) for r in rows)
assert [len(r) for r in rows] == [20, 12, 11, 16, 16, 14, 10, 16, 13, 17, 11, 10, 12, 18, 12, 12, 14, 21, 17, 17, 16, 14, 14, 26, 23, 41]
assert all(('para_no' in u) == ('verse_no' in u) for d in dhp for u in d['units']), 'số ở phần tóm lược không phải số kệ'
assert all('verse_no' in u for d in dhp for u in d['units'] if u['kind'] == 'verse')

# Phật Tự Thuyết: 8 phẩm, mỗi phẩm 10 bài; mỗi bài mở bằng tiêu đề của mình, số đoạn liên tục
ud = K.build_book('kn-ud')[0]
assert [d['id'] for d in ud] == ['kn-ud-%d-%d' % (i, k) for i in range(1, 9) for k in range(1, 11)]
assert [d['translation']['source_anchor'] for d in ud] == ['%02d' % i for i in range(1, 9) for _ in range(10)]
for d in ud:
    heads = [u['vi'] for u in d['units'] if u['kind'] == 'heading']
    assert d['title_vi'] in heads and sum(bool(K.TITLE.match(h)) for h in heads) == 1, d['id']
    found = [u['para_no'] for u in d['units'] if 'para_no' in u]
    assert found == list(range(1, len(found) + 1)), (d['id'], found)
assert [d['id'] for d in ud if any(u['vi'].startswith('PHẨM ') for u in d['units'])] == ['kn-ud-%d-1' % i for i in range(1, 9)]

# Phật Thuyết Như Vậy: 112 bài, số [n] đầu bài đủ và liên tục, không bài nào còn chữ Ð sai mã
iti = K.build_book('kn-iti')[0]
sizes = {(1, 1): 10, (1, 2): 10, (1, 3): 7, (2, 1): 10, (2, 2): 12, (3, 1): 10, (3, 2): 10, (3, 3): 10, (3, 4): 10, (3, 5): 10, (4, 1): 13}
assert [d['id'] for d in iti] == ['kn-iti-%d-%d-%d' % (a, b, k) for (a, b), n in sizes.items() for k in range(1, n + 1)]
assert [d.get('text_no') for d in iti] == list(range(1, 113)), [d.get('text_no') for d in iti]
for d in iti:
    heads = [u['vi'] for u in d['units'] if u['kind'] == 'heading']
    assert d['title_vi'] in heads and sum(bool(K.TITLE.match(h)) for h in heads) == 1, d['id']
    found = [u['para_no'] for u in d['units'] if 'para_no' in u]
    assert found == list(range(1, len(found) + 1)), (d['id'], found)
assert [d['id'] for d in iti if any(u['kind'] == 'verse' for u in d['units'])] == ['kn-iti-2-1-5', 'kn-iti-2-1-6']
# Chuyện Thiên Cung: 7 phẩm, 85 chuyện; số kệ 1 đến 1291 nối nhau suốt sách, kể cả chỗ gộp nhiều kệ một đoạn
vv = K.build_book('kn-vv')[0]
assert [d['id'] for d in vv] == ['kn-vv-%d-%d' % (a, k) for a, n in enumerate([17, 11, 10, 12, 14, 10, 11], 1) for k in range(1, n + 1)]
spans = [(u['verse_no'], u.get('verse_to', u['verse_no'])) for d in vv for u in d['units'] if 'verse_no' in u]
assert spans[0][0] == 1 and spans[-1][1] == 1291
# Bài 3. 5: từ kệ 422 tới 606 nguồn chỉ ghi số đầu của mỗi nhóm tám kệ rồi "(như trên)"
gaps = [(a[1], b[0]) for a, b in zip(spans, spans[1:]) if b[0] != a[1] + 1]
assert gaps == [(n, n + 8) for n in range(422, 606, 8)] + [(606, 610)], gaps
assert all(a <= b for a, b in spans)
assert all(d['closing_title_vi'].startswith('Thiên Cung') or d['closing_title_vi'].startswith('Chuyện') for d in vv), [d['closing_title_vi'] for d in vv]
# Chuyện Ngạ Quỷ: 4 phẩm, 51 chuyện. Cuối Pv_02.htm sót 5 chú thích của Vv_02.htm (Chuyện Thiên Cung): giống hệt lời ở đó nên không nạp
pv = K.build_book('kn-pv')[0]
assert [d['id'] for d in pv] == ['kn-pv-%d-%d' % (a, k) for a, n in enumerate([12, 13, 10, 16], 1) for k in range(1, n + 1)]
spans = [(u['verse_no'], u.get('verse_to', u['verse_no'])) for d in pv for u in d['units'] if 'verse_no' in u]
assert spans[0][0] == 1 and all(b[0] == a[1] + 1 for a, b in zip(spans, spans[1:])), [(a, b) for a, b in zip(spans, spans[1:]) if b[0] != a[1] + 1]
assert [x[1] for x in K.stray_notes('kn-pv')] == [1, 2, 3, 4, 5]
vv_notes = K.parse_file(os.path.join(K.RAW, 'VHoc/30a/Vv_02.htm'))[0].notes
assert all(squeeze(vv_notes[n]['vi']) == squeeze(text) for _, n, text in K.stray_notes('kn-pv'))
assert not any(K.stray_notes(b) for b in K.BOOKS if b != 'kn-pv')
# Trưởng Lão Kệ: 264 vị, 21 nhóm, kệ 1 đến 1291 liên tục; mỗi bài mở bằng số của vị trưởng lão và có một dòng kết "đã nói (những) lời kệ như thế"
thag = K.build_book('kn-thag')[0]
assert [d['id'] for d in thag] == ['kn-thag-%d' % k for k in range(1, 265)]
assert [u['verse_no'] for d in thag for u in d['units'] if 'verse_no' in u] == list(range(1, 1292))
sizes = [120, 49, 16, 12, 12, 14, 5, 3, 1, 7, 1, 2, 1, 2, 2, 10, 3, 1, 1, 1, 1]
assert [d['group_no'] for d in thag] == [g for g, n in enumerate(sizes, 1) for _ in range(n)]
for k, d in enumerate(thag, 1):
    # bài 97: PDF in số bài không có dấu chấm
    assert d['title_vi'] == ('97' if k == 97 else '%d.' % k) and d['closing_title_vi'].startswith('Kệ ngôn của '), d['id']
    ends = [u['vi'] for u in d['units'] if re.search('đã nói (những )?lời kệ như thế', u['vi'])]
    count = sum('verse_no' in u for u in d['units'])
    assert len(ends) == 1 and ('những' in ends[0]) == (count > 1), d['id']
# Trưởng Lão Ni Kệ: 73 bài, 16 nhóm, kệ 1 đến 521; kệ 326 đến 334 lấy từ bản PDF (HTML bỏ sót), không còn chỗ trống nào
thig = K.build_book('kn-thig')[0]
assert [d['id'] for d in thig] == ['kn-thig-%d' % k for k in range(1, 74)]
assert [u['verse_no'] for d in thig for u in d['units'] if 'verse_no' in u] == list(range(1, 522))
assert not any('missing_verses' in d for d in thig)
sizes = [18, 10, 8, 1, 12, 8, 3, 1, 1, 1, 1, 1, 5, 1, 1, 1]
assert [d['group_no'] for d in thig] == [g for g, n in enumerate(sizes, 1) for _ in range(n)]
for k, d in enumerate(thig, 1):
    assert d['title_vi'] == '%d.' % k and d['closing_title_vi'].startswith('Kệ ngôn của '), d['id']
    assert len([u for u in d['units'] if re.search('lời kệ (này )?như thế', u['vi'])]) == 1, d['id']
assert not any('\u00d0' in K.dump(d) or '\u00f0' in K.dump(d) for d in thig + thag + pv + vv + iti + ud + dhp + list(khp.values()))
print('ĐẠT (%d bài)' % len(built))
