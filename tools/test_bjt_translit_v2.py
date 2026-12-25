# Kiểm bảng Sinhala v2: v1 không đổi, v2 trùng v1 trên mọi chữ v1 nhận, phần thêm ra đúng, chữ lạ vẫn dừng, cờ nhúng chữ gốc.
import itertools
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_extract as X
import bjt_translit as V1
import bjt_translit_v2 as V2

ok = True


def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)


# Các bài đã nạp ghi mã băm này: bảng v1 mà đổi thì phải dựng lại, nên khoá cứng ở đây.
check('bảng v1 không đổi', V1.table_sha256() == 'aa0c16835f05149d87ad66a251a3ba2c2ea72a90dfeff45b88078eb878386c2d')
check('phần thêm không đè lên v1', not set(V2.EXTRA) & set(V1.TABLE))
check('v2 gồm trọn v1', all(V2.TABLE[k] == v for k, v in V1.TABLE.items()))
check('tên bảng', V2.TABLE_VERSION == 'bjt-translit-v2' and V2.table_sha256() != V1.table_sha256())

# Mọi chuỗi ba ký tự của bảng v1: hai bảng cho kết quả giống hệt.
check('v1 và v2 trùng nhau trên mọi chuỗi ba ký tự', all(
    V1.transliterate(s) == V2.transliterate(s) for s in map(''.join, itertools.product(sorted(V1.TABLE) + ['\u200d', '1'], repeat=3))))

# Phần thêm: chữ thật trong chú thích của nguồn.
for sin, lat in [
    ('කොශාවහිත', 'kośāvahita'), ('චක්ෂුරන්තර්ධයති', 'cakṣurantardhayati'), ('පණ්ඩිතඃ', 'paṇḍitaḥ'), ('ආසාකෘති', 'āsākṛti'),
    ('චෛත්යෙ', 'caitye'), ('බෞසස', 'bausasa'), ('ඥත්වා', 'jñatvā'), ('ඇත', 'æta'), ('නිඬුතං', 'nin\u0306ḍutaṃ'),
    ('රෝගනීළං', 'rōganīḷaṃ'), ('සඳහන්', 'san\u0306dahan'), ('සඟිය', 'san\u0306giya'), ('ඕඝ', 'ōgha'), ('ඒවං', 'ēvaṃ'), ('මෟ', 'ml\u0325'),
]:
    check('phần thêm: ' + lat, V2.transliterate(sin) == lat)
    check('phải nhúng chữ gốc: ' + lat, V2.needs_native(sin))
covered = set('ශෂඥඇඬඟඳඕඒෘෛෞෝෟඃ')
check('mọi chữ thêm đều có ca kiểm', covered == set(V2.EXTRA))

for ch in 'ඖඓඦඹෆ':
    try:
        V2.transliterate(ch)
        check('chữ chưa gặp trong nguồn phải báo lỗi: ' + ch, False)
    except V2.UnmappedChar:
        pass
check('không strict thì giữ nguyên chữ lạ', V2.transliterate('ෆ', strict=False) == 'ෆ')
check('chữ thường không cần nhúng', not V2.needs_native('එවං මෙ සුතං **රාජගහං** අනුබද්ධා{1} හොන්ති'))
check('dấu lạc thì nhúng chữ gốc', V2.needs_native('ෙමථිලෙය්යකා') and V2.orphan_signs('ෙම') == [(0, 'ෙ')])
check('dấu sau phụ âm thêm không phải dấu lạc', V2.orphan_signs('ශා') == [])
check('ký tự nối ẩn thì nhúng chữ gốc', V2.needs_native('පෙය්\u200dයාලං'))
check('dấu và số đi qua', V2.transliterate('**ශ**{1} 12.') == '**śa**{1} 12.')

# Dữ liệu đã nạp: v2 cho đúng chữ La-tinh đang lưu.
total = 0
for sub in ('sample', 'batch'):
    base = os.path.join(X.ROOT, 'data', 'bjt', sub)
    for fn in sorted(os.listdir(base)):
        if fn.endswith('.bjt.json'):
            with open(os.path.join(base, fn), encoding='utf-8') as f:
                d = json.load(f)
            for b in d['blocks'] + d['footnotes']:
                total += 1
                if V2.transliterate(b['native']) != b['latin']:
                    check(fn + ' khác chữ đang lưu', False)
check('có dữ liệu để so', total > 1000)
print('ĐẠT (%d khối đã nạp)' % total if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
