# Kiểm trang tiếng Hoa: bảng dịch đủ, Giản thể khớp Phồn thể, cấu trúc trang khớp trang Anh, và dùng đúng bảng thuật ngữ chung.
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, DATA, TOOLS = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'data', 'i18n'), os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)
import zh_pages_build as B

def run(script, *args):
    r = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, script), *args], capture_output=True, text=True)
    assert r.returncode == 0, (script, r.stdout + r.stderr)

# 1. Mọi câu của trang Anh có bản dịch; trang đã dựng khớp bảng dịch
run('zh_pages_build.py', '--check')
# 2. Giản thể đúng là bản chuyển của Phồn thể (cần OpenCC; máy không có thì bỏ qua bước này, CI luôn có)
try:
    import opencc  # noqa: F401
    run('zh_hans_build.py', '--check')
except ImportError:
    print('Bỏ qua kiểm Giản thể: chưa cài opencc-python-reimplemented')
# 3. Cùng bộ khoá ở hai bảng dịch
hant, hans = [json.load(open(os.path.join(DATA, c, 'memory.json'), encoding='utf-8')) for c in ('zh-hant', 'zh-hans')]
assert set(hant['t']) == set(hans['t']) and hant['keep'] == hans['keep']
# 4. Cấu trúc: thẻ HTML của trang tiếng Hoa trùng trang Anh (chỉ chữ khác), và thuộc tính lang đúng
def tags(h):
    return [re.sub(r'\s(aria-label|title|alt|placeholder|data-l|content|href|hreflang|lang|aria-current)="[^"]*"', '', t) for t in re.findall(r'<[^>]+>', h)]
for code, lang in B.LANGS.items():
    for page in B.PAGES:
        en = open(os.path.join(SITE, 'en', page), encoding='utf-8').read()
        zh = open(os.path.join(SITE, code, page), encoding='utf-8').read()
        assert '<html lang="%s">' % lang in zh, (code, page)
        if page == 'index.html':   # bỏ câu ghi rõ chỉ dịch giao diện (đoạn lead thứ hai do công cụ chèn) trước khi so cấu trúc
            zh, n = re.subn(r'(<p class="lead">.*?</p>)<p class="lead">.*?</p>', r'\1', zh, count=1, flags=re.S)
            assert n == 1, (code, page, 'thiếu câu ghi rõ chỉ dịch giao diện')
        en = re.sub(r'((?:seal|apple-touch-icon|og-image))-en(\.(?:svg|png))', r'\1-zh\2', en)   # trang tiếng Hoa dùng ảnh dấu chữ Hán
        assert tags(en) == tags(zh), (code, page, 'cấu trúc lệch trang Anh')
        assert 'noindex' in zh, (code, page, 'trang tiếng Hoa phải noindex như các trang khác')
        assert not re.search(r'[ăâđêôơưĂÂĐÊÔƠƯ]', re.sub(r'<[^>]+>', ' ', zh).replace('Tàng Kinh Các', '').replace('Thích Minh Châu', '')), (code, page, 'còn chữ Việt')
# 5. Thuật ngữ: câu tiếng Anh nhắc một thuật ngữ thì bản dịch Phồn thể dùng đúng chữ đã chốt
g = json.load(open(os.path.join(DATA, 'glossary.json'), encoding='utf-8'))
skip = set(g['exceptions']['keys'])
for term in g['terms']:
    if term.get('ui'):
        continue
    for key, val in hant['t'].items():
        # tên sách Nikāyasaṅgraha chỉ chứa chữ Nikāya, không phải thuật ngữ "bộ"
        if key in skip or term['en'] not in key.replace('Nikāyasaṅgraha', ''):
            continue
        # chỉ xét khi cả câu là thuật ngữ, hoặc thuật ngữ đứng riêng giữa câu dài; tên riêng ghép (ví dụ "Dīgha Nikāya · BJT") cũng phải dùng đủ
        assert term['zh-hant'] in val, ('bản dịch chưa dùng đúng thuật ngữ', term['en'], key, val)
print('ĐẠT')
