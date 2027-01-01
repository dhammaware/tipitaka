# Xếp chữ BJT theo hàng bản dịch Việt, từng lô một phẩm (đặc tả nạp BJT Bản 2, mục 4, 5 và 7).
# Chỉ ghi dữ liệu trong data/bjt/; không dựng trang, không đụng data/bjt/PUBLISH.txt.
# Chạy: python3 tools/bjt_align.py nissaggiya-1          (dựng lại tệp bài, tệp xếp và bảng rà của một lô)
#       python3 tools/bjt_align.py --show bu-vb-5-2-1    (in hai cột để rà)
import collections
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_extract as X

ROOT = X.ROOT
RATIO = 2.0     # số chữ Việt trên một chữ Pāli, đo trên Aniyata 2
ODD = 2.2       # hàng có tỷ lệ độ dài lệch quá mức này so với RATIO thì gắn cờ

# start, end: khoảng liền của cả lô trong nguồn (trang, mục), end loại trừ. sections: mã bài -> mã mục đứng giữa dòng,
# hoặc (trang, mục) khi nguồn không đánh số chương.
# review None: chưa được duyệt; chỉ ghi khi Sư đã duyệt lô. scope: phần Sư và Gemini đã rà tận nơi, nếu không phải cả bảng.
Batch = collections.namedtuple('Batch', 'title file start end sections review note')
# Các lô nghiệm thu ngày 23/12/2026: chỉ ghi đúng phần đã rà
REVIEW_1223 = {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-23', 'scope': 'bảng đối chiếu của lô'}
NOTE_1223 = ('máy xếp, TK1 đọc đầu và cuối mọi hàng và đọc trọn hàng có cờ, '
             'Sư và Gemini nghiệm thu bảng đối chiếu (23/12/2026).')
# Lô chưa nghiệm thu: review None, tệp xếp ghi "chờ duyệt", không thêm vào PUBLISH.txt
NOTE_PENDING = 'máy xếp, đã đọc đầu và cuối mọi hàng, đọc trọn phần Pāli của các hàng có cờ; chờ duyệt.'
BATCHES = {
    'nissaggiya-1': Batch(
        'lô Nissaggiya phẩm 1 (Cīvaravagga)', 'vp-prj-4', (498, 0), (554, 0),
        dict([('bu-vb-5', '5.')] + [('bu-vb-5-1-%d' % n, '5. 1. %d.' % n) for n in range(1, 11)]),
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22',
         'scope': '13 hàng xếp tay'},
        'Lô Nissaggiya phẩm 1: máy xếp, TK1 đọc từng hàng, Sư và Gemini rà 13 hàng xếp tay (22/12/2026).'),
    'nissaggiya-2': Batch(
        'lô thử Nissaggiya phẩm 2 (Kosiyavagga)', 'vp-prj-4', (554, 0), (592, 0),
        {'bu-vb-5-2-%d' % n: '5. 2. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô thử Nissaggiya phẩm 2: máy xếp, Sư và Gemini đã rà 166 hàng (22/12/2026).'),
    'nissaggiya-3': Batch(
        'lô Nissaggiya phẩm 3 (Pattavagga)', 'vp-prj-4', (592, 0), (642, 0),
        {'bu-vb-5-3-%d' % n: '5. 3. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22',
         'scope': 'ba chỗ nghi lỗi nguồn BJT'},
        'Lô Nissaggiya phẩm 3: máy xếp, TK1 đọc từng hàng, Sư và Gemini rà ba chỗ nghi lỗi nguồn (22/12/2026).'),
    'sekhiya-1': Batch(
        'lô Sekhiya phẩm 1 (Parimaṇḍalavagga)', 'vp-pct-1-2', (488, 0), (496, 0),
        dict([('bu-vb-8', '8.')] + [('bu-vb-8-1-%d' % n, '8. 1. %d.' % n) for n in range(1, 11)]),
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 1: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 74 hàng (22/12/2026).'),
    'sekhiya-2': Batch(
        'lô Sekhiya phẩm 2 (Ujjagghikavagga)', 'vp-pct-1-2', (496, 0), (504, 0),
        {'bu-vb-8-2-%d' % n: '8. 2. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 2: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 71 hàng (22/12/2026).'),
    'sekhiya-3': Batch(
        'lô Sekhiya phẩm 3 (Khambhakatavagga)', 'vp-pct-1-2', (504, 0), (512, 0),
        {'bu-vb-8-3-%d' % n: '8. 3. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 3: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 71 hàng (22/12/2026).'),
    'sekhiya-4': Batch(
        'lô Sekhiya phẩm 4 (Sakkaccavagga)', 'vp-pct-1-2', (512, 0), (522, 0),
        {'bu-vb-8-4-%d' % n: '8. 4. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 4: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 75 hàng (22/12/2026).'),
    'sekhiya-5': Batch(
        'lô Sekhiya phẩm 5 (Kabaḷavagga)', 'vp-pct-1-2', (522, 0), (530, 0),
        {'bu-vb-8-5-%d' % n: '8. 5. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 5: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 71 hàng (22/12/2026).'),
    'sekhiya-6': Batch(
        'lô Sekhiya phẩm 6 (Surusuruvagga)', 'vp-pct-1-2', (530, 0), (542, 0),
        {'bu-vb-8-6-%d' % n: '8. 6. %d.' % n for n in range(1, 11)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 6: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 82 hàng (22/12/2026).'),
    'sekhiya-7': Batch(
        'lô Sekhiya phẩm 7 (Pādukavagga)', 'vp-pct-1-2', (542, 0), (557, 0),
        {'bu-vb-8-7-%d' % n: '8. 7. %d.' % n for n in range(1, 16)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô Sekhiya phẩm 7: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 137 hàng (22/12/2026).'),
    'patidesaniya': Batch(
        'lô chương 7 (Pāṭidesanīya)', 'vp-pct-1-2', (464, 0), (488, 0),
        dict([('bu-vb-7', (464, 0))] + [('bu-vb-7-%d' % n, '7. %d.' % n) for n in range(1, 5)]),
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô chương 7 Pāṭidesanīya: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 100 hàng (22/12/2026).'),
    'adhikaranasamatha': Batch(
        'lô chương 9 (Adhikaraṇasamatha) và phần kết Phân tích giới Tỳ khưu', 'vp-pct-1-2', (558, 0), (559, 0),
        {'bu-vb-9': (558, 0)},
        {'status': 'đã duyệt', 'by': 'Sư và Gemini', 'date': '2026-12-22'},
        'Lô chương 9 Adhikaraṇasamatha: máy xếp, TK1 đọc từng hàng, Sư và Gemini đã rà 9 hàng (22/12/2026).'),
    'veranja': Batch(
        'lô chương 1 (Verañjakaṇḍa)', 'vp-prj', (2, 0), (28, 0),
        {'bu-vb-1': (2, 0)}, REVIEW_1223,
        'Lô chương 1 Verañjā: ' + NOTE_1223),
    'parajika-1': Batch(
        'lô chương 2 (Pārājika), phần mở đầu và điều thứ nhất', 'vp-prj', (28, 0), (94, 3),
        {'bu-vb-2': (28, 0), 'bu-vb-2-1': (28, 3)}, REVIEW_1223,
        'Lô Pārājika 1: ' + NOTE_1223),
    'parajika-2': Batch(
        'lô chương 2 (Pārājika), điều thứ nhì', 'vp-prj', (94, 3), (150, 4),
        {'bu-vb-2-2': (94, 3)}, REVIEW_1223,
        'Lô Pārājika 2: ' + NOTE_1223),
    'parajika-3': Batch(
        'lô chương 2 (Pārājika), điều thứ ba', 'vp-prj-2-3', (152, 0), (192, 2),
        {'bu-vb-2-3': (152, 0)}, REVIEW_1223,
        'Lô Pārājika 3: ' + NOTE_1223),
    'parajika-4': Batch(
        'lô chương 2 (Pārājika), điều thứ tư và phần kết chương', 'vp-prj-2-3', (192, 2), (256, 0),
        {'bu-vb-2-4': (192, 2)}, REVIEW_1223,
        'Lô Pārājika 4: ' + NOTE_1223),
    'sanghadisesa-1-3': Batch(
        'lô chương 3 (Saṅghādisesa), phần mở đầu và ba điều đầu', 'vp-prj-3', (256, 0), (330, 0),
        dict([('bu-vb-3', (256, 0))] + [('bu-vb-3-%d' % n, '3. %d.' % n) for n in range(1, 4)]), REVIEW_1223,
        'Lô Saṅghādisesa 1 đến 3: ' + NOTE_1223),
    'sanghadisesa-4-5': Batch(
        'lô chương 3 (Saṅghādisesa), điều 4 và 5', 'vp-prj-3-4', (330, 0), (374, 4),
        {'bu-vb-3-4': (330, 0), 'bu-vb-3-5': '3. 5.'}, REVIEW_1223,
        'Lô Saṅghādisesa 4 và 5: ' + NOTE_1223),
    'sanghadisesa-6-7': Batch(
        'lô chương 3 (Saṅghādisesa), điều 6 và 7', 'vp-prj-3-4', (374, 4), (416, 0),
        {'bu-vb-3-6': (374, 4), 'bu-vb-3-7': '3. 7.'}, REVIEW_1223,
        'Lô Saṅghādisesa 6 và 7: ' + NOTE_1223),
    'sanghadisesa-8-13': Batch(
        'lô chương 3 (Saṅghādisesa), điều 8 đến 13 và kết chương', 'vp-prj-3-4', (416, 0), (483, 0),
        dict([('bu-vb-3-8', (416, 0))] + [('bu-vb-3-%d' % n, '3. %d.' % n) for n in range(9, 14)]), REVIEW_1223,
        'Lô Saṅghādisesa 8 đến 13: ' + NOTE_1223),
    'aniyata-1': Batch(
        'lô chương 4 (Aniyata), phần mở đầu và điều thứ nhất', 'vp-prj-4', (484, 0), (490, 6),
        {'bu-vb-4': (484, 0), 'bu-vb-4-1': '4. 1.'}, None, 'Lô Aniyata 1: ' + NOTE_PENDING),
    'pacittiya-1': Batch(
        'lô Pācittiya phẩm 1 (Musāvādavagga)', 'vp-pct', (2, 0), (106, 0),
        dict([('bu-vb-6', (2, 0))] + [('bu-vb-6-1-%d' % n, '6. 1. %d.' % n) for n in range(1, 11)]), None,
        'Lô Pācittiya phẩm 1: ' + NOTE_PENDING),
    'pacittiya-2': Batch(
        'lô Pācittiya phẩm 2 (Bhūtagāmavagga)', 'vp-pct', (106, 0), (146, 0),
        {'bu-vb-6-2-%d' % n: '6. 2. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 2: ' + NOTE_PENDING),
    'pacittiya-3': Batch(
        'lô Pācittiya phẩm 3 (Bhikkhunovādavagga)', 'vp-pct', (146, 0), (200, 0),
        {'bu-vb-6-3-%d' % n: '6. 3. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 3: ' + NOTE_PENDING),
    'pacittiya-4': Batch(
        'lô Pācittiya phẩm 4 (Bhojanavagga)', 'vp-pct', (200, 0), (252, 0),
        # bản Việt ghi số 6. 4. 4. hai lần; bài thứ nhì là 6. 4. 5. của BJT
        {'bu-vb-6-4-%s' % ('4-b' if n == 5 else n): '6. 4. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 4: ' + NOTE_PENDING),
    'pacittiya-5': Batch(
        'lô Pācittiya phẩm 5 (Acelakavagga)', 'vp-pct-1-1-5', (252, 0), (296, 0),
        {'bu-vb-6-5-%d' % n: '6. 5. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 5: ' + NOTE_PENDING),
    'pacittiya-6': Batch(
        'lô Pācittiya phẩm 6 (Surāpānavagga)', 'vp-pct-1-1-5', (296, 0), (336, 0),
        {'bu-vb-6-6-%d' % n: '6. 6. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 6: ' + NOTE_PENDING),
    'pacittiya-7': Batch(
        'lô Pācittiya phẩm 7 (Sappāṇakavagga)', 'vp-pct-1-1-5', (336, 0), (380, 0),
        {'bu-vb-6-7-%d' % n: '6. 7. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 7: ' + NOTE_PENDING),
    'pacittiya-8': Batch(
        'lô Pācittiya phẩm 8 (Sahadhammikavagga)', 'vp-pct-1-1-5', (380, 0), (422, 0),
        {'bu-vb-6-8-%d' % n: '6. 8. %d.' % n for n in range(1, 13)}, None,
        'Lô Pācittiya phẩm 8: ' + NOTE_PENDING),
    'pacittiya-9': Batch(
        'lô Pācittiya phẩm 9 (Rājavagga)', 'vp-pct-1-1-5', (422, 0), (464, 0),
        {'bu-vb-6-9-%d' % n: '6. 9. %d.' % n for n in range(1, 11)}, None,
        'Lô Pācittiya phẩm 9: ' + NOTE_PENDING),
}
CLOSING = 'සික්ඛාපදං.'     # dòng kết điều; ở Sekhiya nguồn cũng ghi kiểu heading như tên phẩm


def batch_of(text_id):
    """Tên lô của một bài; None nếu bài không xếp bằng công cụ này."""
    return next((k for k, b in BATCHES.items() if text_id in b.sections), None)


def batch_path(name, key):
    return os.path.join(ROOT, 'data/bjt/batch', name % key)


def review_path(key):
    return 'data/bjt/batch/DOI-CHIEU-%s.md' % key


def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def vi_item(text_id):
    return read_json(os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % text_id))


def specs(key):
    """Chia cả lô thành các bài theo mã mục; mã phải có đúng một lần. Tên phẩm thuộc bài đầu, kệ cuối thuộc bài cuối."""
    batch = BATCHES[key]
    doc, _ = X.load_raw(batch.file)
    entries = [((p['pageNum'], i), e) for p, i, e in X.iter_range(doc, batch.start, batch.end)]
    # tên phẩm đứng ngay trước mã mục của bài đầu phẩm thì thuộc bài ấy
    starts = []
    for code in batch.sections.values():
        if isinstance(code, tuple):
            if code not in [key for key, _ in entries]:
                raise SystemExit('Không có mục %s trong khoảng của lô' % (code,))
            starts.append(code)
            continue
        found = [k for k, (_, e) in enumerate(entries) if e['type'] == 'centered' and e['text'].strip().strip('*') == code]
        if len(found) != 1:
            raise SystemExit('Mã mục %s có %d lần trong nguồn' % (code, len(found)))
        k = found[0]
        if k and entries[k - 1][1]['type'] == 'heading' and not entries[k - 1][1]['text'].strip().endswith(CLOSING):
            k -= 1
        starts.append(entries[k][0])
    if starts[0] != batch.start or starts != sorted(starts):
        raise SystemExit('Mã mục không theo thứ tự hoặc không bắt đầu ở đầu lô ' + key)
    return {t: {'file': batch.file, 'start': a, 'end': b, 'vi': t}
            for t, a, b in zip(batch.sections, starts, starts[1:] + [batch.end])}


def is_rule(text):
    return text.lstrip('*')[:1] in '“"' and len(text.split()) < 90


def pair_cost(units, blocks):
    """Giá ghép một nhóm hàng Việt với một nhóm khối BJT; càng thấp càng khớp."""
    u, b = units[0], blocks[0]
    nv, nb = sum(len(x['vi'].split()) for x in units), sum(len(x['latin'].split()) for x in blocks)
    cost = 1.5 * abs(math.log((nv + 3) / (RATIO * nb + 3)))
    title, body = ('heading', 'center'), ('paragraph', 'gatha')
    for x in units:
        for y in blocks:
            if (x['kind'] in title) != (y['type'] not in body):
                cost += 2   # hai bản đôi khi trình bày khác nhau, nên chỉ là dấu hiệu, không cấm
    if b['para_no'] or u.get('para_no'):
        cost += -2 if b['para_no'] == u.get('para_no') else 1
    cost += 3 * sum(1 for x in blocks[1:] if x['para_no']) + 3 * sum(1 for x in units[1:] if x.get('para_no'))
    if any('như trên' in x['vi'] for x in units) != any('-pe-' in x['latin'] for x in blocks):
        cost += 1
    if is_rule(b['latin']) != is_rule(u['vi']):
        cost += 0.7
    return cost + 1.2 * (len(units) + len(blocks) - 2)


def match(units, blocks):
    """Quy hoạch động, giữ thứ tự: 1–1, một hàng nhiều khối, một khối nhiều hàng, hoặc hàng Việt không có phần Pāli."""
    n, m = len(units), len(blocks)
    best = {(0, 0): (0, None)}
    for i in range(n + 1):
        for j in range(m + 1):
            if (i, j) not in best:
                continue
            c = best[i, j][0]
            moves = [(1, k) for k in range(1, 5)] + [(k, 1) for k in range(2, 6)] + [(1, 0)]
            for di, dj in moves:
                if i + di > n or j + dj > m:
                    continue
                if dj == 0:
                    step = 0 if not re.search(r'\w', units[i]['vi'].replace('ooOoo', '')) else 6
                else:
                    if any(not re.search(r'\w', x['vi'].replace('ooOoo', '')) for x in units[i:i + di]):
                        continue
                    if di > 1 and len(blocks[j]['latin'].split()) < di:
                        continue
                    step = pair_cost(units[i:i + di], blocks[j:j + dj])
                if (i + di, j + dj) not in best or c + step < best[i + di, j + dj][0]:
                    best[i + di, j + dj] = (c + step, (di, dj))
    if (n, m) not in best:
        raise SystemExit('Không xếp hết được khối BJT')
    out, i, j = [], n, m
    while (i, j) != (0, 0):
        di, dj = best[i, j][1]
        out.append((list(range(i - di, i)), list(range(j - dj, j))))
        i, j = i - di, j - dj
    return out[::-1]


def split_counts(units, words):
    """Đề nghị chỗ cắt một khối cho nhiều hàng: cuối câu gần tỷ lệ độ dài nhất."""
    ends = [k + 1 for k, w in enumerate(words[:-1]) if re.search(r'[.?!:,][”’"\']*$|”nti\.?$|ti\.$', w)]
    total, acc, cuts, last = sum(len(u['vi'].split()) for u in units), 0, [], 0
    for u in units[:-1]:
        acc += len(u['vi'].split())
        options = [e for e in ends if e > last] or [last + 1]
        k = min(options, key=lambda e: abs(e - acc / total * len(words)))
        cuts.append(k - last)
        last = k
    return cuts + [len(words) - last]


def align(item, blocks, cuts=None):
    """Trả về (hàng, cờ). cuts: chỗ người rà quyết thay máy, gồm số chữ cắt một khối cho nhiều hàng {mục: [số chữ, ...]}
    và hàng xếp tay {"rows": {hàng: [[mục, số chữ], ...]}}."""
    cuts, units = cuts or {}, item['units']
    rows = {}
    for us, bs in match(units, blocks):
        if len(us) == 1:
            pairs = [[[b, len(blocks[b]['latin'].split())] for b in bs]]
        else:
            words = blocks[bs[0]]['latin'].split()
            counts = cuts.get(str(bs[0])) or split_counts([units[u] for u in us], words)
            if len(counts) != len(us) or sum(counts) != len(words) or min(counts) < 1:
                raise SystemExit('%s: chỗ cắt mục %d không khớp số chữ' % (item['id'], bs[0]))
            pairs = [[[bs[0], c]] for c in counts]
        for u, pair in zip(us, pairs):
            if pair:
                rows['k%d' % units[u]['n']] = pair
    manual = cuts.get('rows', {})
    unknown = set(manual) - {'k%d' % u['n'] for u in units}
    if unknown:
        raise SystemExit('%s: hàng xếp tay không có thật: %s' % (item['id'], sorted(unknown)))
    rows.update(manual)
    rows = {k: v for k, v in rows.items() if v}     # hàng xếp tay để [] nghĩa là nguồn không có phần Pāli cho hàng ấy

    # mỗi chữ của mỗi khối đúng một lần, đúng thứ tự
    seen = [b for u in units for b, c in rows.get('k%d' % u['n'], [])]
    total = collections.Counter()
    for pair in rows.values():
        for b, c in pair:
            total[b] += c
    if seen != sorted(seen) or dict(total) != {b: len(x['latin'].split()) for b, x in enumerate(blocks)}:
        raise SystemExit('%s: xếp thiếu, lặp hoặc đảo chữ BJT' % item['id'])
    return ({'k%d' % u['n']: [[b, c, blocks[b]['content_hash'][:16]] for b, c in rows['k%d' % u['n']]]
             for u in units if 'k%d' % u['n'] in rows}, row_flags(units, blocks, rows, manual))


def row_flags(units, blocks, rows, manual):
    shared = collections.Counter(b for pair in rows.values() for b in {b for b, _ in pair})
    flags, used = {}, collections.Counter()
    for u in units:
        key, f = 'k%d' % u['n'], []
        pair = rows.get(key)
        if not pair:
            if re.search(r'\w', u['vi'].replace('ooOoo', '')):
                flags[key] = ['không có phần Pāli'] + (['xếp tay'] if key in manual else [])
            continue
        first, whole = pair[0][0], used[pair[0][0]] == 0
        nb = sum(c for _, c in pair)
        for b, c in pair:
            used[b] += c
        if nb > 8 and not 1 / ODD < len(u['vi'].split()) / (RATIO * nb) < ODD:
            f.append('độ dài lệch')
        f += ['khối chia %d hàng' % shared[b] for b, _ in pair if shared[b] > 1]
        if whole and blocks[first]['para_no'] != u.get('para_no'):
            f.append('số đoạn: Việt %s, BJT %s' % (u.get('para_no') or 'không', blocks[first]['para_no'] or 'không'))
        if key in manual:
            f.append('xếp tay')
        if f:
            flags[key] = f
    return flags


# Bất thường đã xem, có ghi chú ở hàng (bảng rà). Dấu nguyên âm lạc sau dấu ngoặc: chờ Sư quyết cách hiện trước khi mở bài.
KNOWN_ANOMALIES = {('vp-prj-3-4', 'p394/0')}


def build_all(key):
    manifest = read_json(os.path.join(ROOT, 'data/bjt/source/MANIFEST.json'))
    cuts, notes = read_json(batch_path('cuts-%s.json', key)), read_json(batch_path('notes-%s.json', key))
    out = {}
    for text_id, spec in specs(key).items():
        text, anomalies = X.build(text_id, spec, manifest['source_commit'])
        rows, flags = align(vi_item(text_id), text['blocks'], cuts.get(text_id))
        for key, note in notes.get(text_id, {}).items():
            flags.setdefault(key, []).append(note)
        out[text_id] = (text, anomalies, rows, flags)
    return out


def table(text_id, text, rows, flags):
    """Bảng rà hai cột, chữ đầy đủ; kệ giữ ngắt dòng của nguồn."""
    cell = lambda s: s.replace('|', '\\|').replace('\n', '<br>')
    item, used = vi_item(text_id), {}
    out = ['## %s · %s' % (text_id, item['title_vi']), '', '| Hàng | BJT | Bản Việt | Cờ |', '|---|---|---|---|']
    for u in item['units']:
        key, parts = 'k%d' % u['n'], []
        for b, c, _ in rows.get(key, []):
            latin = text['blocks'][b]['latin']
            whole = c == len(latin.split())
            parts.append(latin if whole else ' '.join(latin.split()[used.get(b, 0):used.get(b, 0) + c]))
            used[b] = used.get(b, 0) + c
        out.append('| %s | %s | %s | %s |' % (key, cell('\n'.join(parts)), cell(u['vi']), '; '.join(flags.get(key, []))))
    return out + ['']


def show(text_id):
    text, anomalies, rows, flags = build_all(batch_of(text_id))[text_id]
    used = {}
    for u in vi_item(text_id)['units']:
        key, parts = 'k%d' % u['n'], []
        for b, c, _ in rows.get(key, []):
            w = text['blocks'][b]['latin'].split()
            parts.append('[%d] %s' % (b, ' '.join(w[used.get(b, 0):used.get(b, 0) + c])))
            used[b] = used.get(b, 0) + c
        print('%s %s\n  V: %s\n  P: %s' % (key, '; '.join(flags.get(key, [])), u['vi'], '\n     '.join(parts)))
    for a in anomalies:
        print('BẤT THƯỜNG', a)


def outputs(key):
    """Mọi tệp của lô, {đường dẫn: nội dung}; bộ kiểm thử dùng lại để so."""
    out, batch = {}, BATCHES[key]
    state = 'Chưa được duyệt.'
    if batch.review:
        day, scope = '/'.join(batch.review['date'].split('-')[::-1]), batch.review.get('scope')
        state = '%s duyệt ngày %s, đã rà %s.' % (batch.review['by'], day, scope) if scope else '%s đã rà đạt ngày %s.' % (batch.review['by'], day)
    review = ['# Bảng rà ' + batch.title, '',
              'Máy sinh từ `tools/bjt_align.py`, không sửa tay. ' + state + ' Bài chỉ lên trang khi có tên trong `data/bjt/PUBLISH.txt`.', '']
    for text_id, (text, anomalies, rows, flags) in build_all(key).items():
        anomalies = [x for x in anomalies if (batch.file, x[0]) not in KNOWN_ANOMALIES]
        if anomalies:
            raise SystemExit('%s có bất thường, cần rà: %s' % (text_id, anomalies))
        path = 'data/bjt/batch/%s.bjt.json' % text_id
        data = {'text_id': text_id, 'bjt': path, 'source_commit': text['source']['commit'],
                'note': batch.note + ' Mỗi đoạn: [mục, số chữ, mã băm mục].',
                'review': dict(batch.review or {'status': 'chờ duyệt'}, flags=flags), 'rows': rows}
        s = json.dumps(data, ensure_ascii=False, indent=1)
        out['data/bjt/align/%s.json' % text_id] = re.sub(r'\[\s+(\d+),\s+(\d+),\s+("[0-9a-f]{16}")\s+\]', r'[\1, \2, \3]', s) + '\n'
        out[path] = json.dumps(text, ensure_ascii=False, indent=1) + '\n'
        review += table(text_id, text, rows, flags)
    out[review_path(key)] = '\n'.join(review)
    return out


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--show':
        return show(sys.argv[2])
    if len(sys.argv) != 2 or sys.argv[1] not in BATCHES:
        raise SystemExit('Cần tên lô: ' + ', '.join(BATCHES))
    for path, content in outputs(sys.argv[1]).items():
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
            f.write(content)
        print('đã ghi', path)


if __name__ == '__main__':
    main()
