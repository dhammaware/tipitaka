# Kiểm tệp xếp Pāli BJT của Tạng Luật tập 4 trở đi: không thiếu, không lặp, không đảo chữ nào; bài chưa duyệt lên trang thì trang phải ghi rõ.
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_align_volumes as A

# tập -> (số hàng Việt, số chữ BJT, số hàng không có Pāli), ghi sẵn để bắt việc sót cả đoạn hoặc cả bài
EXPECTED = {
    4: (1616, 55850, 7),
    5: (1313, 45475, 0),
    6: (1763, 44655, 30),
    7: (2421, 52439, 1),
    8: (2581, 35350, 0),
    9: (1713, 31694, 1),
}
assert set(EXPECTED) == set(A.VOLUMES), 'tập mới phải ghi số hàng và số chữ ở đây'

with open(os.path.join(A.ROOT, 'data/bjt/PUBLISH.txt'), encoding='utf-8') as f:
    published = {line.split('#', 1)[0].strip() for line in f}

for volume in A.VOLUMES:
    total, words, empty, errors = A.check_volume(volume)
    assert not errors, errors
    assert (total, words, empty) == EXPECTED[volume], (volume, total, words, empty)
    for text in A.texts(volume):
        with open(A.align_path(text['id']), encoding='utf-8') as f:
            raw = f.read()
        data = A.read_json(A.align_path(text['id']))
        assert A.dump(data) == raw, 'tệp xếp không đúng khuôn: ' + text['id']
        assert data['review']['status'] in ('chờ duyệt', 'đã duyệt'), text['id']
        if data['review']['status'] != 'đã duyệt' and text['id'] in published:      # Sư cho lên trang 26/12/2026, với điều kiện trang ghi rõ
            with open(os.path.join(A.ROOT, 'site/vi/vinaya/%s.html' % text['id']), encoding='utf-8') as f:
                assert 'phần xếp Pāli còn chờ duyệt' in f.read(), 'bài chờ duyệt lên trang mà không ghi rõ: ' + text['id']

# phép kiểm phải bắt được lỗi: thử làm hỏng một bài rồi chạy lại
first = A.texts(4)[0]['id']
good, read_json = A.read_json(A.align_path(first)), A.read_json


def broken(change):
    data = copy.deepcopy(good)
    change(data)
    A.read_json = lambda path: data if path == A.align_path(first) else read_json(path)
    try:
        return A.check_volume(4)[3]
    finally:
        A.read_json = read_json


def swap(data):
    data['rows']['k2'], data['rows']['k3'] = data['rows']['k3'], data['rows']['k2']


def shorten(data):
    data['rows']['k2'][0][2] -= 1


def drop(data):
    del data['rows']['k3']


def wrong_hash(data):
    data['rows']['k2'][0][3] = '0' * 16


for change in (swap, shorten, drop, wrong_hash):
    assert broken(change), 'không bắt được lỗi: ' + change.__name__
assert not broken(lambda data: None)

# nguồn đổi chữ mà giữ số chữ: chỉ ghi lại mã băm; đổi số chữ, hoặc mục bị chia nhiều hàng: phải rà tay
source = [('a', ['x', 'y']), ('b', ['z', 't', 'u'])]
data = {'rows': {'k1': [[0, 0, 2, 'a']], 'k2': [[1, 0, 1, 'b']], 'k3': [[1, 1, 2, 'b']]}}
assert A.refreshed(data, source, 'c')[1] == []
new, review = A.refreshed(data, [('a2', ['x', 'w']), source[1]], 'c')
assert review == [] and new['rows']['k1'] == [[0, 0, 2, 'a2']] and new['source_commit'] == 'c'
assert A.refreshed(data, [('a2', ['x']), source[1]], 'c')[1] == ['k1']
assert A.refreshed(data, [source[0], ('b2', ['z', 't', 'v'])], 'c')[1] == ['k2', 'k3']

print('ĐẠT: %d tập, %d hàng Việt, %d chữ BJT dùng đúng một lần, đúng thứ tự'
      % (len(EXPECTED), sum(x[0] for x in EXPECTED.values()), sum(x[1] for x in EXPECTED.values())))
