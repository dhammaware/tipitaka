# Kiểm bảng nối BJT và SuttaCentral: khớp dữ liệu đang có, không nối trùng, đúng tương ưng, các mốc đã soát.
# Chạy:  python3 -I tools/test_sutta_concordance.py
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import sutta_concordance as tool

with open(os.path.join(ROOT, tool.OUT), encoding='utf-8') as f:
    saved = f.read()
assert saved == tool.build(), 'bảng nối lệch dữ liệu: chạy lại python3 -I tools/sutta_concordance.py'
table = json.loads(saved)

for key in ('sn', 'an'):
    codes = [code for code, _ in table[key].values()]
    assert len(codes) == len(set(codes)), key + ': một mã SuttaCentral nối hai lần'
    assert all(re.fullmatch(key + r'\d+\.\d+(-\d+)?', code) for code in codes), key + ': mã lạ'
    assert {level for _, level in table[key].values()} == {'text', 'order'}

for bjt, code in {'sn-1-1-1-1': 'sn1.1', 'sn-2-1-1-1': 'sn12.1', 'sn-3-1-1-1-1': 'sn22.1',
                  'sn-5-12-2-1': 'sn56.11', 'an-1-1-1': 'an1.1'}.items():
    group = table[bjt[:2]]
    assert group.get(bjt, [None])[0] == code, '%s: chờ %s, được %s' % (bjt, code, group.get(bjt))
print('ĐẠT')
