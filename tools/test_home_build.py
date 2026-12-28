# Kiểm hai khối do home_build.py dựng ở Trang chủ: khớp cây thư mục, liên kết trúng bài, mỗi nút (i) có lời giải thích.
# Chạy: python3 tools/test_home_build.py
import os
import re
import sys
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import home_build as h  # noqa: E402

# Cách đếm: trang "(tiếp)" không phải một bài riêng
assert h.count_texts({'c': [{'i': 'a-1'}, {'i': 'a-1--2'}, {'c': [{'p': 'b', 's': 'k1'}, {'i': 'b-2'}]}]}) == 3
assert h.first_text({'c': [{'c': [{'p': 'x-1', 's': 'k1'}]}]}) == 'x-1'

data = h.coverage()
assert sum(data['nikaya'].values()) == data['bjt']['sutta']
assert set(data['nikaya']) == {n[2] for n in h.NIKAYAS} | {'Khuddaka Nikāya'}
assert len(data['pali_only']) + len(h.BOOKS) == len(data['khuddaka'])

for lang in ('vi', 'en'):
    folder = os.path.join(h.SITE, lang)
    with open(os.path.join(folder, 'index.html'), encoding='utf-8') as f:
        page = f.read()
    assert h.build(lang, page, data) == page, lang + ': Trang chủ chưa khớp cây thư mục, chạy python3 tools/home_build.py'
    blocks = ''.join(re.findall(r'<!-- home_build: \w+ -->(.*?)<!-- /home_build: \w+ -->', page, re.S))
    ids = re.findall(r'\bid="([^"]+)"', page)
    assert len(ids) == len(set(ids)), lang + ': trùng id'
    for key in re.findall(r'aria-controls="(i-[^"]+)"', page):
        assert 'class="itip" id="%s" hidden' % key in page, (lang, key)
    for href in re.findall(r'href="([^"]+)"', blocks):
        url = urlsplit(href)
        if url.netloc:
            assert url.netloc == 'dhammaware.org' and url.path.startswith('/dpt/'), href
            continue
        path = os.path.normpath(os.path.join(folder, url.path))
        assert os.path.isfile(path), (lang, href)
        if url.fragment:      # mục lục phải có đúng bài hoặc đúng tạng mà liên kết trỏ tới
            with open(path, encoding='utf-8') as f:
                contents = f.read()
            target = url.fragment.split('~')
            assert ('/%s.html' % target[0] if len(target) > 1 else 'id="%s"' % target[0]) in contents, (lang, href)
        assert ('lang=en' in url.query) == (lang == 'en' and '/pali/' in path), (lang, href)
    assert blocks.count('data-scope=') == 3 and blocks.count('class="card"') == 4
    commentary = blocks[blocks.rindex('<div class="card"'):]
    assert '<a ' not in commentary, 'ô Chú giải chưa có dữ liệu thì không được có liên kết'
print('Trang chủ: đạt (%d bài BJT, %d liên kết mỗi trang)' % (sum(data['bjt'].values()), len(re.findall('href=', blocks))))
