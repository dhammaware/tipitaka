# Kiểm bước nạp Tạng Luật: dữ liệu trên đĩa khớp công cụ nạp, không sót khối nào, không thêm số/ký hiệu, chỉ bỏ thanh điều hướng đã liệt kê.
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import sys, os, json, glob, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_vinaya as g
docs, dropped, cover, notes = g.run()
V = os.path.join(g.ROOT, 'vinaya')
for d in docs:
    disk = json.load(open(os.path.join(V, d['id'] + '.json'), encoding='utf-8'))
    assert disk == d, 'dữ liệu trên đĩa khác công cụ nạp: ' + d['id']
    assert d['status'] == 'draft' and not any(u['align']['checked'] or u['pali_ids'] for u in d['units']), d['id']
    for u in d['units']:  # số đoạn chỉ là chữ của nguồn; công cụ không thêm gì vào lời dịch
        assert not re.search(r'[\u200b\ufffd]', u['vi']), (d['id'], u['n'])
ok = {'Trang Chính', 'Trang Các Bản Dịch Mới', 'Font VU-Times', '<Mục Lục><Đầu Trang>', 'ẤN BẢN 2013', 'Người Dịch: Tỳ khưu Indacanda',
      '(Đọc với font VU- Times và Acrobat Reader)'}
for t in dropped:
    assert t in ok or t.startswith('TAM TẠNG PĀLI - VIỆT') or t.startswith('PHÂN TÍCH GIỚI TỲ KHƯU') or g.STRIP.match(t) or t == '| 08 |', 'bỏ chuỗi lạ: ' + t
for rel, n, nd, total in cover: assert n - nd == total, rel
assert sum(1 for d in docs for f in d['translation']['fixes'] if f['kind'] == 'missing_space') == 3
assert sum(1 for d in docs for f in d['translation']['fixes'] if f['kind'] != 'missing_space') == len(g.TECH)  # mọi chỗ trong tech-fixes.json đã áp
print('ĐẠT: %d bài/phần khớp dữ liệu; không sót khối; chuỗi bỏ đều thuộc thanh điều hướng đã liệt kê' % len(docs))
