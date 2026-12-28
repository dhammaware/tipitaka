# Kiểm việc nạp tệp mã, kiểu: không trang nào mang số bản ?v=, và mọi tệp mã, kiểu đều có quy tắc no-cache trong site/_headers.
import os, re
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
rules, path = {}, None
for line in open(os.path.join(SITE, '_headers'), encoding='utf-8'):
    if line.startswith('/'): path = line.strip()
    elif line.strip() and not line.startswith('#'): rules.setdefault(path, []).append(line.strip())
assets = {'/assets/' + f for f in os.listdir(os.path.join(SITE, 'assets')) if f.endswith(('.js', '.css', '.json'))}
# Thư mục con của assets (ví dụ i18n/ chứa chữ giao diện theo ngôn ngữ) dùng một quy tắc chung /assets/<thư mục>/*
for d in os.listdir(os.path.join(SITE, 'assets')):
    full = os.path.join(SITE, 'assets', d)
    if os.path.isdir(full) and any(f.endswith(('.js', '.css', '.json')) for f in os.listdir(full)): assets.add('/assets/%s/*' % d)
assert set(rules) == assets, ('quy tắc trong _headers không khớp thư mục assets', set(rules) ^ assets)
assert all(v == ['Cache-Control: no-cache'] for v in rules.values())
for root, _, files in os.walk(SITE):
    for f in files:
        if f.endswith(('.html', '.js', '.css')):
            text = open(os.path.join(root, f), encoding='utf-8').read()
            assert not re.search(r'\.(?:js|css|json)\?v=', text), ('còn số bản ?v=', os.path.join(root, f))
# Nền Tối theo máy và nền Tối tự chọn phải cùng một bộ màu; mỗi nền tự chọn chỉ khai màu một lần, và khai đủ biến.
css = open(os.path.join(SITE, 'assets', 'tk.css'), encoding='utf-8').read()
auto = re.findall(r'@media \(prefers-color-scheme:dark\)\{:root\{([^}]*)\}\}', css)
skins = {k: re.findall(r'^(?::root,)?html\[data-skin=%s\]\{([^}]*)\}' % k, css, re.M) for k in ('light', 'dark', 'oled', 'dusk', 'mangosteen', 'classic')}
assert all(len(v) == 1 for v in skins.values()), 'một nền phải khai màu đúng một lần'
assert auto == skins['dark'], 'hai dòng màu của nền Tối đã lệch nhau'
names = {k: set(re.findall(r'(--[\w-]+):', v[0])) for k, v in skins.items()}
assert all(n == names['light'] for n in names.values()), {k: n ^ names['light'] for k, n in names.items()}
print('ĐẠT')
