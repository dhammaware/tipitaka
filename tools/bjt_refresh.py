# Sau khi bản gốc BJT đổi: dựng lại mọi bài trong danh sách trắng data/bjt/PUBLISH.txt (tệp bài, tệp xếp, bảng rà, trang đọc).
# Chỉ tự dựng khi cấu trúc bài giữ nguyên (số khối, loại khối, số đoạn, số chữ từng khối), vì tệp xếp chia theo số chữ.
# Kể cả khi số chữ giữ nguyên, vẫn dừng nếu có chữ bị thêm hoặc xoá, hoặc khối được chia nhiều hàng có đổi chữ.
# Một bài gặp trường hợp đó thì không ghi gì cho cả loạt, thoát mã 2 để người rà tay; máy không tự đoán chỗ xếp.
import collections
import difflib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_align as A
import bjt_concordance as C
import bjt_extract as X
import bjt_page
import search_index
import tamtang_build_page as P


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def shape(block):
    return (block['type'], block['para_no'], len(block['latin'].split()))


def added_or_removed(before, after):
    ops = difflib.SequenceMatcher(None, before.split(), after.split(), autojunk=False).get_opcodes()
    return any(tag in ('insert', 'delete') or (tag == 'replace' and i2 - i1 != j2 - j1) for tag, i1, i2, j1, j2 in ops)


def risks(old_blocks, new_blocks, rows):
    # Số hàng dùng chung mỗi khối: khối bị chia thì ranh giới hàng tính theo vị trí chữ.
    used = collections.Counter(i for row in rows.values() for i, _, _ in row)
    out = []
    for i, (a, b) in enumerate(zip(old_blocks, new_blocks)):
        if a['latin'] == b['latin']:
            continue
        where = 'trang %d, mục %d' % (b['source_pos']['page'], b['source_pos']['entry'])
        if added_or_removed(a['latin'], b['latin']):
            out.append((where, 'có chữ bị thêm hoặc xoá'))
        elif used[i] > 1:
            out.append((where, 'khối được chia %d hàng có đổi chữ' % used[i]))
    return out


def align_path(text_id):
    return os.path.join(X.ROOT, 'data/bjt/align/%s.json' % text_id)


def specs(ids):
    """Khoảng nguồn của từng bài; bài không có khoảng thì dừng, không bỏ qua lặng lẽ."""
    out = dict(X.SAMPLES)
    for key in sorted({A.batch_of(t) for t in ids} - {None}):
        out.update(A.specs(key))
    missing = [t for t in ids if t not in out]
    if missing:
        raise SystemExit('bài trong PUBLISH.txt chưa khai khoảng nguồn BJT: ' + ', '.join(missing))
    return out


def check(old, new, anomalies, rows):
    """Lý do phải rà tay; rỗng là dựng lại được."""
    out = ['%s: %s' % a for a in anomalies]
    if [shape(b) for b in old['blocks']] != [shape(b) for b in new['blocks']]:
        return ['đổi cấu trúc (số khối, loại khối, số đoạn hoặc số chữ)'] + out
    return out + ['%s: %s' % r for r in risks(old['blocks'], new['blocks'], rows)]


def update_align(text, old, new):
    """Thay mã băm và mã commit trong tệp xếp, giữ nguyên mọi thứ khác."""
    for rows in json.loads(text)['rows'].values():
        for i, count, short in rows:
            item = '[%d, %d, "%s"]'
            before = item % (i, count, short)
            if before not in text:
                raise SystemExit('tệp xếp không đúng dạng mong đợi: ' + before)
            text = text.replace(before, item % (i, count, new['blocks'][i]['content_hash'][:len(short)]))
    return text.replace(old['source']['commit'], new['source']['commit'])


def write(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def main():
    commit = json.loads(read(os.path.join(X.SRC, 'MANIFEST.json')))['source_commit']
    todo, stop = [], []
    ids = sorted(t for t in bjt_page.published(X.ROOT) if not bjt_page.is_volume_text(t))      # tập 4 trở đi đọc data/pali/bjt/, làm mới bằng bjt_align_volumes.py refresh
    try:
        ranges = specs(ids)
    except SystemExit as e:
        print('Không xác định được khoảng nguồn, cần rà tay. Mọi bài và trang được giữ nguyên.')
        print('-', e)
        return 2
    for text_id in ids:
        align = read(align_path(text_id))
        path = os.path.join(X.ROOT, json.loads(align)['bjt'])
        old = json.loads(read(path))
        if old['source']['commit'] == commit:
            continue
        new, anomalies = X.build(text_id, ranges[text_id], commit)
        reasons = check(old, new, anomalies, json.loads(align)['rows'])
        if reasons:
            stop.append((text_id, reasons))
        else:
            todo.append((text_id, path, align, old, new))
    if stop:
        print('%d bài cần rà tệp xếp bằng tay. Mọi bài và trang được giữ nguyên.' % len(stop))
        for text_id, reasons in stop:
            print('* ' + text_id)
            for reason in reasons:
                print('  -', reason)
        return 2
    if not todo:
        print('Nguồn không đổi so với các bài đang có; không dựng lại.')
        return 0

    for text_id, path, align, old, new in todo:
        X.dump(new, path)
        write(align_path(text_id), update_align(align, old, new))
    # bảng rà của lô xếp bằng bjt_align.py
    for key in sorted({A.batch_of(t[0]) for t in todo} - {None}):
        path = A.review_path(key)
        write(os.path.join(X.ROOT, path), A.outputs(key)[path])
    for text_id, *_ in todo:
        P.build(os.path.join(X.ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % text_id))
        if os.path.exists(os.path.join(X.ROOT, 'data/concordance/%s.json' % text_id)):
            for path, content in C.outputs(text_id).items():
                write(os.path.join(X.ROOT, path), content)

    search_index.write(X.ROOT)
    print('Đã dựng lại %d bài.' % len(todo))
    same = []
    for text_id, _, _, old, new in todo:
        changed = [(a, b) for a, b in zip(old['blocks'], new['blocks']) if a['latin'] != b['latin']]
        if not changed:
            same.append(text_id)
            continue
        print('* %s: chữ đổi ở %d khối. Xin rà trước khi gộp:' % (text_id, len(changed)))
        for a, b in changed:
            print('  - trang %d, mục %d' % (b['source_pos']['page'], b['source_pos']['entry']))
            print('    cũ:  ' + a['latin'])
            print('    mới: ' + b['latin'])
    if same:
        print('Chữ không đổi, chỉ cập nhật mã commit và ngày lấy: ' + ', '.join(same))
    return 0


if __name__ == '__main__':
    sys.exit(main())
