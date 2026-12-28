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
    assert set(l) == {'code', 'hreflang', 'name', 'live'}, ('khoá lạ hoặc thiếu', l)
    assert re.fullmatch(r'[a-z]+(-[a-z]+)?', l['code']) and l['name'].strip() and isinstance(l['live'], bool)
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
    for k in keys:
        if isinstance(fb[k], list): assert len(s[k]) == len(fb[k]), ('số phần tử lệch', l['code'], k)
# Tệp tk.js không được mang chữ giao diện của một ngôn ngữ nào.
js = open(os.path.join(ROOT, 'site', 'assets', 'tk.js'), encoding='utf-8').read()
assert 'Giao diện' not in js and 'Appearance' not in js, 'chữ giao diện phải nằm ở i18n/'
print('ĐẠT')
