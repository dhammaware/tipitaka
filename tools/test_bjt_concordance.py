# Bảng ba lớp đã ghi phải trùng bản dựng lại, giữ đủ chữ BJT và đủ hàng bản Việt.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_concordance as C

for path, content in C.outputs('bu-vb-ay2').items():
    with open(os.path.join(C.ROOT, path), encoding='utf-8') as f:
        assert f.read() == content, path + ' khác bản dựng lại'
table, texts = C.build('bu-vb-ay2')
vi = C.load('data/tamtangpaliviet/vinaya/bu-vb-ay2.json')
bjt = C.load('data/bjt/sample/bu-vb-ay2.bjt.json')
assert [r['k'] for r in table['rows']] == [u['n'] for u in vi['units']]
assert [t[3] for t in texts] == [u['vi'] for u in vi['units']]
assert ' '.join(t[1] for t in texts if t[1]).split() == ' '.join(b['latin'] for b in bjt['blocks']).split()
print('ĐẠT')
