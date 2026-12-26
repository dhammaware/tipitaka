# Kiểm bảng nối Pāli BJT ↔ bản Việt của Tạng Luật (vinaya_links.py) và các liên kết đã dựng vào site/.
# Chạy: python3 -I tools/test_vinaya_links.py
import glob
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vinaya_links as L

ROOT = L.ROOT
ids = L.vi_ids()
to_vi, to_pali = L.tables()

# Quy tắc số
assert L.vi_of_unit('vp-prj-5-1-2', ids) == 'bu-vb-5-1-2'
assert L.vi_of_unit('vp-prj-3-5-1', ids) == 'bu-vb-3-5'          # BJT thêm -1 cuối ở bài một mình trong nhóm
assert L.vi_of_unit('vp-pct-1-1-1-8', ids) == 'bu-vb-6-1-8'      # Pācittiya BJT phần 1 là chương 6
assert L.vi_of_unit('vp-pct-1-3-7-11', ids) == 'bu-vb-8-7-11'
assert L.vi_of_unit('vp-pct-2-2-1', ids) == 'bi-vb-2-1'
assert L.vi_of_unit('vp-prj-1', ids) == 'bu-vb-1'
# Bài đặc biệt
assert L.vi_of_unit('vp-prj-4-2', ids) == 'bu-vb-ay2'
assert L.vi_of_unit('vp-prj-2-1-1', ids) == 'bu-vb-2-1' and L.vi_of_unit('vp-prj-2-1-4', ids) == 'bu-vb-2-1'
assert L.vi_of_unit('vp-pct-1-1-4-5', ids) == 'bu-vb-6-4-4-b'
assert L.vi_of_unit('vp-pct-2-4-9-8', ids) == 'bi-vb-4-9-8'
# Chưa chắc thì không nối: bộ khác, và Pāṭidesanīya ni thứ 2 đến 8 (bản Việt không có bài riêng)
assert L.vi_of_unit('vp-mv-1', ids) is None and L.vi_of_unit('vp-cv-1-2', ids) is None and L.vi_of_unit('vp-pv-1-1-1', ids) is None
assert L.vi_of_unit('vp-pct-2-5-2', ids) is None
# Số lượng đã đối chiếu tay với số in trong sách (25/12/2026): 347 bài Pāli có bản Việt, 344 bài Việt có chữ Pāli
assert (len(to_vi), len(to_pali)) == (347, 344), (len(to_vi), len(to_pali))
# Chương mở đầu của bản Việt (không có bài Pāli riêng) không bị nối nhầm
assert not any(v in to_pali for v in ('bu-vb-3', 'bu-vb-6', 'bi-vb-4'))

# Mỗi liên kết đã dựng trỏ tới tệp và neo có thật, và hai chiều khớp nhau
pali_seen, vi_seen = {}, {}
for path in glob.glob(os.path.join(ROOT, 'site/pali/bjt/vinaya/*.html')):
    text = open(path, encoding='utf-8').read()
    for vi in re.findall(r'<div class="xlink ui">.*?href="\.\./\.\./\.\./vi/vinaya/([^"]+)\.html"', text):
        assert os.path.exists(os.path.join(ROOT, 'site/vi/vinaya', vi + '.html')), ('bài Việt không có', vi)
        pali_seen.setdefault(vi, []).append(os.path.basename(path)[:-5])
    # số khối nối trên trang bằng số bài có bản Việt
    page = os.path.basename(path)[:-5]
    want = sum(1 for u, (pg, _) in to_vi.items() if pg == page)
    assert text.count('class="xlink ui"') == want, (page, text.count('class="xlink ui"'), want)
for path in glob.glob(os.path.join(ROOT, 'site/vi/vinaya/*.html')):
    vi, text = os.path.basename(path)[:-5], open(path, encoding='utf-8').read()
    links = re.findall(r'<div class="xlink ui">.*?href="\.\./\.\./pali/bjt/vinaya/([^"#]+)\.html#([^"]+)"', text)
    assert len(links) == (vi in to_pali), vi
    for page, unit in links:
        assert to_pali[vi] == (page, unit), (vi, page, unit)
        assert 'id="%s"' % unit in open(os.path.join(ROOT, 'site/pali/bjt/vinaya', page + '.html'), encoding='utf-8').read(), ('neo không có', page, unit)
        vi_seen[vi] = page
assert set(vi_seen) == set(to_pali), set(to_pali) ^ set(vi_seen)
assert set(pali_seen) == set(to_pali), set(to_pali) ^ set(pali_seen)

# Chữ Pāli của trang song ngữ phải có thật ở trang Pāli được nối tới (bài Pārājika thứ nhất trải trên bốn trang Pāli nên đối chiếu cả bốn)
def plain(s):
    return re.sub(r'[^\w ]', '', re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).lower())
checked = 0
ratios = []
for vi, (page, unit) in to_pali.items():
    rows = [plain(x) for x in re.findall(r'<div class="pl" lang="pi">(.*?)</div><div class="vn"', open(os.path.join(ROOT, 'site/vi/vinaya', vi + '.html'), encoding='utf-8').read())]
    rows = [r for r in rows if r.strip()]
    if not rows:
        continue
    pages = ['vp-prj-2-1-%d' % n for n in (1, 2, 3, 4)] if vi == 'bu-vb-2-1' else [page]
    body = ' '.join(plain(open(os.path.join(ROOT, 'site/pali/bjt/vinaya', p + '.html'), encoding='utf-8').read()) for p in pages)
    hit = sum(1 for r in rows if ' '.join(r.split()[:6]) in body)
    ratios.append(hit / len(rows))
    assert hit * 5 >= len(rows) * 2, ('chữ Pāli không khớp trang được nối', vi, page, hit, len(rows))
    checked += 1
assert checked >= 100, checked
print('ĐẠT')
