# Kiểm chỉ mục "Tìm trong nội dung bài": đọc đúng chữ, đúng lớp, đúng số hàng; bài chưa mở không lọt; chữ sai thì chặn, chữ thiếu thì chỉ nhắc.
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page
import search_index as S

ROOT = S.ROOT
PAGE = '''<!doctype html><p>ngoài hàng</p>
<div class="rw hd" id="k1"><div class="pl" lang="pi"><span class="bjt-part">4. 2.</span> <span class="bjt-part">dutiyaṃ</span></div><div class="vn" lang="vi">ĐIỀU <i>ANIYATA</i></div></div>
<div class="rw" id="k2"><div class="pl" lang="pi"><span class="bjt-part">một<br>hai</span></div><div class="vn" lang="vi">Của Migāra <a class="fr" href="#fn1" id="fr1">[1]</a> có ý &amp; định</div></div>
<div class="rw" id="k3"><div class="pl e" aria-hidden="true"></div><div class="vn" lang="vi"><p>Kệ</p><p>dòng</p></div></div>
<div class="rw" id="k4"><div class="vn" lang="vi">lý do \u00adấy: \u00ad- tỳ\u00ad khưu, Mettiya\u00adbhikkhu</div></div>
<div class="rw" id="k5"><div class="vn" lang="vi">\u00ad</div></div>
<p class="fn" id="fn1"><a href="#fr1">[1]</a> chú thích</p>'''


def make(root, pages):
    os.makedirs(os.path.join(root, S.PAGES), exist_ok=True)
    os.makedirs(os.path.join(root, 'site/assets'), exist_ok=True)
    with open(os.path.join(root, 'site/assets/tree.json'), 'w', encoding='utf-8') as f:
        json.dump([{'t': 'Tạng', 'c': [{'i': 'b-2', 't': ''}, {'i': 'b-1', 't': ''}, {'i': 'b-9', 't': ''}]}], f)
    for name, text in pages.items():
        with open(os.path.join(root, S.PAGES, name + '.html'), 'w', encoding='utf-8') as f:
            f.write(text)


# 1. đọc hàng: tách hai lớp, bỏ số chú thích và dấu nối ẩn (hàng chỉ có dấu ấy thì không vào chỉ mục), không lấy chữ ngoài hàng
with tempfile.TemporaryDirectory() as td:
    make(td, {'b-1': PAGE, 'b-2': PAGE, 'b-3': PAGE, 'index': PAGE})
    written = S.write(td)
    assert list(written) == ['vinaya'] and not os.path.exists(os.path.join(td, S.index_file('sutta'))), 'Tạng chưa có trang thì không có chỉ mục'
    assert json.loads(S.read(os.path.join(td, S.MANIFEST))) == {'v': 1, 'mb': {'vinaya': 0.1}} and S.check_files(td) == ([], [])
    texts = written['vinaya']
    assert list(texts) == ['b-2', 'b-1', 'b-3'], 'phải theo thứ tự sách, trang ngoài cây đứng cuối'
    assert texts['b-1'] == [
        [1, 'vi', 'ĐIỀU ANIYATA'], [1, 'bjt', '4. 2. dutiyaṃ'],
        [2, 'vi', 'Của Migāra có ý & định'], [2, 'bjt', 'một hai'], [3, 'vi', 'Kệ dòng'],
        [4, 'vi', 'lý do ấy: - tỳ khưu, Mettiyabhikkhu']], texts['b-1']
    assert S.load(td) == texts and S.compare(td) == ([], [])

    # 2. trang có thêm chữ: chỉ nhắc
    make(td, {'b-1': PAGE + '<div class="rw" id="k6"><div class="vn">mới</div></div>', 'b-4': PAGE})
    wrong, missing = S.compare(td)
    assert not wrong and [m[0] for m in missing] == ['b-1', 'b-4'], (wrong, missing)

    # 3. trang bị sửa chữ, hoặc bị rút: chỉ mục cũ phải bị chặn; dựng lại thì hết
    make(td, {'b-1': PAGE.replace('dutiyaṃ', 'tatiyaṃ')})
    os.remove(os.path.join(td, S.PAGES, 'b-3.html'))
    assert [w[0] for w in S.compare(td)[0]] == ['b-1', 'b-3']
    S.write(td)
    assert S.compare(td) == ([], []) and 'b-3' not in S.load(td)

    # 3b. Tạng Kinh có trang: có chỉ mục riêng, không lẫn sang Tạng Luật; gỡ hết trang thì gỡ cả tệp
    os.makedirs(os.path.join(td, S.pages_dir('sutta')))
    sutta_page = os.path.join(td, S.pages_dir('sutta'), 'kn-khp-1.html')
    with open(sutta_page, 'w', encoding='utf-8') as f:
        f.write(PAGE)
    assert [m[0] for m in S.compare(td)[1]] == ['kn-khp-1']
    written = S.write(td)
    assert list(written) == ['vinaya', 'sutta'] and list(written['sutta']) == ['kn-khp-1'] and 'kn-khp-1' not in S.load(td)
    assert S.compare(td) == ([], []) and S.check_files(td) == ([], [])
    limits = S.WARN_BYTES, S.MAX_BYTES
    S.WARN_BYTES = 10
    assert len(S.check_files(td)[1]) == 2 and not S.check_files(td)[0]
    S.MAX_BYTES = 10
    assert len(S.check_files(td)[0]) == 2
    S.WARN_BYTES, S.MAX_BYTES = limits
    os.remove(sutta_page)
    os.remove(os.path.join(td, S.index_file('sutta')))
    assert S.check_files(td)[0], 'tệp kê nhắc Tạng không còn chỉ mục thì phải báo'
    S.write(td)
    assert S.check_files(td) == ([], [])

    # 3c. ấn bản Pāli: mỗi bộ một tệp, trang của bộ này không lọt sang bộ kia; trang không thuộc bộ nào thì phải báo
    pali = os.path.join(td, 'site/pali/ms')
    os.makedirs(os.path.join(pali, 'sutta'))
    with open(os.path.join(pali, 'tree.json'), 'w', encoding='utf-8') as f:
        json.dump([{'t': '', 'c': [{'i': 'dn2', 't': ''}, {'i': 'dn1', 't': ''}, {'i': 'mn1', 't': ''}]}], f)
    for name in ('dn1', 'dn2', 'mn1'):
        with open(os.path.join(pali, 'sutta', name + '.html'), 'w', encoding='utf-8') as f:
            f.write('<div class="rw p" id="k1"><p class="la">%s<sup>1</sup></p></div>' % name)
    written = S.write(td)
    assert list(written) == ['vinaya', 'ms/dn', 'ms/mn'] and list(written['ms/dn']) == ['ms/dn2', 'ms/dn1'] and written['ms/mn'] == {'ms/mn1': [[1, 'ms', 'mn1']]}, written
    assert sorted(os.listdir(os.path.join(pali, 'search'))) == ['dn.json', 'mn.json'] and S.compare(td) == ([], []) and S.check_files(td) == ([], [])
    os.rename(os.path.join(pali, 'sutta/mn1.html'), os.path.join(pali, 'sutta/xx1.html'))
    S.write(td)
    assert os.listdir(os.path.join(pali, 'search')) == ['dn.json'] and 'ms/xx1' in S.check_files(td)[0][0], S.check_files(td)

# 3d. chỉ mục quá lớn thì chia thành tệp con liền nhau, tệp chính chỉ liệt kê; nút và mã bài không đổi; thu nhỏ lại thì tệp con cũ bị gỡ
with tempfile.TemporaryDirectory() as td:
    pali = os.path.join(td, 'site/pali/bjt')
    os.makedirs(os.path.join(pali, 'sutta'))
    os.makedirs(os.path.join(td, 'site/assets'))
    names = ['kn-ps-%d' % k for k in range(1, 9)]
    with open(os.path.join(pali, 'tree.json'), 'w', encoding='utf-8') as f:
        json.dump([{'t': '', 'c': [{'i': n, 't': ''} for n in names]}], f)

    def fill(words):
        for n in names:
            with open(os.path.join(pali, 'sutta', n + '.html'), 'w', encoding='utf-8') as f:
                f.write(''.join('<div class="rw p" id="k%d"><p class="la">%s %d %s</p></div>' % (k, n, k, 'dhamma ' * words) for k in range(1, 4)))
    limits = S.SPLIT_BYTES, S.PART_BYTES
    S.SPLIT_BYTES, S.PART_BYTES = 2000, 1200
    fill(60)
    written = S.write(td)
    main = json.loads(S.read(os.path.join(td, S.index_file('bjt/kn'))))
    assert 'texts' not in main and len(main['parts']) >= 3 and main['parts'][0] == 'kn-1.json', main
    assert sorted(os.listdir(os.path.join(pali, 'search'))) == sorted(['kn.json'] + main['parts']), os.listdir(os.path.join(pali, 'search'))
    assert list(written['bjt/kn']) == ['bjt/' + n for n in names] and list(S.load(td, 'bjt/kn')) == list(written['bjt/kn']) and S.load(td, 'bjt/kn') == written['bjt/kn']
    # mỗi tệp con mang các bài liền nhau, không bài nào nằm hai nơi, không tệp nào vượt cỡ chia nhiều
    seen = [i for name in main['parts'] for i in S.load_file(os.path.join(pali, 'search', name))]
    assert seen == list(written['bjt/kn']) and all(os.path.getsize(os.path.join(pali, 'search', n)) < 2 * S.PART_BYTES for n in main['parts'])
    assert S.compare(td) == ([], []) and S.check_files(td) == ([], []) and json.loads(S.read(os.path.join(td, S.MANIFEST)))['mb']['bjt/kn'] == S.megabytes(td, 'bjt/kn')
    # tệp con thiếu hoặc thừa thì phải báo
    extra = os.path.join(pali, 'search', 'kn-9.json')
    with open(extra, 'w', encoding='utf-8') as f:
        f.write('{"v":1,"texts":{}}')
    assert 'kn-9.json' in S.check_files(td)[0][0], S.check_files(td)
    os.remove(extra)
    lost = os.path.join(pali, 'search', main['parts'][1])
    os.rename(lost, lost + '.bak')
    assert 'thiếu tệp con' in S.check_files(td)[0][0], S.check_files(td)
    os.rename(lost + '.bak', lost)
    # nội dung ít đi: chia ít tệp hơn, rồi không chia nữa; tệp con cũ bị gỡ, tệp chính thành chỉ mục thường
    fill(20)
    S.write(td)
    now = json.loads(S.read(os.path.join(td, S.index_file('bjt/kn'))))
    assert len(now.get('parts', ())) < len(main['parts']) and sorted(os.listdir(os.path.join(pali, 'search'))) == sorted(['kn.json'] + now.get('parts', [])), now
    S.SPLIT_BYTES = 10 ** 9
    S.write(td)
    assert list(json.loads(S.read(os.path.join(td, S.index_file('bjt/kn'))))) == ['v', 'texts'] and os.listdir(os.path.join(pali, 'search')) == ['kn.json']
    assert S.compare(td) == ([], []) and S.check_files(td) == ([], [])
    S.SPLIT_BYTES, S.PART_BYTES = limits

# 4. chỉ mục thật
index, allowed = S.load(ROOT), bjt_page.published(ROOT)
assert {i for i, rows in index.items() if any(r[1] == 'bjt' for r in rows)} <= allowed, 'có chữ BJT của bài chưa mở'
parts = S.part_files(ROOT, 'vinaya')
assert len(parts) > 1 and all(S.read(os.path.join(ROOT, f)) == S.dump(S.load_file(os.path.join(ROOT, f))) for f in parts), 'tệp chỉ mục không đúng dạng bộ dựng ghi ra'
assert [i for f in parts for i in S.load_file(os.path.join(ROOT, f))] == list(index), 'một bài nằm ở hai tệp con'
assert len(index) > 300 and all(r[1] in ('vi', 'bjt') for rows in index.values() for r in rows)

# 5. mọi hàng trên trang đều có trong chỉ mục: đếm lại bằng cách khác, không qua bộ đọc thẻ
for text_id in index:
    page = S.read(os.path.join(ROOT, S.PAGES, text_id + '.html'))
    page = re.sub(r'<div class="rw[^"]*" id="k\d+"><div class="vn" lang="vi">\u00ad</div></div>', '', page)   # hàng chỉ có dấu nối ẩn
    assert len(set(re.findall(r'<div class="rw[^"]*" id="(k\d+)"', page))) == len({r[0] for r in S.page_rows(ROOT, text_id)}), text_id

# 6. ba chỗ có dấu nối ẩn ở tập 2 và 3: trang giữ nguyên dấu, chỉ mục không còn. Chỗ thứ tư (bu-vb-3-8) đã bỏ dấu theo PDF, nên trang cũng không còn
assert '\u00ad' not in S.read(os.path.join(ROOT, S.PAGES, 'bu-vb-3-8.html')) and any(r[0] == 14 and r[1] == 'vi' and 'và Bhummajaka điều này: - “Thưa các ngài' in r[2] for r in index['bu-vb-3-8'])
for text_id, row, text in (('bu-vb-6-6-8', 3, 'nhân lý do ấy nhân sự kiện ấy'),
                           ('bu-vb-7-3', 15, 'nhân lý do ấy, nhân sự kiện ấy'), ('bi-vb-4-5-10', 12, None)):
    assert '\u00ad' in S.read(os.path.join(ROOT, S.PAGES, text_id + '.html')), text_id
    got = [r[2] for r in index[text_id] if r[0] == row and r[1] == 'vi']
    assert len(got) == 1 and text in got[0] if text else got == [], (text_id, got)
assert all('\u00ad' not in S.read(os.path.join(ROOT, f)) for f in parts)

# 6b. hai ấn bản Pāli: mọi đoạn của mọi trang có trong chỉ mục, chỉ chữ La-tinh, không lẫn số chú thích
for edition in S.EDITIONS:
    parts = [p for p in S.PARTS if S.edition_of(p) == edition]
    texts = {i: rows for p in parts for i, rows in S.load(ROOT, p).items()}
    files = {os.path.relpath(os.path.join(d, n), ROOT) for d, _, ns in os.walk(os.path.join(ROOT, 'site/pali', edition)) for n in ns if 'search' in os.path.join(d, n)}
    assert files == {f for p in parts if S.load(ROOT, p) for f in S.all_files(ROOT, p)}, ('còn chỉ mục cũ hoặc lạ', files)
    names = [n[:-5] for folder in dict.fromkeys(S.pages_dir(p) for p in parts) for n in os.listdir(os.path.join(ROOT, folder))]      # bộ Tạng Luật (vp) có thư mục riêng
    assert sorted({i.split('#')[0] for i in texts}) == sorted('%s/%s' % (edition, n) for n in names) and len(names) >= 34, edition
    for text_id, rows in texts.items():
        name, _, anchor = text_id.split('/')[1].partition('#')
        page = S.read(os.path.join(ROOT, S.pages_dir(next(p for p in parts if p.endswith('/' + S.nikaya_of(name)))), name + '.html'))
        blocks = re.split(r'<(?:div class="ut"|section class="ut cp") id="([^"]+)">', page)      # [bài đầu, neo, bài hai, neo, bài ba…]
        block = blocks[blocks.index(anchor) + 1] if anchor else blocks[0]
        block = re.sub(r'<div class="rw \w+" id="k\d+"><div class="la" lang="pi-Latn"><sup>[^/]*</a></sup></div></div>', '', block)      # đoạn chỉ có dấu chú thích (an-3-2-2-10) thì không có chữ để tìm
        assert [r[0] for r in rows] == [int(x) for x in re.findall(r'<div class="rw \w+" id="k(\d+)"', block)] and {r[1] for r in rows} == {edition}, text_id
    assert not any(re.search('[\u0d80-\u0dff\u1000-\u109f{}]|__', r[2]) for rows in texts.values() for r in rows), edition

# 6c. dấu Sinhala lạc chỗ và nút (i) của nó không vào chỉ mục, từ hai bên dấu liền lại: gõ chữ thường vẫn thấy
rows = S.load(ROOT, 'bjt/mn')
assert sum(r[2].count(' mathileyyakā brāhmaṇagahapatikā') for r in rows['bjt/mn-2-5-1']) >= 2

# 7. lệnh --check trả mã 0 khi không có chữ sai
r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/search_index.py'), '--check'], capture_output=True, text=True)
assert r.returncode == 0, r.stdout + r.stderr
print('ĐẠT (%d bài, %d đoạn)' % (len(index), sum(map(len, index.values()))))
