# Chặn liên kết bấm được trỏ ra ngoài DhammaWare (Sư dặn 24/12/2026): nguồn ngoài chỉ ghi bằng chữ thuần.
# Quét mọi tệp chữ trong site/. Chạy: python3 tools/test_external_links.py (thêm --list để xem các liên kết trong nhà còn giữ).
import html
import os
import re
import sys
from collections import Counter
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BINARY = ('.png', '.jpg', '.ico', '.woff', '.woff2')
TAG = re.compile(r'<(?:a|area)\b[^>]*>', re.I | re.S)
HREF = re.compile(r'''\b(?:xlink:)?(?:data-en-)?href\s*=\s*(?:\\?"([^"\\]*)|\\?'([^'\\]*)|([^\s>"']+))''', re.I)
URL = re.compile(r'''(?:https?:)?//[a-z0-9-]+(?:\.[a-z0-9-]+)+[^\s"'`<>)]*''', re.I)
# Tên không gian của SVG, không phải liên kết
NAMESPACE = re.compile(r'http://www\.w3\.org/(?:2000/svg|1999/xlink)$')

# Trang Facebook của DhammaWare ở chân trang (Sư giao 30/12/2026): chỉ đúng địa chỉ này
OWN_PAGES = {'https://www.facebook.com/profile.php?id=61598150645360'}


def outside(url):
    """Đúng khi địa chỉ là liên kết web hoặc thư, và không thuộc dhammaware.org hay tên miền con."""
    url = re.sub(r'[\x00-\x20]', '', html.unescape(url)).replace('\\', '/')
    if url in OWN_PAGES:
        return False
    if url.lower().startswith('mailto:'):
        return not url.lower().split('?')[0].endswith('@dhammaware.org')
    if not re.match(r'(?:https?:)?//', url, re.I):
        return False
    host = (urlsplit(url).hostname or '').rstrip('.')
    return not (host == 'dhammaware.org' or host.endswith('.dhammaware.org'))


def links(name, text):
    out = [next(x for x in m.groups() if x is not None) for tag in TAG.findall(text) for m in HREF.finditer(tag)]
    if name.endswith('.js'):      # liên kết do mã tạo ra: xét mọi địa chỉ web viết trong mã, trừ chú thích
        code = re.sub(r'/\*.*?\*/|(?<![:"\'])//[^\n]*', '', text, flags=re.S)
        out += [u for u in URL.findall(code) if not NAMESPACE.match(u)]
    return out


# Phép thử của chính bộ quét
for bad in ('<a href="https://tipitaka.lk">x</a>', "<a class=k\n href='http://suttacentral.net/dn1'>x</a>", '<A HREF=https://a.b/c>x</A>', '<a href="//tipitaka.lk">x</a>',
            '<a href="https://dhammaware.org.evil.com/">x</a>', '<a href="https://xdhammaware.org/">x</a>', '<a href="https://dhammaware.org@evil.com/">x</a>',
            '<a href="vi/" data-en-href="https://a.b/">x</a>', '<a href="&#104;ttps://a.b/">x</a>', '<a href="mailto:a@b.c">x</a>',
            '<a href="https://www.facebook.com/profile.php?id=1">x</a>'):
    assert any(map(outside, links('x.html', bad))), bad
for good in ('<a href="https://dhammaware.org/dpt/kp1/">x</a>', '<a href="https://tipitaka.dhammaware.org/">x</a>', '<a href="../privacy.html#k1">x</a>', '(tipitaka.lk, pitaka.lk · CC BY-ND 4.0)'):
    assert not any(map(outside, links('x.html', good))), good
assert any(map(outside, links('x.js', 'a.href = "https://tipitaka.lk/" + id;')))
assert not any(map(outside, links('x.js', 'n("http://www.w3.org/2000/svg"); // xem https://a.b/c')))

bad, kept, count = [], Counter(), 0
for folder, _, names in os.walk(os.path.join(ROOT, 'site')):
    for name in sorted(names):
        if name.endswith(BINARY):
            continue
        count += 1
        path = os.path.join(folder, name)
        with open(path, encoding='utf-8') as f:
            found = links(name, f.read())
        for url in found:
            if outside(url):
                bad.append('%s: %s' % (os.path.relpath(path, ROOT), url))
            elif re.match(r'(?:https?:)?//|mailto:', url, re.I):
                kept[url] += 1
# Gỡ liên kết nhưng tên trang nguồn phải còn bằng chữ, ở mục 4 Chính sách (dòng ở trang đọc: test_tamtang_build_page.py)
for page, credit in (('vi', 'Tỳ khưu Indacanda (tamtangpaliviet.net)'), ('en', 'Bhikkhu Indacanda (tamtangpaliviet.net)')):
    with open(os.path.join(ROOT, 'site', page, 'privacy.html'), encoding='utf-8') as f:
        part = f.read().split('<h2>4. ')[1].split('<h2>')[0]
    assert credit in part, 'Chính sách mục 4 thiếu tên trang nguồn: ' + page
if bad:
    print('LỖI: %d liên kết trỏ ra ngoài dhammaware.org' % len(bad))
    print('\n'.join('- ' + x for x in bad[:20]))
    sys.exit(1)
if '--list' in sys.argv:
    for url, n in sorted(kept.items()):
        print('%4d  %s' % (n, url))
print('ĐẠT (%d tệp, không có liên kết ra ngoài; %d liên kết trong DhammaWare)' % (count, sum(kept.values())))
