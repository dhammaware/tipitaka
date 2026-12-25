# Kiểm thử trang đọc Pāli – Việt; chạy: python3 tools/test_tamtang_build_page.py
# Kho công khai không có HTML gốc và pdf-text.json của bản dịch ngài Indacanda: không có nguồn thô thì bỏ qua phép kiểm này.
import os as _os, sys as _sys
_DATA = _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'data', 'tamtangpaliviet')
if not (_os.path.isdir(_os.path.join(_DATA, 'source', 'raw')) and _os.path.exists(_os.path.join(_DATA, 'pdf-text.json'))):
    print('BỎ QUA: kho này không có nguồn thô của bản dịch ngài Indacanda (HTML gốc, pdf-text.json)')
    _sys.exit(0)
import html, json, os, re, subprocess, sys, tempfile, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/bu-vb-ay2.json')
OUT = os.path.join(ROOT, 'site/vi/vinaya/bu-vb-ay2.html')
fails = []
def ok(c, m):
    if not c: fails.append(m)
d = json.load(open(SRC, encoding='utf-8'))
page = open(OUT, encoding='utf-8').read()
# 1. lời Việt trên trang đúng từng chữ với dữ liệu (bỏ thẻ nghiêng)
vn = re.findall(r'<div class="vn" lang="vi">(.*?)</div></div>', page, flags=re.S)
ok(len(vn) == len(d['units']), 'số hàng khác số khối')
for u, v in zip(d['units'], vn):
    ok(html.unescape(re.sub(r'</?i>', '', v)) == u['vi'], 'lời Việt khối %d khác dữ liệu' % u['n'])
# 2. chữ nghiêng đúng như dữ liệu
for u, v in zip(d['units'], vn):
    ok([html.unescape(x) for x in re.findall(r'<i>(.*?)</i>', v)] == (u.get('italic') or []), 'chữ nghiêng khối %d' % u['n'])
# 3. không lộ người duyệt, không chữ ṁ
ok('Ujudhammo' not in re.sub(r'Copyright © 2026 Ujudhammo\.', '', page), 'lộ tên người duyệt')
for k in ('reviewer', 'checked', 'pali_ids'): ok(k not in page, 'lộ trường ' + k)
ok(not any('ṁ' in x for x in re.findall(r'<div class="pl" lang="pi">(.*?)</div>', page, flags=re.S)), 'còn ṁ trong cột Pāli')
# 4. noindex, nguồn có đủ
ok('noindex' in page, 'thiếu noindex')
CREDIT = '<p>Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).</p><p>Pāli: Buddha Jayanti Tripitaka (Path Nirvana Foundation · tipitaka.lk, pitaka.lk · CC BY-ND 4.0). Chuyển tự từ chữ Sinhala, không sửa lời kinh.</p>'
ok('<aside class="note srcn">' + CREDIT + '</aside>' in page, 'khung ghi nguồn khác câu đã chốt')
# dòng ghi dịch giả ở mọi trang đọc: đúng câu Sư chốt 24/12/2026, chữ thuần
for folder in ('vinaya', 'sutta'):
    for f in sorted(os.listdir(os.path.join(ROOT, 'site/vi', folder))):
        if not f.endswith('.html') or f == 'index.html': continue
        box = re.search(r'<aside class="note srcn"><p>(.*?)</p>', open(os.path.join(ROOT, 'site/vi', folder, f), encoding='utf-8').read(), flags=re.S)
        ok(bool(box) and box.group(1) == 'Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).', 'dòng ghi dịch giả %s/%s' % (folder, f))
# đường dẫn đầu trang phải là Tạng Luật
c = re.search(r'<span class="crumb hide-s">.*?</span>\n', page, flags=re.S)
ok(bool(c) and 'Tạng Luật' in c.group(0) and 'Chính sách' not in c.group(0), 'đường dẫn đầu trang sai')
# logo đã có chữ Tipiṭaka: đường dẫn đứng sau không lặp lại chữ ấy, ở mọi trang Luật, Kinh
bars = 0
for folder, name in (('vinaya', 'Tạng Luật'), ('sutta', 'Tạng Kinh')):
    for f in sorted(os.listdir(os.path.join(ROOT, 'site/vi', folder))):
        if not f.endswith('.html'): continue
        top = re.search(r'<header class="top">.*?</header>', open(os.path.join(ROOT, 'site/vi', folder, f), encoding='utf-8').read(), flags=re.S).group(0)
        text = ' '.join(re.sub(r'<[^>]+>', ' ', top).split()); bars += 1
        ok(text == 'Tipiṭaka › ' + name, 'thanh đầu trang %s/%s: %s' % (folder, f, text))
# 5. trang có bản dịch chỉ một bản Pāli là BJT: không còn chữ, nhãn hay công tắc của bản khác (Sư chốt 23/12/2026).
# Từ 24/12/2026 ấn bản Mahāsaṅgīti có trang riêng ở /pali/ms/, nên hai tệp tìm được nêu tên ấn bản, nhưng không được có công tắc cũ
for s in ('data-pali', 'tk-pali', 'ed-ms', 'ed-bjt', 'SuttaCentral', 'Mahāsaṅgīti'): ok(s not in page, 'còn dấu của bản Pāli khác: ' + s)
ok('Mahāsaṅgīti' not in open(os.path.join(ROOT, 'site/assets/tk.css'), encoding='utf-8').read(), 'tk.css còn nhắc bản Pāli khác')
for f in ('reader.js', 'search.js', 'tk.css'):
    for s in ('data-pali', 'tk-pali', 'ed-ms', 'ed-bjt'): ok(s not in open(os.path.join(ROOT, 'site/assets', f), encoding='utf-8').read().replace("removeItem('tk-pali')", ''), f + ' còn công tắc chọn bản Pāli: ' + s)
# 5b. mọi trang Luật, Kinh có bản dịch, và cây thư mục, chỉ mục tìm của chúng: không chữ Mahāsaṅgīti, không liên kết tới /pali/ms/
seen = 0
for folder in ('vinaya', 'sutta'):
    for base, _, names in os.walk(os.path.join(ROOT, 'site/vi', folder)):
        for f in sorted(names):
            text = html.unescape(open(os.path.join(base, f), encoding='utf-8').read()); seen += 1
            for s in ('Mahāsaṅgīti', 'pali/ms/'): ok(s not in text, '%s/%s còn dấu của bản Mahāsaṅgīti: %s' % (folder, f, s))
ok(seen > 660, 'soi thiếu trang có bản dịch: %d' % seen)
# 5c. trang chủ, "ngã tư": ánh sáng theo con trỏ ở hai khung lớn và khối 2×2 (từng mất một phần khi đổi bố cục)
for l in ('vi', 'en'):
    home = open(os.path.join(ROOT, 'site', l, 'index.html'), encoding='utf-8').read()
    for c in ('tiers rv', 'grid rv'): ok(home.count('<div class="%s">' % c) == 1, 'trang chủ %s thiếu ánh sáng theo con trỏ: %s' % (l, c))
# 6. danh sách sửa dấu cách khớp dữ liệu; chỗ nghi chưa ghi bị bắt
SF = os.path.join(ROOT, 'tools/tamtang_space_fixes.py')
ok(subprocess.run([sys.executable, '-I', SF, 'check', SRC], capture_output=True).returncode == 0, 'kiểm dấu cách phải sạch')
ok('tai. Kín' in page and 'tai.Kín' not in page, 'trang phải có "tai. Kín"')
d2 = json.load(open(SRC, encoding='utf-8')); d2['translation']['fixes'] = []
t2 = tempfile.mkdtemp(); f2 = os.path.join(t2, 'x.json'); d2['units'][0]['vi'] = 'đối với tai.Kín'; json.dump(d2, open(f2, 'w', encoding='utf-8'), ensure_ascii=False)
ok(subprocess.run([sys.executable, '-I', SF, 'check', f2], capture_output=True).returncode != 0, 'chỗ nghi chưa ghi phải bị bắt'); shutil.rmtree(t2)
# 7. BJT: đủ và đúng thứ tự từng chữ
bj = json.load(open(os.path.join(ROOT, 'data/bjt/sample/bu-vb-ay2.bjt.json'), encoding='utf-8'))
def bjt_words(t):
    # chữ BJT theo thứ tự trên trang; bỏ thẻ dòng kệ trước, vì thẻ ấy nằm trong bjt-part
    t = re.sub(r'<span class="vl">(.*?)</span>', r'\1', t, flags=re.S)
    return [w for x in re.findall(r'<span class="bjt-part">(.*?)</span>', t, flags=re.S) for w in html.unescape(x).split()]
got = bjt_words(page)
ok(got == [w for b in bj['blocks'] for w in b['latin'].split()], 'chữ BJT trên trang khác tệp bài')
ok('Pāli (BJT) – Việt' in page, 'thiếu nhãn BJT')
# "Tripitaka" chỉ được đứng trong tên riêng của bộ sách, giữ đúng như họ viết (Sư quyết 24/12/2026, 19:46)
for s in ('Tripitaka', 'commit', 'lấy ngày', bj['source']['commit'][:10]): ok(s not in page.replace('Buddha Jayanti Tripitaka', ''), 'trang đọc còn chữ kỹ thuật: ' + s)
for s in ('id="tree"', 'tree.js', 'class="pager ui"', 'bu-vb-4-1.html'): ok(s in page, 'thiếu cây thư mục hoặc nút chuyển bài: ' + s)
# 7b. kệ: mỗi dòng của nguồn một hàng, đúng chỗ nguồn ngắt; văn xuôi thì không ngắt
lines = [' '.join(x.split()) for b in bj['blocks'] if '\n' in b['latin'] for x in b['latin'].split('\n')]
ok(lines and [html.unescape(x) for x in re.findall(r'<span class="vl">(.*?)</span>', page)] == lines, 'dòng kệ trên trang khác nguồn')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import bjt_page
ok(bjt_page.line_ends('a b\nc d e\nf') == [2, 5] and bjt_page.line_ends('a b') == [], 'đếm chỗ ngắt dòng sai')
ok(bjt_page.verse(['a', 'b'], []) == 'a b' and bjt_page.verse(['a', 'b'], [0, 2]) == 'a b', 'đoạn không có chỗ ngắt ở giữa thì để nguyên')
ok(bjt_page.verse(['a', 'b', 'c'], [2]) == '<span class="vl">a b</span> <span class="vl">c</span>', 'ngắt dòng kệ sai')
# 8. trang hai lớp BJT – Việt: dựng trên bản chép tạm với tệp xếp giả (mỗi mục BJT một hàng); kho thật không đổi
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import bjt_extract as X
TID = 'bu-vb-5-2-3'
def two_layer(publish, status):
    td = tempfile.mkdtemp()
    try:
        for x in ('tools', 'data', 'site'): shutil.copytree(os.path.join(ROOT, x), os.path.join(td, x))
        commit = json.load(open(os.path.join(td, 'data/bjt/source/MANIFEST.json'), encoding='utf-8'))['source_commit']
        b, _ = X.build(TID, {'file': 'vp-prj-4', 'start': (558, 5), 'end': (560, 11)}, commit)
        X.dump(b, os.path.join(td, 'data/bjt/two-layer.json'))
        a = {'text_id': TID, 'bjt': 'data/bjt/two-layer.json', 'source_commit': commit,
             'rows': {'k%d' % (i + 1): [[i, len(x['latin'].split()), x['content_hash'][:16]]] for i, x in enumerate(b['blocks'])}}
        if status: a['review'] = {'status': status}
        X.dump(a, os.path.join(td, 'data/bjt/align/%s.json' % TID))
        open(os.path.join(td, 'data/bjt/PUBLISH.txt'), 'w', encoding='utf-8').write(publish)
        out = os.path.join(td, 'site/vi/vinaya/%s.html' % TID); os.remove(out)
        r = subprocess.run([sys.executable, '-I', os.path.join(td, 'tools/tamtang_build_page.py'), os.path.join(td, 'data/tamtangpaliviet/vinaya/%s.json' % TID)], capture_output=True, text=True)
        p = open(out, encoding='utf-8').read() if os.path.exists(out) else None
        # dựng lại các trang chỉ có tiếng Việt thì không được đè lên trang song ngữ
        kept = p and subprocess.run([sys.executable, '-I', os.path.join(td, 'tools/tamtang_build_vi_pages.py')], capture_output=True).returncode == 0 and open(out, encoding='utf-8').read() == p
        return r.returncode, r.stderr, p, b, kept
    finally: shutil.rmtree(td)
for pub, st, why in (('bu-vb-ay2\n', 'đã duyệt', 'ngoài danh sách trắng'), ('bu-vb-ay2\n%s\n' % TID, 'chờ duyệt', 'tệp xếp chờ duyệt'), ('bu-vb-ay2\n%s\n' % TID, None, 'tệp xếp không ghi trạng thái')):
    c, err, p, _, _ = two_layer(pub, st); ok(c != 0 and p is None, 'trang hai lớp phải bị từ chối: ' + why)
    ok('Traceback' not in err, 'từ chối phải có lời báo rõ: ' + why)
c, err, p, b, kept = two_layer('bu-vb-ay2\n%s\n' % TID, 'đã duyệt')
ok(c == 0 and p is not None, 'không dựng được trang hai lớp: ' + err[-300:])
if p:
    dv = json.load(open(os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % TID), encoding='utf-8'))
    vn = re.findall(r'<div class="vn" lang="vi">(.*?)</div></div>', p, flags=re.S)
    ok([html.unescape(re.sub(r'<[^>]+>', '', v)) for v in vn] == [u['vi'] for u in dv['units']], 'trang hai lớp: lời Việt khác dữ liệu')
    got = bjt_words(p)
    ok(got == [w for x in b['blocks'] for w in x['latin'].split()], 'trang hai lớp: chữ BJT khác tệp bài')
    ok(all(s not in p for s in ('data-pali', 'ed-ms', 'ed-bjt', 'SuttaCentral')), 'trang hai lớp không được có dấu của bản Mahāsaṅgīti')
    ok('Pāli (BJT) – Việt' in p and CREDIT in p and 'noindex' in p, 'trang hai lớp thiếu nhãn, nguồn hoặc noindex')
    ok('id="fr1" href="#fn1"' in p and 'id="fn1"' in p and p.count('class="fn"') == len(dv['footnotes']), 'trang hai lớp thiếu chú thích')
    ok(kept, 'dựng trang tiếng Việt đã đè lên trang hai lớp')
# 9. trang mở đầu chương có Pāli vẫn giữ mô tả chương và danh sách bài
ch = open(os.path.join(ROOT, 'site/vi/vinaya/bu-vb-5.html'), encoding='utf-8').read()
nav = re.search(r'<nav class="chl[^>]*>.*?</nav>', ch, flags=re.S)
ok(bool(nav) and len(re.findall(r'href="bu-vb-5-\d+-\d+\.html"', nav.group(0))) == 30, 'trang chương 5 mất danh sách 30 bài')
ok('class="chd ui"' in ch, 'trang chương 5 mất mô tả chương')
# 10. bài chỉ có tên bằng số (chương Sekhiya) vẫn có tên ở đầu trang và ở thẻ tiêu đề; chương 8 giữ danh sách 75 bài
for i in sorted(bjt_page.published(ROOT)):
    pg = open(os.path.join(ROOT, 'site/vi/vinaya/%s.html' % i), encoding='utf-8').read()
    ok(re.search(r'<h1>[^<]+</h1>', pg) and not re.search(r'<title>\s*·', pg), 'trang không có tên: ' + i)
sk = open(os.path.join(ROOT, 'site/vi/vinaya/bu-vb-8.html'), encoding='utf-8').read()
ok(len(re.findall(r'<li><a href="bu-vb-8-\d+-\d+\.html">', sk)) == 75, 'trang chương 8 mất danh sách 75 bài')
# 10. tên bài hạ xuống chữ thường vẫn giữ hoa chữ đầu của địa danh
v1 = open(os.path.join(ROOT, 'site/vi/vinaya/bu-vb-1.html'), encoding='utf-8').read()
ok('<h1>Chương Verañjā</h1>' in v1 and '<title>Chương Verañjā ·' in v1, 'tên bài chương 1 mất chữ hoa của địa danh Verañjā')
print('ĐẠT' if not fails else 'LỖI:\n- ' + '\n- '.join(fails)); sys.exit(1 if fails else 0)
