# Kiểm bộ chuyển đổi: bài mẫu Aniyata 2 dựng lại từ bản gốc phải trùng bản đã duyệt (trừ chỗ thêm dấu cách đã ghi); mọi chú thích đều có lời.
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import sys, json, glob, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))
import tamtang_vinaya_convert as c
ROOT = os.path.join(os.path.dirname(__file__), '..', 'data', 'tamtangpaliviet')
raw = os.path.join(ROOT, 'source', 'raw', 'VHoc')

p, _ = c.parse_file(os.path.join(raw, '01', '01_07.htm'))
b = p.blocks
i, j = [x for x in c.split_bai(b) if b[x[0]]['t'].startswith('4. 2.')][0]
us, fn, miss = c.units_of(b[i:j], p.notes)
old = json.load(open(os.path.join(ROOT, 'vinaya', 'bu-vb-ay2.json'), encoding='utf-8'))
fixed = {f['unit'] for f in old['translation']['fixes']}
assert len(us) == len(old['units']), 'số khối khác'
for a, o in zip(us, old['units']):
    assert a['kind'] == o['kind'] and a.get('italic') == o.get('italic'), a['n']
    if a['n'] not in fixed: assert a['vi'] == o['vi'], a['n']
    else: assert a['vi'].replace('tai.Kín', 'tai. Kín') == o['vi'], a['n']

n = 0
for f in sorted(glob.glob(os.path.join(raw, '0[123]', '*.htm*'))):
    pp, _ = c.parse_file(f)
    refs = {x for bl in pp.blocks for x in bl['fn']}
    assert refs <= set(pp.notes), (f, sorted(refs - set(pp.notes)))
    assert '\ufffd' not in ''.join(bl['t'] for bl in pp.blocks), f
    n += len(refs)
print('ĐẠT: bài mẫu khớp; %d chú thích đều có lời; không có ký tự lỗi' % n)
