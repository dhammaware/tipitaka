# Tệp xếp Pāli BJT theo hàng bản dịch Việt cho Tạng Luật tập 4 trở đi (Đại Phẩm, Tiểu Phẩm, Tập Yếu).
# Khác bjt_align.py (tập 1 đến 3): chữ BJT đọc thẳng từ data/pali/bjt/, không chép thêm bản thứ hai vào data/bjt/batch/.
# Chỗ cắt hàng: máy dò theo cách dịch giả đặt trang Pāli đối diện trang Việt trong sách, rồi đọc lại và sửa tay.
# Bước dò cần tệp PDF nên làm ngoài kho; trong kho giữ kết quả (data/bjt/align/) và phép kiểm đủ chữ.
# Mỗi đoạn trong rows: [mục, chữ đầu, số chữ, mã băm mục]; mục đếm từ 0 suốt cả tệp BJT, tính cả vạch ngăn.
# Chỉ là dữ liệu: không dựng trang, không đụng site/ hay data/bjt/PUBLISH.txt. Trang do tamtang_build_page.py dựng, đọc tệp xếp qua bjt_page.py;
# sau refresh thì chạy: python3 -I tools/tamtang_build_page.py volumes, rồi python3 -I tools/search_index.py
# Dùng: python3 -I tools/bjt_align_volumes.py check           kiểm mọi tập
#       python3 -I tools/bjt_align_volumes.py show mv-1-1     in hai cột để rà
#       python3 -I tools/bjt_align_volumes.py refresh         ghi lại mã băm sau khi nguồn BJT đổi; hàng cần rà tay thì dừng, không đoán
import functools
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_extract as X
import bjt_translit as T
import pali_load_bjt as L

ROOT = X.ROOT
VINAYA = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya')
ALIGN = os.path.join(ROOT, 'data/bjt/align')
NO_PALI = 'không có phần Pāli'

# tập sách Việt -> các tệp BJT nối tiếp nhau, phủ trọn tập
VOLUMES = {
    4: ['vp-mv', 'vp-mv-2', 'vp-mv-4'],
    5: ['vp-mv-6', 'vp-mv-7', 'vp-mv-9'],
    6: ['vp-cv', 'vp-cv-3'],
    7: ['vp-cv-5', 'vp-cv-8'],
    8: ['vp-pv', 'vp-pv-2'],
    9: ['vp-pv-5', 'vp-pv-14'],
}


def read_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


@functools.lru_cache(maxsize=None)
def latin_blocks(name):
    """Các mục của một tệp BJT: (mã băm, chữ La-tinh còn nguyên chỗ xuống dòng của kệ). Vạch ngăn trình bày có chữ rỗng."""
    out = []
    for page in L.rebuild(read_json(os.path.join(ROOT, 'data/pali/bjt/%s.json' % name))['pages']):
        for e in page['entries']:
            native = T.strip_marks(T.split_joiners(e['text'])[0])[0]
            out.append((X.content_hash(native)[:16], '' if e['text'] in X.RULES else T.transliterate(native)))
    return out


@functools.lru_cache(maxsize=None)
def blocks(name):
    """Như latin_blocks, chữ đã tách rời: (mã băm, các chữ La-tinh)."""
    return [(short_hash, latin.split()) for short_hash, latin in latin_blocks(name)]


def texts(volume):
    """Các bài Việt của một tập, theo thứ tự trong sách; phần phụ chú cuối sách không có chapter_no nên không xếp."""
    out = [d for d in map(read_json, glob.glob(os.path.join(VINAYA, '[mcp]v-*.json'))) if d['translation']['volume'] == volume and 'chapter_no' in d]
    return sorted(out, key=lambda d: (d['translation']['pdf_pages'], [int(n) for n in d['id'].split('-')[1:]]))


def is_ornament(vi):
    return vi.strip('-* ') in ('ooOoo', '')


def align_path(text_id):
    return os.path.join(ALIGN, text_id + '.json')


def file_of(data):
    return os.path.basename(data['bjt'])[:-5]


def dump(data):
    """Mỗi hàng một dòng, để diff đọc được."""
    line = lambda o: json.dumps(o, ensure_ascii=False)
    review = data['review']
    out = ['{'] + [' %s: %s,' % (line(k), line(data[k])) for k in ('text_id', 'bjt', 'source_commit', 'note')]
    out.append(' "review": {"status": %s, "flags": {' % line(review['status']))
    out += ['  %s: %s' % (line(k), line(v)) + (',' if n + 1 < len(review['flags']) else '') for n, (k, v) in enumerate(review['flags'].items())]
    out += [' }},', ' "rows": {']
    out += ['  %s: %s' % (line(k), line(v)) + (',' if n + 1 < len(data['rows']) else '') for n, (k, v) in enumerate(data['rows'].items())]
    return '\n'.join(out + [' }', '}']) + '\n'


def row_words(data):
    """Lần lượt (mã hàng, chữ BJT của hàng)."""
    source = blocks(file_of(data))
    for key, pieces in data['rows'].items():
        yield key, [w for block, start, count, _ in pieces for w in source[block][1][start:start + count]]


def check_volume(volume):
    """Trả (số hàng Việt, số chữ BJT, số hàng không có Pāli, danh sách lỗi) của một tập."""
    bad, total, empty = [], 0, 0
    commit = read_json(os.path.join(ROOT, 'data/pali/bjt/MANIFEST.json'))['commit']
    want = [(name, b, w) for name in VOLUMES[volume] for b, (_, words) in enumerate(blocks(name)) for w in range(len(words))]
    got = []
    for text in texts(volume):
        text_id = text['id']
        if not os.path.isfile(align_path(text_id)):
            bad.append('thiếu tệp xếp: ' + text_id)
            continue
        data = read_json(align_path(text_id))
        name, flags = file_of(data), data['review']['flags']
        if data['text_id'] != text_id or data['bjt'] != 'data/pali/bjt/%s.json' % name or name not in VOLUMES[volume]:
            bad.append('sai tên bài hoặc tệp BJT: ' + text_id)
            continue
        if data['source_commit'] != commit:
            bad.append('khác commit nguồn BJT: ' + text_id)
        keys = ['k%d' % u['n'] for u in text['units']]
        if [k for k in keys if k in data['rows']] != list(data['rows']) or not set(flags) <= set(keys):
            bad.append('hàng lạ hoặc sai thứ tự: ' + text_id)
        total += len(keys)
        for unit, key in zip(text['units'], keys):
            if key not in data['rows']:
                if not is_ornament(unit['vi']):
                    empty += 1
                    if NO_PALI not in flags.get(key, []):
                        bad.append('hàng thiếu Pāli mà không ghi cờ: %s %s' % (text_id, key))
                continue
            if NO_PALI in flags.get(key, []) or not data['rows'][key]:
                bad.append('cờ hoặc hàng rỗng không đúng: %s %s' % (text_id, key))
            for block, start, count, short_hash in data['rows'][key]:
                if not 0 <= block < len(blocks(name)) or blocks(name)[block][0] != short_hash:
                    bad.append('mã băm khác nguồn BJT: %s %s' % (text_id, key))
                    continue
                got += [(name, block, w) for w in range(start, start + count)]
    if got != want:
        at = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
        bad.append('chữ BJT thiếu, lặp hoặc đảo ở tập %d, gần %s' % (volume, (want + [None])[min(at, len(want))]))
    return total, len(got), empty, bad


def refreshed(data, source, commit):
    """Ghi lại mã băm theo nguồn mới; trả danh sách hàng phải rà tay (mục đổi số chữ hoặc bị chia nhiều hàng)."""
    shared = {}
    for pieces in data['rows'].values():
        for block, start, count, _ in pieces:
            shared.setdefault(block, []).append(start + count)
    review, rows = [], {}
    for key, pieces in data['rows'].items():
        rows[key] = []
        for block, start, count, old in pieces:
            new, words = source[block] if block < len(source) else (None, [])
            if new != old and (len(words) != max(shared[block]) or len(shared[block]) > 1):
                review.append(key)
            rows[key].append([block, start, count, new])
    return dict(data, source_commit=commit, rows=rows), review


def refresh():
    commit = read_json(os.path.join(ROOT, 'data/pali/bjt/MANIFEST.json'))['commit']
    ready, review = [], []
    for volume in VOLUMES:
        for text in texts(volume):
            data = read_json(align_path(text['id']))
            new, keys = refreshed(data, blocks(file_of(data)), commit)
            review += ['%s %s' % (text['id'], k) for k in keys]
            ready.append(new)
    if review:
        raise SystemExit('cần rà tay, chưa ghi gì: ' + ', '.join(review))
    for data in ready:
        with open(align_path(data['text_id']), 'w', encoding='utf-8') as f:
            f.write(dump(data))


def show(text_id):
    data = read_json(align_path(text_id))
    pali = {k: ' '.join(w) for k, w in row_words(data)}
    for unit in read_json(os.path.join(VINAYA, text_id + '.json'))['units']:
        key = 'k%d' % unit['n']
        print('%s  %s\n    V: %s\n    P: %s' % (key, '; '.join(data['review']['flags'].get(key, [])), unit['vi'], pali.get(key, '—')))


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'show':
        show(sys.argv[2])
    elif sys.argv[1:] == ['refresh']:
        refresh()
    elif sys.argv[1:] == ['check']:
        failed = False
        for v in VOLUMES:
            total, words, empty, errors = check_volume(v)
            print('Tập %d: %d hàng Việt, %d chữ BJT, %d hàng không có Pāli, %d lỗi' % (v, total, words, empty, len(errors)))
            for e in errors:
                print('  LỖI:', e)
            failed = failed or bool(errors)
        sys.exit(1 if failed else 0)
    else:
        raise SystemExit('dùng: check | show <mã bài> | refresh')
