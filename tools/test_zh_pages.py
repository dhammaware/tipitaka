# Kiểm trang các ngôn ngữ dịch (tiếng Hoa, tiếng Thái...): bảng dịch đủ, Giản thể khớp Phồn thể, cấu trúc trang khớp trang Anh, và dùng đúng bảng thuật ngữ chung.
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, DATA, TOOLS = os.path.join(ROOT, 'site'), os.path.join(ROOT, 'data', 'i18n'), os.path.join(ROOT, 'tools')
sys.path.insert(0, TOOLS)
import zh_pages_build as B

def run(script, *args):
    r = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, script), *args], capture_output=True, text=True)
    assert r.returncode == 0, (script, r.stdout + r.stderr)

# 1. Công cụ dựng chạy được; câu chưa dịch và trang chưa dựng lại chỉ là lời nhắc (::warning::)
r = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'zh_pages_build.py'), '--check'], capture_output=True, text=True)
print(r.stdout.strip())
assert r.returncode == 0, r.stdout + r.stderr
# 2. Giản thể đúng là bản chuyển của Phồn thể (cần OpenCC; máy không có thì bỏ qua bước này, CI luôn có)
try:
    import opencc  # noqa: F401
    run('zh_hans_build.py', '--check')
except ImportError:
    print('Bỏ qua kiểm Giản thể: chưa cài opencc-python-reimplemented')
# 3. Cùng bộ khoá ở hai bảng dịch
hant, hans = [json.load(open(os.path.join(DATA, c, 'memory.json'), encoding='utf-8')) for c in ('zh-hant', 'zh-hans')]
assert set(hant['t']) == set(hans['t']) and hant['keep'] == hans['keep']
# 4. Cấu trúc: bản dựng từ trang Anh hiện tại trùng thẻ HTML với trang Anh (chỉ chữ khác); trang đã commit đúng lang, đúng thẻ robots, không sót chữ Việt
def tags(h):
    return [re.sub(r'\s(aria-label|title|alt|placeholder|data-l|content|href|hreflang|lang|aria-current)="[^"]*"', '', t) for t in re.findall(r'<[^>]+>', h)]
for code, lang in B.LANGS.items():
    for page in B.PAGES:
        en = open(os.path.join(SITE, 'en', page), encoding='utf-8').read()
        zh = open(os.path.join(SITE, code, page), encoding='utf-8').read()
        assert '<html lang="%s">' % lang in zh, (code, page)
        assert ('noindex' in zh) == (code in B.MACHINE_TRANSLATED), (code, page, 'chỉ bản máy dịch mang noindex')
        assert not re.search(r'[ăâđêôơưĂÂĐÊÔƠƯ]', re.sub(r'<[^>]+>', ' ', zh).replace('Tàng Kinh Các', '').replace('Thích Minh Châu', '')), (code, page, 'còn chữ Việt')
        built = B.build_one(code, page, None)[0]
        if page == 'index.html':   # bỏ câu ghi rõ chỉ dịch giao diện (đoạn lead thứ hai do công cụ chèn) trước khi so cấu trúc
            built, n = re.subn(r'(<p class="lead">.*?</p>)<p class="lead">.*?</p>', r'\1', built, count=1, flags=re.S)
            assert n == 1, (code, page, 'thiếu câu ghi rõ chỉ dịch giao diện')
        built = re.sub(r'<p class="mt-note">.*?</p>', '', built, flags=re.S)   # câu ghi rõ bản máy dịch ở trang Chính sách
        en = B.set_group(B.retarget_links(en, code), code, page)
        assert tags(en) == tags(built), (code, page, 'cấu trúc lệch trang Anh')
# 5. Thuật ngữ: câu tiếng Anh nhắc một thuật ngữ thì bản dịch Phồn thể dùng đúng chữ đã chốt
g = json.load(open(os.path.join(DATA, 'glossary.json'), encoding='utf-8'))
skip = set(g['exceptions']['keys'])
for code in B.LANGS:
    if code == 'zh-hans':
        continue   # bản chuyển tự động của zh-hant
    table = json.load(open(os.path.join(DATA, code, 'memory.json'), encoding='utf-8'))['t']
    for term in g['terms']:
        if term.get('ui') or code not in term:
            continue
        for key, val in table.items():
            # tên sách Nikāyasaṅgraha chỉ chứa chữ Nikāya, không phải thuật ngữ "bộ"
            if key in skip or term['en'] not in key.replace('Nikāyasaṅgraha', ''):
                continue
            # tên riêng ghép (ví dụ "Dīgha Nikāya · BJT") cũng phải dùng đủ
            assert term[code] in val, ('bản dịch chưa dùng đúng thuật ngữ', code, term['en'], key, val)
print('ĐẠT')
