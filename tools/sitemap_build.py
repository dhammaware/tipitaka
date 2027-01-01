# Sinh site/sitemap.xml từ mọi trang không mang noindex. Địa chỉ không đuôi .html vì Cloudflare chuyển hướng bản có đuôi.
# Chạy: python3 tools/sitemap_build.py (ghi lại), thêm --check để chỉ so.
import os
import sys
from xml.sax.saxutils import escape

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
BASE = 'https://tipitaka.dhammaware.org/'


def url_of(rel):
    rel = rel[:-len('.html')]
    if rel == 'index' or rel.endswith('/index'):
        rel = rel[:-len('index')]
    return BASE + rel


def urls():
    found = []
    for root, _, files in os.walk(SITE):
        for name in files:
            if not name.endswith('.html'):
                continue
            path = os.path.join(root, name)
            with open(path, encoding='utf-8') as f:
                if 'content="noindex' in f.read():
                    continue
            found.append(url_of(os.path.relpath(path, SITE).replace(os.sep, '/')))
    return sorted(found)


def build():
    rows = ''.join('<url><loc>%s</loc></url>\n' % escape(u) for u in urls())
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + rows + '</urlset>\n')


def main():
    path, new = os.path.join(SITE, 'sitemap.xml'), build()
    if '--check' in sys.argv:
        with open(path, encoding='utf-8') as f:
            if f.read() != new:
                sys.exit('site/sitemap.xml đã cũ: chạy python3 tools/sitemap_build.py')
    else:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new)
    print('sitemap:', new.count('<loc>'), 'địa chỉ')


if __name__ == '__main__':
    main()
