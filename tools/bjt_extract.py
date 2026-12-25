# Dựng khung JSON "bjt" cho một khoảng văn bản từ bản gốc Sinhala đã chép ở data/bjt/source/.
# Thứ tự (PLAN mục 6): chuyển chữ cả chuỗi còn dấu → tách dấu riêng ở bản Sinhala và bản La-tinh → tính vị trí trên chuỗi sạch.
# Bất biến: tr(native[:native_offset]) == latin[:latin_offset].
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data', 'bjt', 'source')

# Bốn bài mẫu của cổng P1. start/end là (số trang, chỉ số mục); end loại trừ. Tệp, bài Việt tương ứng ghi sẵn.
SAMPLES = {
    'bu-vb-ay2': {'file': 'vp-prj-4', 'start': (490, 6), 'end': (498, 0), 'vi': 'bu-vb-ay2', 'note': 'Aniyata 2'},
    'bu-vb-1': {'file': 'vp-prj', 'start': (2, 3), 'end': (28, 0), 'vi': 'bu-vb-1', 'note': 'bài dài: chương Verañjā'},
    'bu-vb-vinitavatthu-1': {'file': 'vp-prj', 'start': (126, 0), 'end': (127, 0), 'vi': None, 'note': 'bài nhiều kệ: Vinītavatthu (không có bài Việt tương ứng trong kho)'},
    'bi-vb-1-1': {'file': 'vp-pct-2', 'start': (2, 3), 'end': (12, 4), 'vi': 'bi-vb-1-1', 'note': 'Bhikkhunī: Pārājika thứ nhất'},
}

_PARA = re.compile(r'^\s*(?:\*\*)?(\d+)\.')
_NOTE = re.compile(r'\{([^}]*)\}')
RULES = {'<hr/>', '------------'}  # vạch ngăn trình bày, đứng riêng một mục, không phải chữ
_FOREIGN = re.compile(r'[A-Za-z<>/]+')


def content_hash(native):
    return hashlib.sha256(native.encode('utf-8')).hexdigest()


def load_raw(name):
    path = os.path.join(SRC, name + '.json')
    with open(path, 'rb') as f:
        raw = f.read()
    return json.loads(raw.decode('utf-8')), hashlib.sha256(raw).hexdigest()


def iter_range(doc, start, end):
    # Liệt kê (trang, chỉ số mục, mục, trang-đối-tượng) trong [start, end).
    for p in doc['pages']:
        for i, e in enumerate(p['pali']['entries']):
            key = (p['pageNum'], i)
            if start <= key < end:
                yield p, i, e


def bold_spans(marks):
    # marks: [(dấu, vị trí)]; ghép từng cặp ** thành đoạn đậm. Trả về (đoạn, lỗi).
    stars = [pos for m, pos in marks if m == '**']
    if len(stars) % 2:
        return [], 'số dấu ** lẻ'
    return [[stars[i], stars[i + 1]] for i in range(0, len(stars), 2)], None


def process_text(raw, anomalies, where):
    # Trả về native, latin, danh sách dấu ghi chú (marker, vị trí native, vị trí latin), đoạn đậm native và latin, joiners.
    native_marked, joiners = T.split_joiners(raw)
    for pos, ch in T.orphan_signs(native_marked):
        anomalies.append((where, 'dấu %s (U+%04X) lạc, không có phụ âm đứng trước; giữ nguyên chữ Sinhala trong bản La-tinh' % (ch, ord(ch))))
    latin_marked = T.transliterate(native_marked, strict=True)
    native, nmarks = T.strip_marks(native_marked)
    latin, lmarks = T.strip_marks(latin_marked)
    if [m for m, _ in nmarks] != [m for m, _ in lmarks]:
        anomalies.append((where, 'dấu khác nhau giữa native và latin'))
    # $$ chỉ là dấu trình bày: bỏ khi đứng thành cặp ở hai đầu mục (Sư chốt 23/12/2026); kiểu khác thì báo bất thường để người rà.
    dollars = [pos for m, pos in nmarks if m == '$$']
    if dollars and dollars != [0, len(native)]:
        anomalies.append((where, 'dấu $$ không đứng thành cặp ở hai đầu mục'))
    refs = []
    for (m, npos), (_, lpos) in zip(nmarks, lmarks):
        if m in ('**', '$$'):
            continue
        # bất biến vị trí
        if T.transliterate(native[:npos]) != latin[:lpos]:
            anomalies.append((where, 'lệch vị trí tại ' + str(npos)))
        refs.append({'ref': m[1:-1], 'native_offset': npos, 'latin_offset': lpos})
    nb, err = bold_spans(nmarks)
    lb, err2 = bold_spans(lmarks)
    if err or err2:
        anomalies.append((where, err or err2))
    bold = [{'native': a, 'latin': b} for a, b in zip(nb, lb)]
    for m in _FOREIGN.finditer(native):
        anomalies.append((where, 'chữ ngoài Sinhala trong nguồn, giữ nguyên: ' + m.group(0)))
    return native, latin, refs, bold, joiners


def split_footnote(text):
    m = re.match(r'^\s*(\*|\d+)\.\s*(.*)$', text, re.S)
    if not m:
        return None, text
    return m.group(1), m.group(2)


def build(text_id, spec, commit, today=None):
    doc, sha = load_raw(spec['file'])
    anomalies = []
    blocks = []
    footnotes = []
    fn_ids = {}  # (trang, dấu) -> mã
    pages = []
    ordinals = {}
    for p, i, e in iter_range(doc, spec['start'], spec['end']):
        page = p['pageNum']
        if page not in pages:
            pages.append(page)
            # Mã chú thích: p<trang>-<thứ tự trong trang>.
            for k, fn in enumerate(p['pali'].get('footnotes', []), 1):
                marker, body = split_footnote(fn['text'])
                fid = 'p%d-%d' % (page, k)
                native, latin, _, _, _ = process_text(body, anomalies, fid)
                if marker is None:
                    anomalies.append((fid, 'chú thích không có số ở đầu'))
                fn_ids.setdefault((page, marker), fid)
                footnotes.append({'id': fid, 'marker': marker, 'page': page, 'native': native, 'latin': latin})
                ordinals[fid] = k
    for p, i, e in iter_range(doc, spec['start'], spec['end']):
        page = p['pageNum']
        where = 'p%d/%d' % (page, i)
        # mục chỉ có đúng vạch ngăn thì bỏ (Sư chốt 23/12/2026); thẻ lẫn trong chữ hoặc kiểu khác thì process_text báo bất thường.
        if e['text'] in RULES:
            continue
        if not e['text'].strip('-– '):
            anomalies.append((where, 'mục không có chữ: %r' % e['text']))
        native, latin, refs, bold, joiners = process_text(e['text'], anomalies, where)
        for r in refs:
            fid = fn_ids.get((page, r['ref']))
            if fid is None:
                anomalies.append((where, 'dấu ghi chú {%s} không có chú thích cùng trang' % r['ref']))
            r['ref'] = fid
        m = _PARA.match(native)
        b = {
            'source_pos': {'page': page, 'entry': i},
            'type': e['type'],
            'level': e.get('level'),
            'para_no': int(m.group(1)) if (m and e['type'] == 'paragraph') else None,
            'native': native,
            'latin': latin,
            'content_hash': content_hash(native),
            'note_refs': refs,
            'bold': bold,
        }
        if joiners:
            b['joiners'] = joiners
        blocks.append(b)
    out = {
        'schema_version': 1,
        'edition': 'bjt',
        'script': 'sinhala',
        'text_id': text_id,
        'source': {'repo': 'pathnirvana/tipitaka.lk', 'file': spec['file'] + '.json', 'commit': commit, 'sha256': sha, 'pages': pages},
        'transliteration': {
            'table': T.TABLE_VERSION, 'table_sha256': T.table_sha256(), 'niggahita': 'ṃ',
            'capitalization': 'none', 'unicode': 'NFC, code point',
        },
        'footnotes': footnotes,
        'blocks': blocks,
    }
    return out, anomalies


def dump(obj, path):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write('\n')
