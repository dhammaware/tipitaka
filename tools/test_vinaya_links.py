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
# Quy tắc số chỉ dùng cho tập 1 đến 3: bộ khác phải trả None (tập 4 đến 9 có bảng riêng, kiểm ở dưới), và Pāṭidesanīya ni thứ 2 đến 8 (bản Việt không có bài riêng)
assert L.vi_of_unit('vp-mv-1', ids) is None and L.vi_of_unit('vp-cv-1-2', ids) is None and L.vi_of_unit('vp-pv-1-1-1', ids) is None
assert L.vi_of_unit('vp-pct-2-5-2', ids) is None
# Số lượng đã đối chiếu tay với số in trong sách (25/12/2026): 347 bài Pāli có bản Việt, 344 bài Việt có chữ Pāli
assert (len(to_vi), len(to_pali)) == (347, 344), (len(to_vi), len(to_pali))
# Chương mở đầu của bản Việt (không có bài Pāli riêng) không bị nối nhầm
assert not any(v in to_pali for v in ('bu-vb-3', 'bu-vb-6', 'bi-vb-4'))

# Tập 4 đến 9: bảng lập từ tệp xếp. Số đếm theo khảo sát 28/12/2026: 293 bài Pāli (vp-mv-1 trên hai trang web) với 285 bài Việt, 41 nút đặt giữa bài
by_page, by_text = L.volume_tables()
assert {v for v in by_text} == {n[:-5] for n in os.listdir(os.path.join(ROOT, L.ALIGN)) if re.match('(?:mv|cv|pv)-', n)} and len(by_text) == 285
assert len(by_page) == 294 and len({u for _, u in by_page}) == 293
every = [(page, unit, x) for (page, unit), links in by_page.items() for x in links]
marks = [(page, unit, x) for page, unit, x in every if x.place]
assert len(marks) == 41 and all(by_text[x.vi] == (page, x.vi) for page, _, x in marks)
assert all(links[0].place is None and all(x.place for x in links[1:]) for links in by_page.values())
assert {x.vi for _, _, x in every} == set(by_text)


def vi_of(page, unit):
    return [(x.vi, x.row) for x in by_page[page, unit]]


assert vi_of('vp-cv-8-1', 'vp-cv-8-4') == [('cv-8-5', None)] and by_text['pv-10-8'][1] == 'vp-pv-10-6'      # bài lệch số: nối theo lời kinh, không theo số
assert [v for v, _ in vi_of('vp-mv-1--2', 'vp-mv-1')] == ['mv-1-%d' % n for n in range(6, 11)] and by_text['mv-1-6'] == ('vp-mv-1--2', 'vp-mv-1')
assert vi_of('vp-cv-9-2', 'vp-cv-9-2') == [('cv-9-1', 'k16'), ('cv-9-2', None)] and vi_of('vp-cv-4-8-2', 'vp-cv-4-8-2') == [('cv-4-9', 'k22')]
assert vi_of('vp-pv-4-0', 'vp-pv-4-5') == [('pv-4-5', None)] and vi_of('vp-pv-4-0', 'vp-pv-4-6') == [('pv-4-6', None)]      # dòng "samathabhedo"
assert vi_of('vp-pv-2-1-4-8', 'vp-pv-2-1-4-8') == [('pv-2-1-4-8', None), ('pv-2-1-4-9', None)]      # nguồn thiếu mã 2-1-4-9
assert not set(by_text) & set(to_pali) and not {u for _, u in by_page} & set(to_vi)
to_pali = {**to_pali, **by_text}

# Mỗi liên kết đã dựng trỏ tới tệp và neo có thật, và hai chiều khớp nhau
pali_seen, vi_seen = {}, {}
units_of = {p['id']: p['units'] for p in L._read(L.PAGES)['pages']}
for path in glob.glob(os.path.join(ROOT, 'site/pali/bjt/vinaya/*.html')):
    text = open(path, encoding='utf-8').read()
    # từng khối nối trên trang, theo thứ tự: đầu mỗi bài một khối, rồi mỗi bài Việt bắt đầu giữa bài một khối
    page, want = os.path.basename(path)[:-5], []
    for unit in units_of[page]:
        links = L.links_of(page, unit)
        want += ([[(x.vi, x.row) for x in links]] if links else []) + [[(x.vi, x.row)] for x in links if x.place]
    blocks = re.findall(r'<div class="xlink(?: many| mark)? ui"(?: id="[^"]+")?>.*?</ul></div>', text)
    got = [[(vi, row or None) for vi, row in re.findall(r'href="\.\./\.\./\.\./vi/vinaya/([^"#]+)\.html(?:#([^"]+))?"', b)] for b in blocks]
    assert got == want and text.count('class="xlink') == len(want), (page, got, want)
    # danh sách nhiều bài phải có nút (i) giải thích
    assert text.count('class="xlink many ui"') == sum(len(b) > 1 for b in got) == text.count('aria-controls="i-vi-'), page
    for vi, row in {x for b in got for x in b}:
        assert os.path.exists(os.path.join(ROOT, 'site/vi/vinaya', vi + '.html')), ('bài Việt không có', vi)
        pali_seen.setdefault(vi, []).append(page)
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
    if vi in by_text:      # bài lấn sang trang Pāli kế tiếp, và đã có phép kiểm chặt hơn ở dưới
        continue
    assert hit * 5 >= len(rows) * 2, ('chữ Pāli không khớp trang được nối', vi, page, hit, len(rows))
    checked += 1
assert checked >= 100, checked


# Tập 4 đến 9: chữ ngay sau neo ở trang Pāli phải là chữ mở đầu của bài Việt (hoặc của hàng được trỏ tới), đọc từ các trang đã dựng
def site(path):
    with open(os.path.join(ROOT, 'site', path), encoding='utf-8') as f:
        return f.read()


def flat(s):
    s = re.sub(r'<sup>.*?</sup>|<a class="fr".*?</a>|<span class="stray ui">.*?</button></span>', '', s)
    return re.sub(r'[\W\d_]', '', html.unescape(re.sub(r'<[^>]+>', '', s))).lower()


def pali_after(text, at):
    return flat(' '.join(re.findall(r'<div class="la"[^>]*>(.*?)</div></div>', text[at:at + 20000], re.S)[:4]))


def pali_from(text, row):
    at = text.index('id="%s"' % row) if row else 0
    return flat(' '.join(re.findall(r'<div class="pl" lang="pi">(.*?)</div><div class="vn"', text[at:], re.S)[:4]))


compared = 0
for page, unit, x in every:
    text = site('pali/bjt/vinaya/%s.html' % page)
    anchor = x.vi if x.place else unit
    assert text.count('id="%s"' % anchor) == 1, (page, anchor)
    here, there = pali_after(text, text.index('id="%s"' % anchor)), pali_from(site('vi/vinaya/%s.html' % x.vi), x.row)
    if x.vi in L.STARTS_AT:
        there = there.replace('samathabhedo', '', 1)
    size = min(len(here), len(there), 40)
    # vp-pv-17-3, vp-pv-17-4 bắt đầu giữa một hàng của bài Việt nên chỉ cần nằm trong hàng ấy
    assert size >= 8 and (here[:size] == there[:size] or unit in ('vp-pv-17-3', 'vp-pv-17-4') and here[:20] in there), (page, anchor, x, here[:60], there[:60])
    compared += 1
assert compared == len(every) == 335, compared
print('ĐẠT')
