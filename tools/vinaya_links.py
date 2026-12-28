# Bảng nối hai chiều giữa trang Pāli BJT (/pali/bjt/vinaya/) và trang bản dịch Việt (/vi/vinaya/) của Tạng Luật.
# Chỉ nối ở nơi ánh xạ chắc chắn; không đoán. Không sửa chữ nào của kinh hay của lời dịch, chỉ thêm liên kết.
# Tập 1 đến 3: mã bài Pāli (mã đơn vị trong data/pali/pages-bjt.json) đổi sang đường số in của bản Việt, rồi kiểm bản Việt có thật.
# Tập 4 đến 9 (Đại Phẩm, Tiểu Phẩm, Tập Yếu): hai bên chia bài khác nhau và có 15 bài lệch số, nên KHÔNG nối theo số.
# Bảng lập từ tệp xếp data/bjt/align/ (mỗi mục BJT thuộc hàng nào của bài Việt nào); nguồn BJT đổi mà tệp xếp đã refresh thì bảng tự theo.
# Chạy kiểm: python3 -I tools/test_vinaya_links.py
import bisect
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_volume_outline as outline

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VI_DATA = 'data/tamtangpaliviet/vinaya'
PAGES = 'data/pali/pages-bjt.json'
UNITS = 'data/pali/units-bjt.json'
ALIGN = 'data/bjt/align'

# Bài Việt mở đầu bằng một dòng tựa mà BJT đặt ở cuối bài trước ("samathabhedo", ngay trên "6. pariyāyavāro"): coi như bắt đầu ở bài Pāli ghi đây
STARTS_AT = {'pv-4-6': 'vp-pv-4-6'}

# Một liên kết từ trang Pāli sang bản Việt. row: hàng cần tới trong bài Việt ('k16'), None là đầu bài;
# place: chỗ bài Việt bắt đầu giữa bài Pāli (trang sách, thứ tự mục), None là ngay đầu bài Pāli hoặc đầu trang web
Link = collections.namedtuple('Link', 'vi row place')

# Bài mà quy tắc số không bắt được, mỗi dòng có lý do:
EXCEPTIONS = {
    # Aniyata thứ nhì: bản Việt đặt mã riêng bu-vb-ay2 (bài mẫu đầu tiên của dự án)
    'vp-prj-4-2': 'bu-vb-ay2',
    # Pārājika thứ nhất gồm bốn bài nhỏ ở BJT (Sudinnabhāṇavāra ...); bản Việt là một bài, nên cả bốn nối vào bài ấy
    'vp-prj-2-1-2': 'bu-vb-2-1', 'vp-prj-2-1-3': 'bu-vb-2-1', 'vp-prj-2-1-4': 'bu-vb-2-1',
    # Pavāraṇa thứ nhất (BJT 6. 4. 5.): nguồn Việt in trùng số 6. 4. 4., nên bài này mang hậu tố -b (xem num_path trong tamtang_build_vi_pages.py)
    'vp-pct-1-1-4-5': 'bu-vb-6-4-4-b',
    # Ni pācittiya 8 đến 10: BJT in một bài "4. 9. 8–10."; bản Việt cũng gộp ba điều vào bài bi-vb-4-9-8
    'vp-pct-2-4-9-8': 'bi-vb-4-9-8',
}


def _read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


def vi_ids(root=ROOT):
    """Mã các bài bản Việt của hai bộ phân tích giới (tỳ khưu, tỳ khưu ni), theo tên tệp dữ liệu."""
    folder = os.path.join(root, VI_DATA)
    return {n[:-5] for n in os.listdir(folder) if re.fullmatch(r'(?:bu|bi)-vb-(?:\d+(?:-\d+){0,2}(?:-b)?|ay2)\.json', n)}


def vi_of_unit(unit, ids):
    """Mã bài Việt ứng với một mã bài BJT, hoặc None khi chưa chắc (bài của bộ khác, hoặc bản Việt không có)."""
    if unit in EXCEPTIONS:
        return EXCEPTIONS[unit] if EXCEPTIONS[unit] in ids else None
    parts = unit.split('-')
    if parts[:2] == ['vp', 'prj']:
        book, path = 'bu', parts[2:]
    elif parts[:3] == ['vp', 'pct', '1']:
        book, path = 'bu', [str(int(parts[3]) + 5)] + parts[4:]      # Pācittiya BJT: phần 1 là chương 6, 2 là 7, 3 là 8 của bản Việt
    elif parts[:3] == ['vp', 'pct', '2']:
        book, path = 'bi', parts[3:]
    else:
        return None
    # BJT thêm "-1" cuối ở bài một mình trong nhóm (vp-prj-3-5-1 là 3. 5.); bản Việt không có số ấy
    for tail in (path, path[:-1] if len(path) > 1 and path[-1] == '1' else None):
        if tail and '%s-vb-%s' % (book, '-'.join(tail)) in ids:
            return '%s-vb-%s' % (book, '-'.join(tail))
    return None


def tables(root=ROOT):
    """(mã bài BJT -> (mã trang, mã bài Việt), mã bài Việt -> (mã trang, mã bài BJT đầu tiên)). Chỉ các bài Tạng Luật có đủ hai phía."""
    ids = vi_ids(root)
    pali, back = {}, {}
    for page in _read(PAGES)['pages']:
        if page.get('pitaka') != 'vinaya':
            continue
        for unit in page['units']:
            vi = vi_of_unit(unit, ids)
            if vi:
                pali[unit] = (page['id'], vi)
                back.setdefault(vi, (page['id'], unit))
    return pali, back


def volume_tables(root=ROOT):
    """Tập 4 đến 9: ((mã trang, mã bài BJT) -> [Link] theo thứ tự lời kinh, mã bài Việt -> (mã trang, neo)).
    Neo là mã bài BJT khi bài Việt bắt đầu ở đầu bài ấy hoặc đầu trang web; bắt đầu giữa bài thì neo mang mã bài Việt."""
    def read(path):
        with open(os.path.join(root, path), encoding='utf-8') as f:
            return json.load(f)
    pages = collections.defaultdict(list)      # mã bài BJT -> [(chỗ trang web bắt đầu, mã trang)]
    for page in read(PAGES)['pages']:
        for unit in page['units'] if page.get('pitaka') == 'vinaya' else ():
            pages[unit].append((tuple(page['from'][1:]) if 'from' in page else (0, 0), page['id']))
    starts = collections.defaultdict(list)      # tệp BJT -> [(chỗ bắt đầu, mã bài BJT)]
    for unit in read(UNITS)['units']:
        if unit['id'] in pages:
            starts[unit['start'][0]].append((tuple(unit['start'][1:]), unit['id']))
    owner = collections.defaultdict(dict)      # tệp BJT -> {thứ tự mục: (mã bài Việt, hàng chứa chữ đầu của mục, có phải hàng đầu bài)}
    for name in os.listdir(os.path.join(root, ALIGN)):
        if not re.match(r'(?:mv|cv|pv)-', name):
            continue
        data = read(ALIGN + '/' + name)
        opening = next(iter(data['rows']))
        for row, spans in data['rows'].items():
            for block, first, _, _ in spans:
                if first == 0:
                    owner[os.path.basename(data['bjt'])[:-5]][block] = (data['text_id'], row, row == opening)
    pali, back = collections.defaultdict(list), {}
    for name in owner:
        places = [(sheet['pageNum'], k) for sheet in read('data/pali/bjt/%s.json' % name)['pages'] for k in range(len(sheet['entries']))]
        starts[name].sort()
        before = None
        for block, (vi, row, opening) in sorted(owner[name].items()):
            place = places[block]
            unit = starts[name][bisect.bisect_right(starts[name], (place, '~')) - 1][1]
            page = pages[unit][bisect.bisect_right(pages[unit], (place, '~')) - 1][1]
            here = pali[page, unit]
            if vi in STARTS_AT and unit != STARTS_AT[vi]:
                continue
            if not here:      # đầu bài Pāli, hoặc đầu trang web của bài bị cắt
                here.append(Link(vi, None if opening or vi in STARTS_AT else row, None))
                back.setdefault(vi, (page, unit))
            elif vi != before:
                here.append(Link(vi, None, place))
                back.setdefault(vi, (page, vi))
            before = vi
    return dict(pali), back


_CACHE = {}


def cached():
    if not _CACHE:
        _CACHE['t'], _CACHE['v'] = tables(), volume_tables()
    return _CACHE


def title_of(vi_id):
    """Tên bài Việt (tập 4 đến 9), như tên ở đầu trang của bài ấy."""
    return outline.heading(_read('%s/%s.json' % (VI_DATA, vi_id)))[1]


def links_of(page, unit):
    """Dùng ở trang Pāli: [Link] sang các bài Việt của một bài BJT trên một trang web; chưa chắc thì danh sách rỗng."""
    hit = cached()['t'][0].get(unit)
    return [Link(hit[1], None, None)] if hit else cached()['v'][0].get((page, unit), [])


def pali_for_vi(vi_id):
    """Dùng ở trang Việt: (mã trang, neo) của một bài Việt, hoặc None."""
    return cached()['t'][1].get(vi_id) or cached()['v'][1].get(vi_id)
