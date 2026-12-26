# Kiểm trang Các kỳ Kết tập (site/vi/councils.html, site/en/councils.html). Chạy: python3 -I tools/test_councils.py
# Câu Pāli phải đúng từng chữ như đã duyệt; câu dẫn BJT phải có thật ở đoạn được liên kết; bảng ấn bản khớp mục lục đang mở; còn noindex.
import html
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
CREDIT = 'Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).'
# 18 câu làm chứng đã duyệt ở đề cương 2.2 (25/12/2026). Chín câu cuối lấy từ Chú giải và sử liệu, kho này không có chính văn để so lại.
QUOTES = '''Atha kho āyasmā mahākassapo ekenūnapañcaarahantasatāni uccini.
saṅgho appaññattaṃ na paññāpeti paññattaṃ na samucchindati
yatheva mayā bhagavato sammukhā sutaṃ sammukhā paṭiggahitaṃ tathevāhaṃ dhāressāmīti
dhammavinayasaṅgītiṃ vasanto guhamuttame
vassasataparinibbute bhagavati
āciṇṇakappo kho āvuso ekacco kappati ekacco na kappatīti
Atha kho therā bhikkhū vālikārāmaṃ agamaṃsu
satta bhikkhusatāni anūnāni anadhikāni ahesuṃ
upāli dāsako ceva soṇako siggavo tathā, moggaliputtena pañcamā ete jambusirivhaye
Vebhārapabbatapasse sattapaṇṇiguhādvāre kātuṃ yuttaṃ
sattahi māsehi saṅgītaṃ … aṭṭhahi māsehi niṭṭhitā … navahi māsehi niṭṭhitā
tathāgatassa parinibbānato dvinnaṃ vassasatānaṃ upari aṭṭhārasame vasse … ekarajjābhisekaṃ pāpuṇi
thūpārāme aṭṭhasaṭṭhi bhikkhusahassāni sannipatiṃsu
āyasmantaṃ ānandaṃ paṭicchāpesuṃ
Rañño sattarase vasse
Ciraṭṭhitatthaṃ dhammassa, potthakesu likhāpayuṃ
pañcatiṃsādhike dvivassasate sampatte tatiyasaṅgītiṃ saṅgāyitvā
catutthasaṅgītiyeva nāmāti veditabbā'''.split('\n')


def read(path):
    with open(os.path.join(SITE, path), encoding='utf-8') as f:
        return f.read()


def text(fragment):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<sup>.*?</sup>|<[^>]+>', '', fragment))).strip()


def fold(value):
    """Chỉ giữ chữ: BJT chuyển tự không viết hoa, dấu câu khác nhau giữa hai ấn bản."""
    return re.sub(r'[^\w]', '', value.lower())


def target(base, href):
    """Chữ của đoạn được liên kết tới; báo lỗi khi tệp hoặc neo không có."""
    path, _, anchor = href.partition('#')
    path = path.split('?')[0]
    raw = read(os.path.normpath(os.path.join(base, path)) if path else base + '/councils.html')
    if not anchor:
        return ''
    assert raw.count('id="%s"' % anchor) == 1, ('neo không có đích', href)
    return text(raw.split('id="%s"' % anchor)[1].split('>', 1)[1].split('<div class="rw')[0])


outline = {}
for lang in ('vi', 'en'):
    raw = read(lang + '/councils.html')
    main = raw.split('<main')[1].split('</main>')[0]
    assert '<meta name="robots" content="noindex, nofollow">' in raw and raw.count('<h1') == 1, lang
    assert '!' not in text(main), 'không dùng dấu chấm than'

    quotes = re.findall(r'<li><b>.*?</b><q lang="pi">(.*?)</q><span>(.*?)</span></li>', main)
    assert [q for q, _ in quotes] == QUOTES, 'câu Pāli khác bản đã duyệt'
    cited = [(q, re.search(r'href="([^"]+)"', note)) for q, note in quotes[1:9]]
    assert len(cited) == 8 and all(link for _, link in cited)
    for quote, link in cited:
        assert fold(quote) in fold(target(lang, link[1])), ('đoạn được dẫn không có câu này', quote)
    assert fold('ekenūnāni pañca arahantasatāni') in fold(target(lang, '../pali/bjt/vinaya/vp-cv-11-1.html#k8'))

    ids = re.findall(r'\bid="([^"]+)"', raw)
    assert len(ids) == len(set(ids)), 'trùng neo'
    hrefs = re.findall(r'<a [^>]*?href="([^"]+)"', main)
    for href in hrefs:
        target(lang, href)
        assert lang == 'vi' or '/pali/' not in href or 'lang=en' in href, ('trang Anh phải mở trang Pāli bằng tiếng Anh', href)
    for button in re.findall(r'aria-controls="(i-[^"]+)"', main):
        assert button in ids, 'nút (i) thiếu lời giải'
    # Hai bản cùng khung: cùng mục, cùng số hàng bảng, cùng số liên kết
    outline[lang] = (re.findall(r'<section id="([^"]+)"', main), main.count('<tr>'), [h.replace('?lang=en', '').replace('../vi/', '') for h in hrefs if h != '../vi/'])
assert outline['vi'] == outline['en'], 'bản Việt và bản Anh lệch khung'
assert outline['vi'][0] == ['introduction', 'first-councils', 'findings', 'timeline', 'traditions', 'preservation', 'editions', 'open-questions', 'sources'], outline['vi'][0]
# Bảng cách đếm: hai bản cùng số thứ tự ở cột Miến Điện và Thái Lan; mọi nguồn thêm đều có nhãn
COUNTS = [('1, 2, 3', '1, 2, 3'), ('–', '4'), ('4', '5'), ('–', '6'), ('–', '7'), ('–', '8'), ('–', '9'), ('–', None), ('5', None), ('6', None)]
for lang, columns, labels in (('vi', ('Miến Điện', 'Thái Lan'), ('Đã đối chiếu nguyên văn', 'Nguồn gián tiếp')), ('en', ('Myanmar', 'Thailand'), ('Checked against the source text', 'Secondary source'))):
    raw = read(lang + '/councils.html')
    section = raw.split('<section id="traditions">')[1].split('</table>')[0]
    cells = [re.findall(r'<td data-l="%s">(.*?)</td>' % column, section) for column in columns]
    assert [(a, b if len(b) < 9 else None) for a, b in zip(*cells)] == COUNTS, ('bảng cách đếm lệch', lang)
    extra = re.findall(r'<td data-l="(?:Nhãn|Label)">(.*?)</td>', raw)
    assert len(extra) == 15 and set(extra) == set(labels), ('nguồn thiếu nhãn', lang)
assert CREDIT in read('vi/councils.html') and 'Bhikkhu Indacanda (tamtangpaliviet.net)' in read('en/councils.html')

# Ảnh: đúng năm tấm đã duyệt (26/12/2026), có tệp, có lời tả, ghi công và địa chỉ giấy phép bằng chữ
PHOTOS = {'sattapanni-cave': ('Anandajoti Bhikkhu', 'CC BY-SA 3.0', 'creativecommons.org/licenses/by-sa/3.0'),
          'thuparama': ('A.Savin', 'Free Art License', 'artlibre.org/licence/lal/en'),
          'kuthodaw-slab': ('Anandajoti Bhikkhu', 'CC BY-SA 3.0', 'creativecommons.org/licenses/by-sa/3.0'),
          'mahapasana-cave': ('Kantabon', 'CC BY-SA 4.0', 'creativecommons.org/licenses/by-sa/4.0'),
          'wat-chet-yot': ('Anandajoti Bhikkhu', 'CC BY-SA 3.0', 'creativecommons.org/licenses/by-sa/3.0')}
files = {'%s-%d.jpg' % (name, width) for name in PHOTOS for width in (640, 1000)}
assert set(os.listdir(os.path.join(SITE, 'assets', 'councils'))) == files, 'thư mục ảnh khác danh sách đã duyệt'
for lang, resized, today in (('vi', 'đã thu nhỏ', 'ngày nay'), ('en', 'resized', 'today')):
    raw = read(lang + '/councils.html')
    figures = re.findall(r'<figure class="photo.*?</figure>', raw, re.S)
    assert len(figures) == raw.count('<img src="../assets/councils/') == len(PHOTOS), lang
    credits = raw.split('id="photo-credits"')[1].split('</table>')[0]
    rows = re.findall(r'<tr><th scope="row">.*?</tr>', credits, re.S)
    assert len(rows) == len(PHOTOS), lang
    for figure, row, (name, (author, licence, address)) in zip(figures, rows, PHOTOS.items()):
        assert set(re.findall(r'councils/([\w-]+\.jpg)', figure)) == {name + '-640.jpg', name + '-1000.jpg'}, (lang, name)
        assert re.search(r' alt="[^"]{10,}"', figure), ('ảnh thiếu lời tả', lang, name)
        assert author + ', ' + licence + ', ' + resized in text(figure), ('chú thích thiếu ghi công', lang, name)
        assert author in text(row) and licence + ', ' + address in text(row), ('bảng ảnh thiếu ghi công', lang, name)
    assert today in text(figures[list(PHOTOS).index('mahapasana-cave')]), 'chú thích hang Mahāpāsāṇa phải nói rõ là ảnh ngày nay'

# Bảng ấn bản nói đúng phần đang mở. Mở thêm phần nào thì sửa bảng ở cả hai trang rồi sửa dòng này.
scope = {e: {p['k']: [b['t'] for b in p['c']] for p in json.loads(read('pali/%s/tree.json' % e))} for e in ('bjt', 'ms')}
assert set(scope['bjt']) == {'vinaya', 'sutta', 'abhidhamma'} and len(scope['bjt']['sutta']) == 5, scope['bjt']
ABHIDHAMMA_BOOKS = ['Dhammasaṅgaṇī', 'Vibhaṅga', 'Dhātukathā', 'Puggalapaññatti']
# Cây thư mục ghi tên sách kèm "pakaraṇa" và có biến âm trước đuôi ấy, nên so phần đầu của tên
assert [t[:7] for t in scope['bjt']['abhidhamma']] == [b[:7] for b in ABHIDHAMMA_BOOKS], scope['bjt']['abhidhamma']
for lang in ('vi', 'en'):
    row = re.search(r'<tr><th scope="row"><a href="\.\./pali/bjt/index.*?</tr>', read(lang + '/councils.html'), re.S)[0]
    assert ', '.join(ABHIDHAMMA_BOOKS) in text(row), ('bảng ấn bản thiếu sách Thắng Pháp', lang)
assert scope['ms'] == {'sutta': ['Trường Bộ', 'Trung Bộ']}, scope['ms']

# Trang còn chờ duyệt: chưa trang nào khác dẫn tới
for folder, _, names in os.walk(SITE):
    for name in names:
        if name.endswith(('.html', '.js', '.json')) and name != 'councils.html':
            with open(os.path.join(folder, name), encoding='utf-8') as f:
                assert 'councils.html' not in f.read(), ('đã có lối vào', name)
print('ĐẠT')
