# Kiểm mọi lô xếp bằng bjt_align.py: không thiếu, không lặp, không đảo chữ BJT; bản Việt đủ hàng; bài đã mở phải được duyệt.
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_align as A
import bjt_page
import bjt_translit as T

ROOT = A.ROOT


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


# 1. tệp trong kho đúng bằng tệp dựng lại từ nguồn (mã commit nguồn đổi mà chữ không đổi thì không tính)
def plain(path, text):
    if not path.endswith('.json'):
        return text
    d = json.loads(text)
    d.pop('source_commit', None)
    if 'source' in d:
        d['source'].pop('commit')
        d['source'].pop('sha256')
    return d


# số hàng và số chữ BJT của từng lô, ghi sẵn để bắt việc sót cả đoạn
EXPECTED = {'nissaggiya-1': (259, 6457), 'nissaggiya-2': (166, 4257), 'nissaggiya-3': (219, 5579),
            'sekhiya-1': (74, 658), 'sekhiya-2': (71, 489), 'sekhiya-3': (71, 454),
            'sekhiya-4': (75, 696), 'sekhiya-5': (71, 426), 'sekhiya-6': (82, 903),
            'sekhiya-7': (137, 1374), 'patidesaniya': (100, 2142), 'adhikaranasamatha': (9, 103),
            'veranja': (59, 2495), 'parajika-1': (213, 8088), 'parajika-2': (206, 6907),
            'parajika-3': (176, 5427), 'parajika-4': (281, 7774),
            'sanghadisesa-1-3': (400, 7604),
            'sanghadisesa-4-5': (260, 4910),
            'sanghadisesa-6-7': (157, 4995),
            'sanghadisesa-8-13': (246, 7591),
            'aniyata-1': (37, 922), 'pacittiya-1': (360, 9648),
            'pacittiya-2': (188, 3624), 'pacittiya-3': (265, 4464),
            'pacittiya-4': (221, 4728), 'pacittiya-5': (199, 4008),
            'pacittiya-6': (203, 3241), 'pacittiya-7': (179, 4155),
            'pacittiya-8': (195, 3423), 'pacittiya-9': (185, 3902)}
assert set(EXPECTED) == set(A.BATCHES), 'lô mới phải ghi số hàng và số chữ ở đây'


def check_batch(key):
    batch = A.BATCHES[key]
    for path, content in A.outputs(key).items():
        assert plain(path, read(path)) == plain(path, content), 'tệp khác bản dựng lại: ' + path

    # 2. nối chữ theo thứ tự hàng của cả lô phải khớp 100% bản chuyển tự đọc thẳng từ tệp nguồn, không qua bộ tách khối
    source = []
    for page in json.loads(read('data/bjt/source/%s.json' % batch.file))['pages']:
        for i, e in enumerate(page['pali']['entries']):
            if batch.start <= (page['pageNum'], i) < batch.end and e['text'] not in ('<hr/>', '------------'):
                source += T.strip_marks(T.transliterate(T.split_joiners(e['text'])[0]))[0].split()
    got, total = [], 0
    by_hand = json.loads(read('data/bjt/batch/cuts-%s.json' % key))
    for text_id in batch.sections:
        data = json.loads(read('data/bjt/align/%s.json' % text_id))
        text = json.loads(read(data['bjt']))
        units = A.vi_item(text_id)['units']
        total += len(units)
        keys = ['k%d' % u['n'] for u in units]
        assert set(data['rows']) <= set(keys), text_id
        used = {}
        for u, k in zip(units, keys):
            if k not in data['rows']:
                # hàng Việt không có phần Pāli chỉ được là dấu ngăn (ooOoo hoặc *****), hoặc hàng người rà đã ghi rõ là nguồn không có
                assert u['vi'].strip('-* ') in ('ooOoo', '') or by_hand.get(text_id, {}).get('rows', {}).get(k) == [], (text_id, k, u['vi'])
                continue
            for b, count, h in data['rows'][k]:
                block = text['blocks'][b]
                assert block['content_hash'].startswith(h) and count > 0, (text_id, k)
                words = block['latin'].split()
                start = used.get(b, 0)
                assert start + count <= len(words), (text_id, k)
                got += words[start:start + count]
                used[b] = start + count
    assert got == source, 'chữ BJT đã xếp khác nguồn (thiếu, lặp hoặc đảo): ' + key
    assert (total, len(got)) == EXPECTED[key], (key, total, len(got))


for key in A.BATCHES:
    check_batch(key)

# các lô nối tiếp nhau trong cùng tệp nguồn thì không được chồng lên nhau
spans = sorted((b.file, b.start, b.end) for b in A.BATCHES.values())
for x, y in zip(spans, spans[1:]):
    assert x[0] != y[0] or x[2] <= y[1], (x, y)

# 3. bộ xếp phải ra đúng các cặp của bài Aniyata 2 đã duyệt
old = json.loads(read('data/bjt/align/bu-vb-ay2.json'))['rows']
rows, _ = A.align(A.vi_item('bu-vb-ay2'), json.loads(read('data/bjt/sample/bu-vb-ay2.bjt.json'))['blocks'])
assert {k: [b for b, _, _ in v] for k, v in rows.items()} == {k: [b for b, _, _ in v] for k, v in old.items()}

# 4. bài đã mở thì tệp xếp phải ghi đã duyệt; chỗ cắt hoặc hàng xếp tay sai thì dừng
for text_id in bjt_page.published(ROOT):
    if A.batch_of(text_id) is None:
        continue
    assert json.loads(read('data/bjt/align/%s.json' % text_id))['review']['status'] == bjt_page.REVIEWED, text_id
blocks = json.loads(read('data/bjt/batch/bu-vb-5-2-7.bjt.json'))['blocks']
for wrong in ({'5': [6, 6]}, {'5': [6, 7], 'rows': {'k7': [[6, 1]]}}, {'5': [6, 7], 'rows': {'k99': [[6, 1]]}}):
    try:
        A.align(A.vi_item('bu-vb-5-2-7'), blocks, wrong)
    except SystemExit:
        pass
    else:
        raise AssertionError('chỗ cắt hoặc hàng xếp tay sai phải bị từ chối: %s' % wrong)
print('ĐẠT (%s)' % '; '.join('%s: %d hàng, %d chữ BJT' % (k, *v) for k, v in EXPECTED.items()))
