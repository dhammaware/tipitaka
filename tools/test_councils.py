# Kiểm trang Các kỳ Kết tập (site/vi/councils.html, site/en/councils.html). Chạy: python3 -I tools/test_councils.py
# Câu Pāli phải đúng từng chữ như đã duyệt; câu dẫn BJT phải có thật ở đoạn được liên kết; bảng ấn bản khớp mục lục đang mở; còn noindex.
import html
import json
import os
import re

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'site')
CREDIT = 'Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).'
# 17 câu làm chứng (26/12/2026). Chỉ câu đầu có chính văn trong kho để so; các câu sau lấy từ Chú giải, sử liệu và bia ký.
QUOTES = '''upāli dāsako ceva soṇako siggavo tathā, moggaliputtena pañcamā ete jambusirivhaye
tathāgatassa parinibbānato dvinnaṃ vassasatānaṃ upari aṭṭhārasame vasse … ekarajjābhisekaṃ pāpuṇi
Rañño sattarase vasse
pañcatiṃsādhike dvivassasate sampatte tatiyasaṅgītiṃ saṅgāyitvā
thūpārāme aṭṭhasaṭṭhi bhikkhusahassāni sannipatiṃsu
catutthasaṃgītiṃ akāsi
Ciraṭṭhitatthaṃ dhammassa, potthakesu likhāpayuṃ
pañcamaṃ dhammasaṃgītisadisam eva akāsi
catutthasaṅgītiyeva nāmāti veditabbā … catutthasaṅgītisadisā hi potthakārohasaṅgītīti
tettiṃsādhikacatusate sampatte potthakāruḷaṃ akaṃsūti
chapaṇṇāsādhikanavavassasatātikkante
dhammavinayasaṃgāyitasadisam eva
Dhammāsoko’va so kāsi, saṅgahaṃ piṭakattaye
Kāretvā dhammasaṅgītiṃ parisodheti sāsanaṃ
bhinditvā mūlasaṃgahaṃ aññaṃ akaṃsu saṃgahaṃ
navamāsaṃ tatiyasaṅgītiṃ akāsi
āyasmantaṃ ānandaṃ paṭicchāpesuṃ'''.split('\n')

# Các vị có khung giải thích trong bảng Dòng thời gian, theo thứ tự hàng
PEOPLE = ['Devānampiyatissa', 'Mahāariṭṭha', 'Vaṭṭagāmaṇi', 'Dhātusena', 'Kumāradhātusena', 'Parakkamabāhu', 'Dhammakitti', 'Tilokarāja', 'Rama I', 'Hikkaḍuve Siri Sumaṅgala', 'Mindon']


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
    cited = [(q, re.search(r'href="([^"]+)"', note)) for q, note in quotes[:1]]
    assert len(cited) == 1 and all(link for _, link in cited)
    for quote, link in cited:
        assert fold(quote) in fold(target(lang, link[1])), ('đoạn được dẫn không có câu này', quote)

    ids = re.findall(r'\bid="([^"]+)"', raw)
    assert len(ids) == len(set(ids)), 'trùng neo'
    hrefs = re.findall(r'<a [^>]*?href="([^"]+)"', main)
    for href in hrefs:
        target(lang, href)
        assert lang == 'vi' or '/pali/' not in href or 'lang=en' in href, ('trang Anh phải mở trang Pāli bằng tiếng Anh', href)
    for button in re.findall(r'aria-controls="(i-[^"]+)"', main):
        assert button in ids, 'nút (i) thiếu lời giải'
    # Khung tóm tắt: chín liên kết sang kinh điển trên mỗi trang đều có khung, vẫn mở đúng bài, mỗi khung nói đúng bài của nó
    summaries = dict(re.findall(r'<div class="itip" id="(s-[^"]+)" hidden>(.*?)</div>', main))
    linked = [(os.path.basename(href.split('?')[0].split('#')[0])[:-5] if 'index' not in href else href.split('/index')[0].split('/')[-1], key)
              for href, key in re.findall(r'<a href="([^"]+)" data-summary="([^"]+)"', main)]
    assert linked == [('cv-11', 's-rajagaha'), ('cv-12-1', 's-vesali'), ('vp-pv-1-1-1', 's-lineage'), ('bjt', 's-bjt'), ('ms', 's-mahasangiti'),
                      ('vinaya', 's-vietnamese'), ('cv-11', 's-rajagaha'), ('cv-12-1', 's-vesali'), ('vp-pv-1-1-1', 's-lineage')], ('liên kết có khung', lang, linked)
    # Khung nhân vật: mỗi vị một lần trong bảng Dòng thời gian, mỗi khung ghi nguồn
    people = re.findall(r'<span class="who" role="button" tabindex="0" data-summary="(p-[^"]+)">([^<]+)</span>', main)
    figures = dict(re.findall(r'<div class="itip" id="(p-[^"]+)" hidden>(.*?)</div>', main))
    assert [name for _, name in people] == PEOPLE and main.count('class="who"') == len(PEOPLE), ('nhân vật có khung', lang, people)
    assert list(figures) == [key for key, _ in people], ('khung nhân vật thừa hoặc thiếu', lang)
    for key, name in people:
        assert name in text(figures[key].split('</b>')[0]) and re.search(r'<p class="from">(Theo|From) ', figures[key]), ('khung nhân vật', lang, key)
    assert lang == 'en' or not re.search(r'\b[Nn]gài\b|nhập diệt|Niết [Bb]àn', ' '.join(figures.values())), 'cách gọi trong khung nhân vật'
    assert set(summaries) == {key for _, key in linked}, ('khung thừa hoặc thiếu', lang)
    assert len(re.findall(r'<a [^>]*?href="[^"#]*(?:vinaya|pali)/', main)) == len(linked), ('liên kết kinh điển chưa có khung', lang)
    facts = {'vi': {'s-rajagaha': ('Ba tháng', 'năm trăm', 'Dīpavaṃsa'), 's-vesali': ('Một trăm năm', 'bảy trăm', 'mười điều', 'tụng phẩm thứ nhất'), 's-lineage': ('trưởng lão Upāli', 'trưởng lão Mahinda', '1–14')},
             'en': {'s-rajagaha': ('Three months', 'five hundred', 'Dīpavaṃsa'), 's-vesali': ('A hundred years', 'seven hundred', 'ten points', 'first recitation'), 's-lineage': ('Venerable Upāli', 'Venerable Mahinda', '1–14')}}[lang]
    # Lời trong khung bản Việt (duyệt 26/12/2026): "trưởng lão" thay "ngài", "nhập niết bàn" viết thường
    assert lang == 'en' or not re.search(r'\b[Nn]gài\b|nhập diệt|Niết [Bb]àn', ' '.join(summaries.values())), 'cách gọi trong khung tóm tắt'
    for key, words in facts.items():
        assert all(word in text(summaries[key]) for word in words), ('khung tóm tắt thiếu dữ kiện', lang, key)
    assert 'src="../assets/councils.js"' in raw, lang
    # Tài liệu khảo cứu: lời văn không chỉ cách dùng chuột
    assert not re.search(r'chuột|bấm vào|pointer|hover|click', text(main), re.I), ('lời văn chỉ cách dùng', lang)
    # Hai bản cùng khung: cùng mục, cùng số hàng bảng, cùng số liên kết
    outline[lang] = (re.findall(r'<section id="([^"]+)"', main), main.count('<tr>'), [h.replace('?lang=en', '').replace('../vi/', '') for h in hrefs if h != '../vi/'])
assert outline['vi'] == outline['en'], 'bản Việt và bản Anh lệch khung'
assert [re.findall(r'<table class="([^"]+)"', read(l + '/councils.html')) for l in ('vi', 'en')] == [['cov timeline aside', 'cov counts', 'cov', 'cov', 'cov aside', 'cov figures aside', 'cov aside', 'cov aside', 'cov credits aside']] * 2, 'kiểu bảng'
assert outline['vi'][0] == ['introduction', 'timeline', 'traditions', 'origins', 'preservation', 'editions', 'numbers', 'sources'], outline['vi'][0]
# Cột mốc thời gian (duyệt 26/12/2026): mỗi số đều kèm hệ năm; chỗ nguồn không nêu thì "Chưa ghi"; hai bản cùng số
MARKS = {'vi': ['Mùa an cư đầu tiên', '100 s.ĐP', '235 s.ĐP', 'Chưa ghi sau năm 236 s.ĐP', '433 hoặc 450 s.ĐP', 'Chưa ghi', '1587 s.ĐP 1708 hoặc 1709 s.ĐP', '1939 s.ĐP khoảng 1396 TL',
                'Khoảng 1477 TL PL 2020', '1788 TL PL 2331', '1865 TL', '1871 TL PL 2415 theo Miến Điện', '1954–1956 TL PL 2498–2500 theo Miến Điện'],
         'en': ['The first rains retreat', '100 AN', '235 AN', 'Not recorded after 236 AN', '433 or 450 AN', 'Not recorded', '1587 AN 1708 or 1709 AN', '1939 AN about 1396 CE',
                'About 1477 CE BE 2020', '1788 CE BE 2331', '1865 CE', '1871 CE BE 2415, Burmese reckoning', '1954–1956 CE BE 2498–2500, Burmese reckoning']}
for lang, terms in (('vi', ('s.ĐP', 'TL', 'PL', 'Chưa ghi', '2415', '2414')), ('en', ('AN', 'CE', 'BE', 'Not recorded', '2415', '2414'))):
    raw = read(lang + '/councils.html')
    table = raw.split('<table class="cov timeline aside">')[1].split('</table>')[0]
    assert [text(mark) for mark in re.findall(r'<th scope="row">(.*?)</th>', table)] == MARKS[lang], ('cột mốc thời gian', lang)
    note = text(raw.split('id="i-year" hidden>')[1].split('</div>')[0])
    assert all(term in note for term in terms), ('nút (i) thiếu lời giải ký hiệu', lang)
    row = next(r for r in re.findall(r'<tr>.*?</tr>', raw.split('<table class="cov figures aside">')[1]) if '1587' in r)
    assert '1708' in row and '1709' in row, ('bảng số không khớp thiếu hàng 1587', lang)
# Bảng cách đếm: hai bản cùng số thứ tự ở cột Miến Điện và Thái Lan; mọi nguồn thêm đều có nhãn
COUNTS = [('1, 2, 3', '1, 2, 3'), ('–', '4'), ('4', '5'), ('–', '6'), ('–', '7'), ('–', '8'), ('–', '9'), ('–', None), ('5', None), ('6', None)]
for lang, columns, labels in (('vi', ('Miến Điện', 'Thái Lan'), ('Đã đối chiếu nguyên văn', 'Nguồn gián tiếp')), ('en', ('Myanmar', 'Thailand'), ('Checked against the source text', 'Secondary source'))):
    raw = read(lang + '/councils.html')
    section = raw.split('<section id="traditions">')[1].split('</table>')[0]
    cells = [re.findall(r'<td data-l="%s">(.*?)</td>' % column, section) for column in columns]
    assert '<th scope="col">%s</th>' % ('Sự kiện' if lang == 'vi' else 'Event') in section, ('tên cột đầu của bảng cách đếm', lang)
    assert [(a, b if len(b) < 9 else None) for a, b in zip(*cells)] == COUNTS, ('bảng cách đếm lệch', lang)
    extra = re.findall(r'<td data-l="(?:Nhãn|Label)">(.*?)</td>', raw)
    assert len(extra) == 13 and set(extra) == set(labels), ('nguồn thiếu nhãn', lang)
# Bảng của Saddhammasaṅgaha: tên cột ngắn, phần giải thích nằm trong nút (i), ở đầu cột và ở câu trên bảng cho màn hẹp
for lang, names, term in (('vi', ['Sự kiện', 'Thời điểm', 'Giải thích'], 'sau khi Đức Phật nhập niết bàn'), ('en', ['Event', 'Time', 'Explanation'], 'after the Buddha’s Parinibbāna')):
    raw = read(lang + '/councils.html')
    table = raw.split('id="i-when" hidden>')[1].split('</table>')[0]
    heads = [re.sub(r'<button.*?</button>', '', head).strip() for head in re.findall(r'<th scope="col">(.*?)</th>', table)]
    assert heads == names and all(table.count('data-l="%s"' % name) == 5 for name in names[1:]), ('tên cột bảng Saddhammasaṅgaha', lang, heads)
    assert raw.count('aria-controls="i-when"') == 2 and term in table.split('</div>')[0], ('nút (i) cột thời điểm', lang)
# Phần mở bài đứng tự nhiên dưới tên bài: không tiêu đề, không có trong mục lục; mọi phần còn lại đều có trong mục lục
for lang, name in (('vi', 'Dẫn nhập'), ('en', 'Introduction')):
    raw = read(lang + '/councils.html')
    opening = raw.split('<section id="introduction" aria-label="%s">' % name)[1].split('</section>')[0]
    assert '<h2' not in opening and opening.count('<p>') - opening.count('hidden><p>') == 2, ('phần mở bài', lang)
    contents = raw.split('<nav class="ctoc')[1].split('</nav>')[0]
    assert re.findall(r'href="#([^"]+)"', contents) == outline['vi'][0][1:], ('mục lục đầu trang', lang)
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
ABHIDHAMMA_BOOKS = ['Dhammasaṅgaṇī', 'Vibhaṅga', 'Dhātukathā', 'Puggalapaññatti', 'Kathāvatthu', 'Yamaka', 'Paṭṭhāna']
# Cây thư mục ghi tên sách kèm "pakaraṇa" và có biến âm trước đuôi ấy, nên so phần đầu của tên
assert [t[:6] for t in scope['bjt']['abhidhamma']] == [b[:6] for b in ABHIDHAMMA_BOOKS], scope['bjt']['abhidhamma']
for lang in ('vi', 'en'):
    row = re.search(r'<tr><th scope="row"><a href="\.\./pali/bjt/index.*?</tr>', read(lang + '/councils.html'), re.S)[0]
    assert ', '.join(ABHIDHAMMA_BOOKS) in text(row), ('bảng ấn bản thiếu sách Thắng Pháp', lang)
    # Bản dịch Tạng Luật đã đủ 9 tập; hai chương kể kết tập phải có liên kết ngay trong bảng
    row = re.search(r'<tr><th scope="row"><a href="[^"]*vinaya/index\.html"[^>]*>.*?</tr>', read(lang + '/councils.html'), re.S)[0]
    assert '1–9' in text(row) and all('vinaya/%s.html"' % page in row for page in ('cv-11', 'cv-12-1')), ('bảng ấn bản thiếu hai chương kết tập', lang)
assert scope['ms']['sutta'] == ['Trường Bộ', 'Trung Bộ', 'Tương Ưng Bộ', 'Tăng Chi Bộ', 'Tiểu Bộ'] and set(scope['ms']) == {'vinaya', 'sutta', 'abhidhamma'}, scope['ms']
assert scope['ms']['abhidhamma'] == ['Dhammasaṅgaṇī', 'Vibhaṅga', 'Dhātukathā', 'Puggalapaññatti', 'Kathāvatthu', 'Yamaka', 'Paṭṭhānapakaraṇa'], scope['ms']['abhidhamma']
assert scope['ms']['vinaya'] == ['Mahāvibhaṅga', 'Bhikkhunivibhaṅga', 'Mahāvagga', 'Cūḷavagga', 'Parivāra', 'Dvemātikāpāḷi'], scope['ms']['vinaya']

# Lối vào đã mở theo lời duyệt 27/12/2026: đúng Trang chủ, mục lục hai ấn bản Pāli và trang Chính sách; không trang nào khác
# trang chủ và trang Chính sách của mỗi ngôn ngữ đang mở (languages.json), cùng hai mục lục Pāli
with open(os.path.join(SITE, 'assets', 'i18n', 'languages.json'), encoding='utf-8') as f:
    CODES = [l['code'] for l in json.load(f)['languages'] if l['live']]
ENTRIES = {os.path.join(*p.split('/')) for p in ['pali/bjt/index.html', 'pali/ms/index.html'] + ['%s/%s' % (c, n) for c in CODES for n in ('index.html', 'privacy.html')]}
linked = set()
for folder, _, names in os.walk(SITE):
    for name in names:
        if name.endswith(('.html', '.js', '.json')) and name != 'councils.html':
            path = os.path.join(folder, name)
            with open(path, encoding='utf-8') as f:
                if 'councils.html' in f.read():
                    linked.add(os.path.relpath(path, SITE))
assert linked == ENTRIES, ('lối vào khác danh sách đã duyệt', linked ^ ENTRIES)
print('ĐẠT')
