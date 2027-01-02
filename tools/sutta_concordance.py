# Bảng nối mã bài Tương Ưng, Tăng Chi: ấn bản BJT (sn-1-1-1-1) sang mã SuttaCentral (sn1.1) của ấn bản Mahāsaṅgīti.
# Hai ấn bản đánh số khác nhau và gộp bài lặp (peyyāla) khác nhau, nên so theo thứ tự trong từng tương ưng, từng chương pháp số,
# chấm bằng tên bài và chữ Pāli. Mỗi cặp ghi mức chắc chắn; bài không đủ căn cứ thì để trống, không đoán.
# Chạy:  python3 -I tools/sutta_concordance.py          ghi lại bảng
#        python3 -I tools/sutta_concordance.py --check  so bảng với dữ liệu đang có
import difflib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pali_build_pages as pages_tool

OUT = 'data/concordance/sutta-bjt-sc.json'
MATCH_FLOOR = 0.30      # dưới mức này không ghép
TEXT_SURE, TITLE_SURE, TEXT_WITH_TITLE = 0.5, 0.9, 0.25


def group_numbers(items, key):
    """{(phẩm lớn, số trong sách): số chạy liền cả bộ}. BJT đánh số tương ưng lại từ 1 ở mỗi phẩm lớn, SuttaCentral đánh liền 1 đến 56."""
    at = 1 if key == 'sn' else 0
    seen = []
    for page in items:
        if page['key'] == key and page['part'] == 1:
            here = (page['tiers'][0] if key == 'sn' else '', int(re.search(r'\d+', page['tiers'][at]).group()))
            if here not in seen:
                seen.append(here)
    return {here: n for n, here in enumerate(seen, 1)}


def texts_by_group(items, key):
    """{số tương ưng hoặc chương: [(mã bài, tên rút gọn, tập cặp chữ)]} theo thứ tự sách."""
    out, at, numbers = {}, 1 if key == 'sn' else 0, group_numbers(items, key)
    for page in items:
        if page['key'] != key or page['part'] != 1:
            continue
        group = numbers[page['tiers'][0] if key == 'sn' else '', int(re.search(r'\d+', page['tiers'][at]).group())]
        for text in page['texts']:
            words = pages_tool.latin_words(' '.join(pages_tool.plain(line) for row in text['rows'] if row.kind in ('p', 'vs') for line in row.lines))
            title = re.sub(r'(suttaṃ|suttaṁ|sutta)$', '', ''.join(pages_tool.latin_words(text['title'])))
            out.setdefault(group, []).append((text['unit'], title, set(zip(words, words[1:]))))
    return out


def likeness(a, b):
    """(điểm chung, giống tên, giống chữ) của hai bài."""
    title = difflib.SequenceMatcher(None, a[1], b[1], autojunk=False).ratio() if a[1] and b[1] else 0.0
    text = len(a[2] & b[2]) / len(a[2] | b[2]) if a[2] | b[2] else 0.0
    return (title + text) / 2, title, text


def align(left, right):
    """Ghép một-một không bắt chéo, tổng điểm vượt ngưỡng lớn nhất; trả [(i, j, giống tên, giống chữ)]."""
    score = [[likeness(a, b) for b in right] for a in left]
    best = [[0.0] * (len(right) + 1) for _ in range(len(left) + 1)]
    for i in range(len(left) - 1, -1, -1):
        for j in range(len(right) - 1, -1, -1):
            gain = score[i][j][0] - MATCH_FLOOR
            best[i][j] = max(best[i + 1][j], best[i][j + 1], best[i + 1][j + 1] + gain if gain > 0 else 0.0)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        gain = score[i][j][0] - MATCH_FLOOR
        if gain > 0 and best[i][j] == best[i + 1][j + 1] + gain:
            out.append((i, j, score[i][j][1], score[i][j][2]))
            i, j = i + 1, j + 1
        elif best[i][j] == best[i + 1][j]:
            i += 1
        else:
            j += 1
    return out


def pair_group(left, right):
    """{mã bjt: [mã sc, mức]}. Mức: text (chữ hoặc tên và chữ khớp rõ), order (khớp yếu hơn hoặc theo vị trí giữa hai mốc chắc)."""
    found = {i: (j, 'text' if text >= TEXT_SURE or (title >= TITLE_SURE and text >= TEXT_WITH_TITLE) else 'order') for i, j, title, text in align(left, right)}
    # Giữa hai mốc chắc, hai bên còn đúng bằng số bài thì ghép theo vị trí
    anchors = [(-1, -1)] + [(i, j) for i, (j, level) in sorted(found.items()) if level == 'text'] + [(len(left), len(right))]
    for (i0, j0), (i1, j1) in zip(anchors, anchors[1:]):
        if i1 - i0 == j1 - j0:
            for step in range(1, i1 - i0):
                found[i0 + step] = (j0 + step, 'order')
    return {left[i][0]: [right[j][0], level] for i, (j, level) in found.items()}


def build():
    every = {edition: pages_tool.pages(edition) for edition in ('bjt', 'ms')}
    out = {'schema': 1, 'from': 'bjt', 'to': 'suttacentral'}
    for key in ('sn', 'an'):
        bjt, ms = texts_by_group(every['bjt'], key), texts_by_group(every['ms'], key)
        table = {}
        if key == 'sn':
            # BJT xếp tương ưng Abhisamaya (SN 13) thành một phẩm của tương ưng Nidāna (SN 12): gộp hai tương ưng bên SuttaCentral cho cùng khung
            ms = {n if n < 13 else n - 1: texts for n, texts in ms.items() if n != 13} | {12: ms[12] + ms[13]}
        if set(bjt) != set(ms):
            sys.exit('%s: hai ấn bản không cùng số tương ưng hoặc chương' % key)
        for group in sorted(bjt):
            table.update(pair_group(bjt[group], ms[group]))
        out[key] = table
    return json.dumps(out, ensure_ascii=False, indent=0, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    made, path = build(), os.path.join(ROOT, OUT)
    if '--check' in sys.argv:
        with open(path, encoding='utf-8') as f:
            if f.read() != made:
                sys.exit('bảng nối lệch dữ liệu: chạy lại python3 -I tools/sutta_concordance.py')
        print('ĐẠT')
    else:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(made)
        print('ghi', OUT)
