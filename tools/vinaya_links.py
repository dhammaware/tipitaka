# Bảng nối hai chiều giữa trang Pāli BJT (/pali/bjt/vinaya/) và trang bản dịch Việt (/vi/vinaya/) của Tạng Luật.
# Chỉ nối ở nơi ánh xạ chắc chắn; không đoán. Không sửa chữ nào của kinh hay của lời dịch, chỉ thêm liên kết.
# Quy tắc: mã bài Pāli (mã đơn vị trong data/pali/pages-bjt.json) đổi sang đường số in của bản Việt, rồi kiểm bản Việt có thật.
# Chạy kiểm: python3 -I tools/test_vinaya_links.py
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VI_DATA = 'data/tamtangpaliviet/vinaya'
PAGES = 'data/pali/pages-bjt.json'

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


_CACHE = {}


def cached():
    if not _CACHE:
        _CACHE['t'] = tables()
    return _CACHE['t']


def vi_for_unit(unit):
    """Dùng ở trang Pāli: mã bài Việt của một bài BJT, hoặc None."""
    hit = cached()[0].get(unit)
    return hit[1] if hit else None


def pali_for_vi(vi_id):
    """Dùng ở trang Việt: (mã trang, mã bài BJT) của một bài Việt, hoặc None."""
    return cached()[1].get(vi_id)
