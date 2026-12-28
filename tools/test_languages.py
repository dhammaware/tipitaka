# Kiểm bảng cấu hình ngôn ngữ giao diện (site/assets/i18n/languages.json) và các tệp chữ theo ngôn ngữ.
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(ROOT, 'site', 'assets', 'i18n')
cfg = json.load(open(os.path.join(I18N, 'languages.json'), encoding='utf-8'))
langs = cfg['languages']
codes = [l['code'] for l in langs]
assert len(set(codes)) == len(codes), 'mã ngôn ngữ trùng'
assert len({l['hreflang'].lower() for l in langs}) == len(langs), 'hreflang trùng'
assert cfg['default'] in codes and cfg['fallback'] in codes
for l in langs:
    assert set(l) == {'code', 'hreflang', 'name', 'live', 'flag'}, ('khoá lạ hoặc thiếu', l)
    # biểu tượng cờ là hình SVG nét mảnh một màu: chỉ rect, path, circle, không màu riêng
    assert __import__('re').fullmatch(r'(<(rect|path|circle) [^<>]*/>)+', l['flag']) and 'fill=' not in l['flag'] and 'stroke=' not in l['flag'], ('biểu tượng lạ', l['code'])
    assert re.fullmatch(r'[a-z]+(-[a-z]+)?', l['code']) and l['name'].strip() and isinstance(l['live'], bool)

def slots(text):
    """Các chỗ trống {tên} của một mẫu chữ (bỏ phần chọn số ít | số nhiều)."""
    return sorted(set(re.findall(r'\{(\w+)', text)))

def same_shape(ref, got, where):
    """Cùng cấu trúc với ngôn ngữ dự phòng: cùng khoá, cùng số phần tử, cùng chỗ trống {tên}; bảng names được phép khác khoá."""
    assert type(ref) is type(got), ('khác kiểu', where)
    if isinstance(ref, dict):
        # khoá <khoá>_one (nhánh số ít) là tuỳ chọn theo ngôn ngữ; bảng names được phép khác khoá
        drop = lambda d: {k for k in d if not k.endswith('_one')}
        if where[-1] != 'names': assert drop(ref) == drop(got), ('khoá lệch', where, drop(ref) ^ drop(got))
        for k in set(ref) & set(got): same_shape(ref[k], got[k], where + (k,))
    elif isinstance(ref, list):
        assert len(ref) == len(got), ('số phần tử lệch', where)
        for i, (a, b) in enumerate(zip(ref, got)): same_shape(a, b, where + (i,))
    elif isinstance(ref, str) and where[-1] not in ('lang', 'decimal') and re.search(r'\{\w+', ref):
        assert slots(ref) == slots(got), ('chỗ trống {tên} lệch', where, ref, got)
# Mỗi ngôn ngữ đang mở phải có tệp chữ đủ khoá, hoặc đánh dấu partial và lấy phần thiếu từ ngôn ngữ dự phòng.
fb = json.load(open(os.path.join(I18N, cfg['fallback'] + '.json'), encoding='utf-8'))
assert not fb.get('partial'), 'ngôn ngữ dự phòng phải đủ khoá'
for l in langs:
    path = os.path.join(I18N, l['code'] + '.json')
    if not os.path.exists(path):
        assert not l['live'], ('ngôn ngữ đang mở mà thiếu tệp chữ', l['code'])
        continue
    s = json.load(open(path, encoding='utf-8'))
    keys = set(s) - {'partial'}
    if s.get('partial'): assert keys <= set(fb), ('khoá lạ', l['code'], keys - set(fb))
    else: assert keys == set(fb), ('khoá lệch với ngôn ngữ dự phòng', l['code'], keys ^ set(fb))
    for k in keys: same_shape(fb[k], s[k], (l['code'], k))
# Tệp tk.js không được mang chữ giao diện của một ngôn ngữ nào.
js = open(os.path.join(ROOT, 'site', 'assets', 'tk.js'), encoding='utf-8').read()
assert 'Giao diện' not in js and 'Appearance' not in js, 'chữ giao diện phải nằm ở i18n/'
# Các tệp mã khác không giữ bảng chữ theo ngôn ngữ và không đoán ngôn ngữ bằng cách so với 'en'
for f in ('reader.js', 'tree.js', 'search.js'):
    code = open(os.path.join(ROOT, 'site', 'assets', f), encoding='utf-8').read()
    assert "!== 'en'" not in code and 'T = vi ?' not in code, (f, 'còn bảng chữ theo ngôn ngữ hoặc phép so với en')
print('ĐẠT')
