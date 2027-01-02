# Kiểm phần Mahāsaṅgīti đã nạp, không cần kho nguồn: đổi ngược ra đúng SHA-256 gốc, đủ bài, khớp tệp kê, có ghi quyền.
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_load_ms as M

ok = True


def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)


raw = '{\n  "x1:0.1": "Saṁgho ṀṂ"\n}\n'.replace('Ṃ', '').encode('utf-8')
check('chỉ đổi ṁ', M.convert(raw).decode('utf-8') == '{\n  "x1:0.1": "Saṃgho Ṃ"\n}\n')
check('đổi ngược ra bản gốc từng byte', M.restore(M.convert(raw)) == raw)
for odd in ('ṃ', 'm\u0323', 'm\u0307'):
    try:
        M.convert(odd.encode('utf-8'))
        check('phải dừng khi nguồn có ' + odd, False)
    except SystemExit:
        pass

manifest, bad = M.check()
for b in bad:
    check(b, False)
dn = {'sutta/dn/dn%d' % n for n in range(1, 35)}
mn = {'sutta/mn/mn%d' % n for n in range(1, 153)}
check('đủ 34 bài Trường Bộ', dn <= set(manifest['files']))
check('đủ 152 bài Trung Bộ', mn <= set(manifest['files']))
check('đủ bài Tương Ưng, Tăng Chi', sum(n.startswith('sutta/sn/') for n in manifest['files']) > 1000 and sum(n.startswith('sutta/an/') for n in manifest['files']) > 1000)
check('đủ sách Tiểu Bộ', sum(n.startswith('sutta/kn/') for n in manifest['files']) == 2351)
check('đủ Tạng Luật', sum(n.startswith('vinaya/') for n in manifest['files']) == 422)
check('đủ Tạng Thắng Pháp', sum(n.startswith('abhidhamma/') for n in manifest['files']) == 1102)
check('phạm vi nạp đúng SCOPE.txt', all(any(name.startswith(s + '/') for s in M.read_scope()) for name in manifest['files']))
for name in sorted((dn | mn) & set(manifest['files'])):
    with open(os.path.join(M.OUT, name + '.json'), encoding='utf-8') as f:
        doc = json.load(f)
    uid = name.split('/')[-1]
    check('mã câu thuộc đúng bài: ' + name, all(k.startswith(uid + ':') for k in doc))
    check('chỉ có chữ La-tinh, dấu câu thường: ' + name, not re.search('[\u0d80-\u0dff\u1000-\u109f<>]', ''.join(doc.values())))
with open(os.path.join(M.OUT, 'LICENSE-NOTE.md'), encoding='utf-8') as f:
    note = f.read()
for need in ('phạm vi công cộng', M.REPO, manifest['commit'], 'ṁ thành ṃ', 'Không sửa gì khác'):
    check('LICENSE-NOTE phải ghi: ' + need, need in note)
day = '/'.join(reversed(manifest['retrieved'].split('-')))
check('LICENSE-NOTE ghi đúng ngày lấy', day in note)
if not ok:
    sys.exit(1)
print('ĐẠT (%d tệp)' % len(manifest['files']))
