# Kiểm trang đọc Tạng Luật tập 4 đến 9: lời Việt và chữ BJT đúng từng hàng của dữ liệu, nhãn "chờ duyệt" đủ và đúng chỗ,
# thứ tự bài, cây thư mục; bộ nạp từ chối tệp xếp hỏng hoặc không ghi trạng thái.
import copy
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_align_volumes as A
import bjt_page
import tamtang_build_vi_pages as V
import tamtang_volume_outline as O

PAGES = os.path.join(A.ROOT, 'site/vi/vinaya')
STATE = 'phần xếp Pāli còn chờ duyệt'
ROW = re.compile(r'<div class="rw[^"]*" id="k(\d+)">(<p class="pend ui">.*?</p>)?<div class="pl[^>]*>(.*?)</div><div class="vn" lang="vi">(.*?)</div></div>', re.S)


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def plain(text):
    return html.unescape(re.sub(r'<[^>]+>', '', text))


# 1. mọi bài có trang; từng hàng đúng dữ liệu; nhãn chỉ ở hàng có cờ và hàng có cờ nào cũng có nhãn
published = bjt_page.published(A.ROOT)
texts = [d for volume in A.VOLUMES for d in A.texts(volume)]
assert len(texts) == 285 and {d['id'] for d in texts} == {t for t in published if bjt_page.is_volume_text(t)}
rows = noted = 0
for d in texts:
    i, page, data = d['id'], read(os.path.join(PAGES, d['id'] + '.html')), A.read_json(A.align_path(d['id']))
    got, pali = ROW.findall(page), dict(A.row_words(data))
    assert [(int(n), plain(vi)) for n, _, _, vi in got] == [(u['n'], u['vi']) for u in d['units']], 'lời Việt khác dữ liệu: ' + i
    assert page.count('<div class="rw') == len(got), i
    pending = data['review']['status'] != bjt_page.REVIEWED
    for n, note, cell, _ in got:
        key = 'k' + n
        assert plain(cell).split() == pali.get(key, []), 'chữ BJT khác nguồn: %s %s' % (i, key)
        flags = data['review']['flags'].get(key) if pending else None
        assert bool(note) == bool(flags), 'nhãn thiếu hoặc thừa: %s %s' % (i, key)
        if flags:
            assert plain(note) == bjt_page.flag_note(flags) and plain(note).startswith('Chờ duyệt: '), (i, key, note)
            noted += 1
    assert (STATE in page) == pending and page.count('chưa đọc lại hết từng hàng') == int(pending), 'đầu bài không ghi đúng tình trạng: ' + i
    assert [re.sub(r'^\[\d+\] ', '', plain(x)) for x in re.findall(r'<p class="fn"[^>]*>(.*?)</p>', page, re.S)] == [f['vi'] for f in d.get('footnotes', [])], 'chú thích: ' + i
    assert 'content="noindex, nofollow"' in page and bjt_page.CREDIT[0] in page and V.source_line() in page, i
    rows += len(got)
assert rows == 11407, rows

# 2. dòng kệ của BJT giữ chỗ xuống dòng
assert '<span class="vl">' in read(os.path.join(PAGES, 'mv-1-1.html'))

# 3. thứ tự bài ghi sẵn đúng thứ tự dựng từ dữ liệu; cây thư mục có đủ bài, đúng thứ tự, không nhánh trùng
ids = [i for i in V.order() if O.is_volume_text(i)]
assert ids == O.ordered_ids() and set(ids) == {d['id'] for d in texts} | set(O.VIETNAMESE_ONLY)
seen = []


def walk(nodes, trail):
    names = [n['t'] for n in nodes]
    assert len(set(names)) == len(names), ('hai mục cùng tên trong một nhánh', trail, names)
    for n in nodes:
        if 'i' in n:
            seen.append(n['i'])
        walk(n.get('c', []), trail + [n['t']])


tree = json.loads(read(os.path.join(A.ROOT, 'site/assets/tree.json')))[0]['c']
walk(tree[3:], [])
assert seen == ids and [n['t'] for n in tree[3:]] == list(O.WORKS.values())

# 4. tên bài
assert O.closing_name('Dứt tụng phẩm ‘Phần Thừa Kế’ là thứ chín.') == 'Tụng phẩm ‘Phần Thừa Kế’'
assert O.closing_name('Tụng phẩm Suppiya là phần thứ nhì.') == 'Tụng phẩm Suppiya'
assert O.sentence('IX. CHƯƠNG CAMPĀ') == 'Chương Campā' and O.sentence('9. 2. PHẦN SAṄGHĀDISESA, v.v...') == 'Phần saṅghādisesa, v.v...'
assert O.outline(V.load('cv-5-1'))[1] == 'Phần 1: đến hết tụng phẩm thứ nhì'

# 5. bộ nạp phải dừng khi tệp xếp hỏng, thiếu chữ, khác commit nguồn hoặc không ghi trạng thái; cờ lạ cũng dừng
good, units = A.read_json(A.align_path('mv-1-1')), len(V.load('mv-1-1')['units'])


def refused(change):
    data = copy.deepcopy(good)
    change(data)
    try:
        bjt_page.load_volume_text(data, 'mv-1-1', units)
    except SystemExit:
        return True
    return False


assert not refused(lambda a: None)
for change in (lambda a: a.pop('review'), lambda a: a.update(source_commit='0' * 40), lambda a: a['rows'].pop('k3'),
               lambda a: a['rows']['k2'][0].__setitem__(3, '0' * 16), lambda a: a['rows']['k2'][0].__setitem__(2, 1),
               lambda a: a['rows']['k2'][0].__setitem__(2, 999), lambda a: a['rows'].update(k9999=[[0, 0, 1, 'x']])):
    assert refused(change)
try:
    bjt_page.flag_note(['cờ lạ'])
except SystemExit:
    pass
else:
    raise AssertionError('cờ lạ phải dừng')
print('ĐẠT: %d bài, %d hàng đúng dữ liệu hai bên, %d hàng có nhãn chờ duyệt' % (len(texts), rows, noted))
