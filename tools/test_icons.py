# Kiểm bộ biểu tượng: trang nào cũng khai favicon, apple-touch-icon, og:image; tệp được khai có thật và đúng cỡ.
import glob, os, re, struct
SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
pages = glob.glob(os.path.join(SITE, '**/*.html'), recursive=True)
for p in pages:
    h = open(p, encoding='utf-8').read().split('</head>')[0]
    suffix = '-en' if os.path.relpath(p, SITE).split(os.sep)[0] in ('en', 'zh-hant', 'zh-hans') else ''   # trang tiếng Anh và tiếng Hoa dùng ảnh bản Pāli (chưa có ảnh chữ Hoa)
    for need in ('href="/favicon.ico?v=1"', 'href="/assets/favicon.svg?v=1"', 'href="/apple-touch-icon%s.png?v=1"' % suffix, '/assets/og-image%s.png?v=1' % suffix):
        assert h.count(need) == 1, (p, need)

def png_size(f):
    return struct.unpack('>II', open(os.path.join(SITE, f), 'rb').read(24)[16:24])

for suffix in ('', '-en'):
    assert png_size('apple-touch-icon%s.png' % suffix) == (180, 180)
    assert png_size('assets/og-image%s.png' % suffix) == (1200, 630)
    assert '<text' not in open(os.path.join(SITE, 'assets/seal%s.svg' % suffix), encoding='utf-8').read(), 'chữ trong dấu phải là nét vẽ'
ico = open(os.path.join(SITE, 'favicon.ico'), 'rb').read()
assert sorted(ico[6 + 16 * i] for i in range(struct.unpack('<H', ico[4:6])[0])) == [16, 32, 48]
assert os.path.exists(os.path.join(SITE, '404.html'))
print('ĐẠT: %d trang khai đủ biểu tượng; tệp đúng cỡ' % len(pages))
