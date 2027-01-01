# Kiểm trang học Pātimokkha: khớp nguồn, giữ noindex, mã và trang nói cùng tên phần tử, phần học khi không có mạng đủ tệp.
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patimokkha_page as page

built = page.build()
for name, text in built.items():
    assert page.read(name) == text, ('đã cũ, chạy python3 tools/patimokkha_page.py', name)

vi, en, script, worker = built['vi.html'], built['en.html'], page.read('study.js'), built['sw.js']
ids = {lang: re.findall(r'\bid="([^"]+)"', text) for lang, text in (('vi', vi), ('en', en))}
assert ids['vi'] == ids['en'] and len(ids['vi']) == len(set(ids['vi']))
for text in (vi, en):
    assert '<meta name="robots" content="noindex, nofollow">' in text
    assert set(re.findall(r'aria-controls="([^"]+)"', text)) <= set(ids['vi'])   # nút (i) nào cũng có lời giải
    assert text.count('class="ibtn"') == len(page.TEXT['vi']['tips'])
missing = set(re.findall(r"\$\('([^']+)'\)", script)) - set(ids['vi'])
assert not missing, ('study.js gọi phần tử không có trong trang', missing)

# Hai bản chữ trong study.js cùng bộ khoá
en_block, vi_block = re.search(r'var T = EN \? \{(.*?)\n  \} : \{(.*?)\n  \};', script, re.S).groups()
keys = [set(re.findall(r'(?:^|, )\s*(\w+): (?=[\'\[]|function)', b, re.M)) for b in (en_block, vi_block)]
assert keys[0] == keys[1] and keys[0], keys[0] ^ keys[1]

# Lời giới trong gói đúng bằng nguồn đã soát, mỗi liên kết trúng một mốc có thật
bundle = json.loads(built['rules.json'])
assert len(bundle['rules']) == 227 == sum(s['count'] for s in bundle['sections'])
pages = {}
for rule in bundle['rules']:
    text_id, anchor = rule['vibhanga'].split('#')
    if text_id not in pages:
        with open(os.path.join(page.SITE, 'vi', 'vinaya', text_id + '.html'), encoding='utf-8') as f:
            pages[text_id] = set(re.findall(r'\bid="([^"]+)"', f.read()))
    assert anchor in pages[text_id], ('liên kết phần phân tích không có mốc', rule['id'])

# Tệp giữ trong máy: có thật, và gồm mọi tệp trang cần
def names(const):
    return re.findall(r"'([^']+)'", re.search(r'const %s = \[(.*?)\]' % const, worker, re.S).group(1))
kept = names('OWN') + ['/assets/fonts/%s.woff2' % f for f in names('FONTS')] + ['/assets/' + f for f in names('SHARED')]
files = [page.SITE + (k + '.html' if k in ('/patimokkha/vi', '/patimokkha/en') else k) for k in kept]
for f in files:
    assert os.path.isfile(f), ('sw.js giữ tệp không có', f)
assert sum(os.path.getsize(f) for f in files) < 1000000, 'phần giữ trong máy quá 1 MB'
for ref in re.findall(r'(?:src|href)="((?:\.\./assets/|study)[^"?]+)', vi + en):
    path = ref.replace('../', '/') if ref.startswith('../') else '/patimokkha/' + ref
    assert path in kept, ('thiếu trong sw.js', path)
print('ĐẠT')
