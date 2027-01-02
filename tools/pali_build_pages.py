# Dựng trang đọc và mục lục nguyên bản Pāli: site/pali/bjt/ (Tích Lan) và site/pali/ms/ (Miến Điện), từ data/pali/.
# Trang nào chứa bài nào lấy theo tệp kê pages-*.json, chỗ bắt đầu của bài lấy theo units-*.json; chỉ bài đã nạp dữ liệu mới có trang.
# Trang chỉ mang chữ La-tinh; chữ Sinhala, chữ Myanmar do trình duyệt dựng khi người đọc bật (pali-script.js, pali.js), nên tắt JavaScript vẫn đọc trọn bài.
# Lời kinh giữ nguyên từng chữ. Chỉ đổi cách trình bày: dấu ** thành chữ đậm, __ thành gạch dưới, {1} thành số chú thích, cặp $$ quanh tên tụng phẩm thì bỏ,
# mục chỉ có vạch ngăn (<hr/>, ------------) thì bỏ (cùng cách với trang Luật /vi/vinaya, Sư chốt 23/12/2026).
# Mỗi địa chỉ một trang, nhãn Việt và Anh nằm cùng trang; bản Anh mở bằng ?lang=en, không lưu lựa chọn này.
# Chạy: python3 -I tools/pali_build_pages.py
import collections
import difflib
import glob
import functools
import html
import json
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page
import pali_load_bjt
import search_index
import tamtang_build_page
import vinaya_links

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'pali')
OUT = os.path.join(ROOT, 'site', 'pali')
E = html.escape

SEAL = '<path d="M12 6.5C10 5 7 4.5 3 4.5v14c4 0 7 .5 9 2 2-1.5 5-2 9-2v-14c-4 0-7 .5-9 2zM12 6.5v14"/>'
PITAKAS = {'vinaya': ('Tạng Luật', 'Vinaya Piṭaka'), 'sutta': ('Tạng Kinh', 'Sutta Piṭaka'), 'abhidhamma': ('Tạng Thắng Pháp', 'Abhidhamma Piṭaka')}      # thứ tự Tạng; khoá cũng là tên thư mục trang và khoá k trong tree.json
PITAKA = PITAKAS['sutta']
RULES = {'<hr/>', '------------'}      # vạch ngăn trình bày, đứng riêng một mục, không phải chữ (như bjt_extract.RULES)
# Bảng khai báo các bộ được dựng trang, theo thứ tự sách. Khoá là chữ đầu mã bài ở cả hai ấn bản, cũng là tên thư mục data/pali/ms/sutta/<khoá>/.
# Bộ chưa có trong bảng thì không có trang, dù đã nạp dữ liệu.
#   name    tên Việt, tên Anh          pali    tên Pāli ở mục lục          last    số bài của bộ
#   vaggas  (tên phẩm, số bài đầu tiên của phẩm trong bộ, phần đầu mã bài BJT của phẩm: 'dn-2' cho dn-2-1, dn-2-2…)
#   prose   đầu mã câu Mahāsaṅgīti của các đoạn văn xuôi có nhịp giống kệ
#   verse   mã câu Mahāsaṅgīti của các dòng kệ máy không tự nhận ra (kệ ba dòng, câu lẻ cuối kệ, dòng chỉ người nói)
#   only    chỉ dựng ở ấn bản này; không có thì dựng ở cả hai
#   fold    tầng tựa làm khung gập ở mục lục: Tương Ưng là tầng 1 (tương ưng, trong từng sách), Tăng Chi là tầng 0 (chương pháp số, nipāta), Tiểu Bộ là tầng 0 (sách)
#   books   chỉ dựng các sách này của bộ (phần thứ hai của mã bài); sách khác dù đã nạp dữ liệu vẫn chưa có trang
#   pitaka  Tạng của bộ, mặc định sutta; vp là Tạng Luật (không chia bộ: tầng trên cùng là sách, tên lấy từ tựa trong nguồn, xem vinaya_parse)
# Bộ không có vaggas (Tương Ưng, Tăng Chi, Tiểu Bộ) thì các tầng sách, tương ưng, phẩm lấy thẳng từ tựa trong nguồn (bjt_tiers), không gõ tay.
NIKAYAS = {
    'dn': {
        'name': ('Trường Bộ', 'Dīgha Nikāya'), 'pali': 'Dīghanikāya', 'last': 34,
        'vaggas': (('Sīlakkhandhavagga', 1, 'dn-1'), ('Mahāvagga', 14, 'dn-2'), ('Pāthikavagga', 24, 'dn-3')),
        'prose': ('dn15:35.', 'dn16:3.33.'),      # tám giải thoát ở hai bài
        'verse': (),
    },
    'mn': {
        'name': ('Trung Bộ', 'Majjhima Nikāya'), 'pali': 'Majjhimanikāya', 'last': 152,
        'vaggas': (('Mūlapariyāyavagga', 1, 'mn-1-1'), ('Sīhanādavagga', 11, 'mn-1-2'), ('Opammavagga', 21, 'mn-1-3'),
                   ('Mahāyamakavagga', 31, 'mn-1-4'), ('Cūḷayamakavagga', 41, 'mn-1-5'), ('Gahapativagga', 51, 'mn-2-1'),
                   ('Bhikkhuvagga', 61, 'mn-2-2'), ('Paribbājakavagga', 71, 'mn-2-3'), ('Rājavagga', 81, 'mn-2-4'),
                   ('Brāhmaṇavagga', 91, 'mn-2-5'), ('Devadahavagga', 101, 'mn-3-1'), ('Anupadavagga', 111, 'mn-3-2'),
                   ('Suññatavagga', 121, 'mn-3-3'), ('Vibhaṅgavagga', 131, 'mn-3-4'), ('Saḷāyatanavagga', 143, 'mn-3-5')),
        # biết tâm người khác (sarāgaṃ vā cittaṃ…) ở bốn bài, và tám giải thoát ở bài 77
        'prose': ('mn6:16.', 'mn12:8.', 'mn73:21.', 'mn77:22.', 'mn77:33.'),
        # lời đáp mở đầu bằng dòng chỉ người nói ở bài 92, 98; kệ tóm tắt của phẩm ở bài 110, 130
        'verse': ('mn92:19.1', 'mn92:19.2', 'mn92:19.3', 'mn92:23.1', 'mn92:23.2', 'mn92:23.3', 'mn92:23.4', 'mn92:23.5',
                  'mn98:8.1', 'mn98:8.2', 'mn98:8.3', 'mn110:26.1', 'mn110:26.2', 'mn110:26.3', 'mn110:26.4', 'mn130:31.5'),
    },
    'sn': {'name': ('Tương Ưng Bộ', 'Saṃyutta Nikāya'), 'pali': 'Saṃyuttanikāya', 'last': 2190, 'last_ms': 1937, 'fold': 1, 'prose': (), 'verse': ()},
    'an': {'name': ('Tăng Chi Bộ', 'Aṅguttara Nikāya'), 'pali': 'Aṅguttaranikāya', 'last': 1849, 'last_ms': 2033, 'fold': 0, 'prose': (), 'verse': ()},
    'kn': {'name': ('Tiểu Bộ', 'Khuddaka Nikāya'), 'pali': 'Khuddakanikāya', 'last': 2573, 'last_ms': 2748, 'prose': (), 'verse': (), 'fold': 0,
           'books': ('khp', 'dhp', 'ud', 'iti', 'snp', 'vv', 'pv', 'thag', 'thig', 'jat', 'ap', 'bv', 'cp', 'mn', 'nc', 'ps', 'nett', 'petk'), 'plain': ('bv',),
           'own': ('mn', 'nc', 'ps', 'nett', 'petk')},      # plain: sách không chia phẩm, tựa cấp 2 là tên bài
    'vp': {'name': PITAKAS['vinaya'], 'pali': 'Vinayapiṭaka', 'last': 641, 'last_ms': 442, 'prose': (), 'verse': (), 'fold': 0, 'pitaka': 'vinaya',
           'books': ('prj', 'pct', 'mv', 'cv', 'pv')},
    # Tạng Thắng Pháp, đủ bảy bộ, 916 bài.
    # Thứ tự books là thứ tự truyền thống (Sư chốt 25/12/2026), không theo số tập in: tệp kê xếp kvu thứ ba.
    'ap': {'name': PITAKAS['abhidhamma'], 'pali': 'Abhidhammapiṭaka', 'last': 916, 'last_ms': 1102, 'prose': (), 'verse': (), 'fold': 0, 'pitaka': 'abhidhamma',
           'books': ('dhs', 'vbh', 'dhk', 'pug', 'kvu', 'yam', 'pat')},
}
EDITIONS = {
    'bjt': {
        'land': ('Tích Lan', 'Sri Lanka'), 'tag': 'BJT', 'script': 'Sinh', 'letters': ('Sinhala', 'Sinhala'), 'other': 'ms',
        'name': ('Tam tạng Pāli của Tích Lan', 'The Pāli Canon of Sri Lanka'),
        'label': ('Buddha Jayanti Tripitaka (BJT) · Tích Lan', 'Buddha Jayanti Tripitaka (BJT) · Sri Lanka'),
        'about': ('Chữ Pāli theo ấn bản Buddha Jayanti (BJT) của Tích Lan, lấy từ tipitaka.lk do Path Nirvana Foundation gìn giữ. Nguyên bản là chữ Sinhala. Bản La-tinh được máy chuyển tự theo một bảng cố định. Chữ Sinhala không có chữ hoa, nên bản La-tinh cũng viết chữ thường.',
                  'The Pāli text follows the Buddha Jayanti edition (BJT) of Sri Lanka, from tipitaka.lk, kept by the Path Nirvana Foundation. The original is in Sinhala script. The Roman text is transliterated by machine with one fixed table. Sinhala has no capital letters, so the Roman text has none either.'),
        'source': bjt_page.CREDIT,
    },
    'ms': {
        'land': ('Miến Điện', 'Myanmar'), 'tag': 'Mahāsaṅgīti', 'script': 'Mymr', 'letters': ('Myanmar', 'Burmese'), 'other': 'bjt',
        'name': ('Tam tạng Pāli của Miến Điện', 'The Pāli Canon of Myanmar'),
        'label': ('Mahāsaṅgīti · theo Kết tập lần thứ sáu, Miến Điện', 'Mahāsaṅgīti · following the Sixth Council, Myanmar'),
        'about': ('Chữ Pāli theo ấn bản Mahāsaṅgīti, lấy từ SuttaCentral. Ấn bản này theo văn bản Kết tập lần thứ sáu (Chaṭṭha Saṅgāyana) ở Miến Điện và được công bố bằng chữ La-tinh. Chữ Myanmar ở đây do máy chuyển tự từ bản La-tinh theo một bảng cố định.',
                  'The Pāli text follows the Mahāsaṅgīti edition, from SuttaCentral. This edition follows the Sixth Council text (Chaṭṭha Saṅgāyana) of Myanmar and was published in Roman script. The Burmese script here is transliterated from the Roman text by machine with one fixed table.'),
        'source': ('Pāli: Mahāsaṅgīti · theo Kết tập lần thứ sáu, Miến Điện (SuttaCentral · phạm vi công cộng).',
                   'Pāli: Mahāsaṅgīti · Sixth Council, Myanmar (SuttaCentral · public domain).'),
    },
}


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def load(path):
    return json.loads(read(os.path.join(DATA, path)))


def both(pair):
    """Nhãn hai thứ tiếng nằm cạnh nhau; pali.css chỉ hiện thứ tiếng đang chọn, không có JavaScript thì hiện tiếng Việt."""
    vi, en = map(E, pair)
    return vi if vi == en else '<span class="lv">%s</span><span class="le" lang="en">%s</span>' % (vi, en)


def tip(ident, name, text):
    button = '<button class="ibtn" type="button" aria-expanded="false" aria-controls="%s" aria-label="%s" data-en-aria-label="%s">i</button>' % (ident, E(name[0]), E(name[1]))
    return button, '<div class="itip" id="%s" hidden>%s</div>' % (ident, both(text))


def land_line(ed, button):
    """Dòng tên ấn bản; tên nước và nút (i) đi liền nhau, không bị ngắt dòng ở giữa. Dấu · đi liền chữ trước, không đứng đầu dòng. Chữ của dòng giữ nguyên."""
    heads = tuple(label[:-len(land)] for label, land in zip(ed['label'], ed['land']))
    assert tuple(h + land for h, land in zip(heads, ed['land'])) == ed['label']
    return '<p class="src ui">%s<span class="nw">%s %s</span></p>' % (both(tuple(h.replace(' · ', '\u00a0· ') for h in heads)), both(ed['land']), button)


def keys_of(edition):
    """Các bộ được dựng ở một ấn bản, theo thứ tự sách."""
    return [key for key, nikaya in NIKAYAS.items() if nikaya.get('only', edition) == edition]


def pitaka_of(key):
    return NIKAYAS[key].get('pitaka', 'sutta')


# Các sách Tiểu Bộ ở Mahāsaṅgīti, theo thứ tự sách, đứng đầu mã bài (kp1, dhp1-20, ud1.1, tha-ap12, ja547--2); mã BJT của Tiểu Bộ thì bắt đầu bằng kn-.
MS_KN_BOOKS = {
    'kp': 'Khuddakapāṭha', 'dhp': 'Dhammapada', 'ud': 'Udāna', 'iti': 'Itivuttaka', 'snp': 'Suttanipāta', 'vv': 'Vimānavatthu', 'pv': 'Petavatthu',
    'thag': 'Theragāthā', 'thig': 'Therīgāthā', 'tha-ap': 'Therāpadāna', 'thi-ap': 'Therīapadāna', 'bv': 'Buddhavaṃsa', 'cp': 'Cariyāpiṭaka', 'ja': 'Jātaka',
    'mnd': 'Mahāniddesa', 'cnd': 'Cūḷaniddesa', 'ps': 'Paṭisambhidāmagga', 'ne': 'Nettippakaraṇa', 'pe': 'Peṭakopadesa', 'mil': 'Milindapañha'}
MS_KN_ID = re.compile('(%s)(?=\\d)' % '|'.join(sorted(MS_KN_BOOKS, key=len, reverse=True)))


# Bảy bộ Thắng Pháp ở Mahāsaṅgīti (ds1.1, vb1, kv1.1, ya10.2.1, patthana24.3); tên bộ là dòng tựa đầu của nguồn. Mã BJT bắt đầu bằng ap-.
MS_AP_BOOKS = {'ds': 'Dhammasaṅgaṇī', 'vb': 'Vibhaṅga', 'dt': 'Dhātukathā', 'pp': 'Puggalapaññatti', 'kv': 'Kathāvatthu', 'ya': 'Yamaka', 'patthana': 'Paṭṭhānapakaraṇa'}
MS_AP_ID = re.compile('(%s)(?=\\d)' % '|'.join(MS_AP_BOOKS))


def key_of(ident):
    """Khoá bộ của một mã bài, mã trang hay mã câu: dn-2-3, dn16--2, dn16:3.33.1 đều là dn; ja547, tha-ap12, dhp1-20 của Mahāsaṅgīti đều là kn."""
    if ident.startswith('pli-tv-'):      # Tạng Luật ở Mahāsaṅgīti: pli-tv-bu-vb-pj1, pli-tv-kd11, pli-tv-pvr1.1 (BJT dùng vp-…)
        return 'vp'
    if MS_AP_ID.match(ident):
        return 'ap'
    return 'kn' if MS_KN_ID.match(ident) else re.match('[a-z]*', ident).group()


def is_built(ident):
    """Mã bài, mã trang hay tên tệp BJT có thuộc phần được dựng trang không: theo bộ, và theo sách nếu bộ có khai books."""
    nikaya = NIKAYAS.get(key_of(ident))
    return nikaya is not None and ('books' not in nikaya or ident.split('-')[1] in nikaya['books'])


def book_order(ident):
    """Khoá xếp mã bài, mã trang theo bộ rồi theo sách trong books. Tệp kê xếp kn-thig chen giữa kn-thag và kn-thag-11, vì so số trang in của hai tập."""
    key = key_of(ident)
    books = NIKAYAS[key].get('books')
    return list(NIKAYAS).index(key), books.index(ident.split('-')[1]) if books else 0


# ---- Chữ của nguồn thành HTML ----

# Hai dấu gạch dưới là chữ gạch chân; từ ba dấu liền nhau trở lên là chữ của nguồn ("C ___ 24", kn-dhp trang 76)
# $$ là dấu trình bày quanh tên tụng phẩm ở Peṭakopadesa (Sư chốt 23/12/2026 cho các trang Luật): thành cặp thì bỏ dấu, chữ giữ nguyên
# Ba dấu gạch dưới ở cuối dòng khi đang gạch chân (kn-nett trang 40, chú thích a: "__devatāputta – atthavagga___") là dấu khép cộng một dấu thừa của nguồn: dấu thừa giữ lại thành chữ
MARK = re.compile(r'\*\*|(?<!_)__(?!_)|(?<!_)___$|\$\$|\{([^{}]+)\}')


def pieces(text):
    """Tách các dấu trình bày của BJT: [('t', chữ) | ('b', '') | ('u', '') | ('d', '') | ('n', số chú thích)]."""
    out, last, underlined = [], 0, False
    for m in MARK.finditer(text):
        if m.group(0) == '___' and not underlined:
            continue      # không có gì để khép: chữ của nguồn như "C ___ 24"
        if m.start() > last:
            out.append(('t', text[last:m.start()]))
        if m.group(0) == '___':
            out += [('u', ''), ('t', '_')]
            underlined = False
        else:
            out.append({'**': ('b', ''), '__': ('u', ''), '$$': ('d', '')}.get(m.group(0)) or ('n', m.group(1)))
            underlined = underlined != (m.group(0) == '__')
        last = m.end()
    return out + ([('t', text[last:])] if last < len(text) else [])


def plain(text):
    return ''.join(v for k, v in pieces(text) if k == 't')


class Row:
    """Một đoạn: loại (p văn xuôi, vs kệ, ct canh giữa, hd tựa), các dòng, và trang sách nếu nguồn có ghi."""

    def __init__(self, kind, lines, page=None, native=None, level=None, place=None):
        self.kind, self.lines, self.page, self.native, self.level = kind, lines, page, native, level      # level: cấp tựa của BJT
        self.place = place      # chỗ trong tệp BJT: (trang sách, thứ tự mục)


def note_id(page, mark):
    return 'n%d-%s' % (page, {'*': 's', '†': 'dg', '‡': 'ddg'}.get(mark, mark))


STRAY = re.compile('([\u0d80-\u0dff])(\\S*)')
STRAY_TIP = tip('i-stray', ('Về dấu Sinhala ở đây', 'About the Sinhala sign here'),
                ('Dấu Sinhala này có sẵn trong bản nguồn.', 'This Sinhala sign is present in the source text.'))


def letters(text):
    """Chữ La-tinh của trang. Dấu Sinhala lạc chỗ trong nguồn giữ nguyên, bọc riêng để hiện đúng phông, kèm nút (i) ở cuối từ."""
    return STRAY.sub(r'<span class="stray" lang="pi-Sinh">\1</span>\2<span class="stray ui">%s</span>' % STRAY_TIP[0], E(text, quote=False))


def inline(text, page, notes, seen):
    """HTML của một dòng. notes: các chú thích có thật; seen: con trỏ đã gặp, để chỉ con trỏ đầu mang neo cho lối quay lại."""
    out, opened = [], []
    for kind, value in pieces(text):
        if kind == 't':
            out.append(letters(value))
        elif kind == 'n':
            # con số nằm trong chính lời chú thích (kn-jat trang 110, chú thích 3) thì không có trang để dẫn: chỉ hiện dấu
            ident = note_id(page, value) if page is not None else None
            if ident not in notes:
                out.append('<sup>%s</sup>' % E(value))
                continue
            back = '' if ident in seen else ' id="r%s"' % ident[1:]
            seen.add(ident)
            out.append('<sup><a href="#%s"%s>%s</a></sup>' % (ident, back, E(value)))
        elif kind in opened:
            if opened.pop() != kind:
                raise SystemExit('dấu trình bày lồng chéo: ' + text[:60])
            out.append('' if kind == 'd' else '</%s>' % kind)
        else:
            opened.append(kind)
            out.append('' if kind == 'd' else '<%s>' % kind)
    if opened:
        raise SystemExit('dấu trình bày không khép: ' + text[:60])
    return ''.join(out)


def native_attr(native):
    """Chỗ La-tinh không dựng ngược được đúng từng chữ thì trang mang sẵn chữ gốc, xếp theo thứ tự các mẩu chữ của đoạn."""
    if native is None:
        return ''
    parts = [v for line in native.split('\n') for k, v in pieces(line) if k == 't' and v.strip()]
    return ' data-native="%s"' % E(json.dumps(parts, ensure_ascii=False))


def row_html(row, number, notes, seen):
    lines = [inline(line, row.page, notes, seen) for line in row.lines]
    body = ' '.join('<span class="vl">%s</span>' % x for x in lines) if row.kind == 'vs' else ' '.join(lines)
    return '<div class="rw %s" id="k%d"><div class="la" lang="pi-Latn"%s>%s</div></div>' % (row.kind, number, native_attr(row.native), body)


# ---- Đọc ấn bản BJT ----

BJT_KIND = {'paragraph': 'p', 'unindented': 'p', 'gatha': 'vs', 'centered': 'ct', 'heading': 'hd'}
NOTE = re.compile(r'(\d+|\*|†|‡|[a-z])\.\s*')


def bjt_units():
    """{mã bài: (tệp, chỗ bắt đầu, chỗ bắt đầu của bài kế hoặc None)} cho các tệp đã nạp; mỗi chỗ là (trang sách, thứ tự mục trong trang)."""
    names, starts, out = set(pali_load_bjt.read_scope()), {}, {}
    for unit in load('units-bjt.json')['units']:
        name, page, entry = unit['start']
        if name in names and is_built(unit['id']):
            starts.setdefault(name, []).append((unit['id'], (page, entry)))
    for name, rows in starts.items():
        for (ident, start), after in zip(rows, rows[1:] + [None]):
            out[ident] = (name, start, after and after[1])
    return {ident: out[ident] for ident in sorted(out, key=book_order)}


def pointers(entries):
    return {v for e in entries for k, v in pieces(e['text']) if k == 'n'}


def bjt_sheets(units, ident, part=None):
    """Phần của một bài trên từng trang sách: [(số trang, các mục, các chú thích)].
    Trang sách chia cho hai bài thì chú thích theo bài có con trỏ tới nó; cả hai bài cùng trỏ tới thì cả hai cùng có.
    Chú thích không bài nào trỏ tới thì không gán cho bài: xem unmarked_notes.
    part: (chỗ đầu, chỗ cuối) của một trang web cắt giữa bài, mỗi chỗ là (trang sách, thứ tự mục) hoặc None là đầu bài, cuối bài."""
    out, (name, start, end) = [], units[ident]
    if part:
        start, end = part[0] or start, part[1] or end
    for sheet in load('bjt/%s.json' % name)['pages']:
        number, entries, notes = sheet['pageNum'], sheet['entries'], sheet['footnotes']
        if number < start[0] or end and (number, 0) >= end:
            continue
        mine = entries[start[1] if number == start[0] else 0:end[1] if end and number == end[0] else None]
        if len(mine) < len(entries):
            marks = [NOTE.match(e['text']).group(1) for e in notes]
            notes = [e for e, mark in zip(notes, marks) if mark in pointers(mine)]
        out.append((number, mine, notes))
    return out


def unmarked_notes(units, idents):
    """Chú thích mà bản nguồn không đặt con trỏ, ở các trang sách chia cho nhiều bài: {mã neo: Row}.
    Không biết chắc thuộc bài nào nên để riêng ở cuối trang web; trang sách chia cho hai trang web thì cả hai trang cùng có."""
    out, sheets = {}, {}
    for ident in idents:
        name, start, end = units[ident]
        if name not in sheets:
            sheets[name] = load('bjt/%s.json' % name)['pages']
        for sheet in sheets[name]:
            number, entries = sheet['pageNum'], sheet['entries']
            shared = number == start[0] and start[1] > 0 or end and number == end[0] and 0 < end[1] < len(entries)
            if not shared:
                continue
            known = pointers(entries)
            for e in sheet['footnotes']:
                mark = NOTE.match(e['text']).group(1)
                if mark not in known:
                    out[note_id(number, mark)] = Row(mark, [e['text']], number, e.get('native'))
    return out


@functools.lru_cache(maxsize=None)
def cuts_of(ident):
    """Các chỗ cắt giữa bài của một bài (tệp kê pages-bjt.json, khoá from): [(trang sách, thứ tự mục)], theo thứ tự trang web."""
    return [tuple(p['from'][1:]) for p in load('pages-bjt.json')['pages'] if p['units'] == [ident] and 'from' in p]


def part_of(page, ident):
    """Khoảng của trang web trong một bài bị cắt giữa chừng (Mahāvagga chương 1: vp-mv-1, vp-mv-1--2): (chỗ đầu, chỗ cuối); bài không cắt thì None."""
    cuts = cuts_of(ident)
    if not cuts:
        return None
    if 'from' not in page:
        return None, cuts[0]
    k = cuts.index(tuple(page['from'][1:]))
    return cuts[k], cuts[k + 1] if k + 1 < len(cuts) else None


def bjt_rows(units, page, ident, notes):
    """Các đoạn của một bài; chú thích của bài ghi thêm vào notes {mã neo: Row}, dùng chung cho cả trang."""
    rows, own, part = [], {}, part_of(page, ident)
    first = part and part[0] or units[ident][1]
    for number, entries, footnotes in bjt_sheets(units, ident, part):
        skipped = first[1] if number == first[0] else 0      # số mục của trang sách đứng trước bài
        # nguồn có một mục rỗng (mn-1-2, trang 308): không có chữ nào để hiện; mục chỉ có vạch ngăn thì bỏ
        rows += [Row(BJT_KIND[e['type']], e['text'].split('\n'), number, e.get('native'), e.get('level') if e['type'] == 'heading' else None, (number, k)) for k, e in enumerate(entries, skipped) if e['text'].strip() and e['text'] not in RULES]
        for e in footnotes:
            mark = NOTE.match(e['text']).group(1)
            key = note_id(number, mark)
            if key in own:
                raise SystemExit('trùng số chú thích: ' + key)
            own[key] = Row(mark, [e['text']], number, e.get('native'))
    notes.update(own)
    return rows


def stem(text):
    """Tên ở mục lục từ dòng tựa của nguồn: bỏ dấu chấm cuối và đuôi biến cách, viết hoa đầu chữ ("1. naḷavaggo" thành "1. Naḷavagga").
    Ngoặc vuông ôm trọn dòng tựa ("[2. rathakāravaggo]") cũng bỏ ở tên; lời kinh vẫn hiện đủ ngoặc như nguồn.
    Cụm hai chữ cùng biến cách như "paṭhamo vaggo", "dutiyaṃ paṇṇāsakaṃ" giữ nguyên."""
    text = re.sub(r'^\[([^\[\]]*)\]\.?$', r'\1', ' '.join(text.split()))
    number, name = re.fullmatch(r'(?:(\d+)\.? )?(.*?)\.?', text).groups()
    name = re.sub(r'(suttaṃ|saṃyuttaṃ|pañcakaṃ|peyyālaṃ|vimānaṃ|saraṇagamanaṃ|sikkhāpadaṃ|dvattiṃsākāraṃ|jātakaṃ|apadānaṃ|āpadānaṃ|cariyaṃ|kaṇḍaṃ|pabbaṃ|pañhaṃ|nipātaṃ|(?<!ṃ )paṇṇāsakaṃ|ñāṇaṃ|ṭṭhānaṃ|pakaraṇaṃ)$', lambda m: m.group()[:-1], name)
    name = re.sub(r'(?<!o )(?<!mo)(?<!yo)(vagg|peyyāl|paṇṇāsak|nipāt|jātak|kaṇḍ|khaṇḍ|pañh|buddhavaṃs|magg|niddes|vibhaṅg|vār|sampāt|opades)o$', r'\1a', name)
    return (number + '. ' if number else '') + capital(name)


def vinaya_parse(items):
    """Tựa và tầng trên của một bài Tạng Luật. items: [(loại 'hd' tựa | 'ct' canh giữa | loại khác, cấp tựa, chữ)] của bài, đã bỏ vạch ngăn.
    Tạng Luật không có quy ước đồng đều về chỗ đặt tựa, nên theo ba trường hợp thấy trong nguồn:
    1. tựa cấp 1 đứng ở cuối bài, sau lời kinh và không có lời kinh nối theo (Parivāra, 47 bài: "bhūtagāmavaggo dutiyo."): đó là tựa; các tựa cao hơn ở đầu bài là tầng trên;
    2. còn lại, tựa cấp thấp nhất trong các tựa đứng trước đoạn văn đầu tiên là tựa bài, các tựa cao hơn đứng trước nó là tầng trên (pārājikapāḷi › verañjakaṇḍo);
    3. bài không có tựa nào ở đầu bài thì lấy tựa đầu tiên của bài.
    Trả về (vị trí tựa hoặc None, [vị trí các tựa tầng trên], vị trí dòng số in hoặc None); tựa giữa bài (vinītavatthu) không phải tựa bài."""
    first = next((i for i, x in enumerate(items) if x[0] not in ('hd', 'ct')), len(items))
    # câu mở chương ("ime kho panāyasmanto … dhammā uddesaṃ āgacchanti.") là đoạn văn không đánh số, đứng giữa các tựa và dòng số của bài: không tính là đoạn văn đầu của bài, nếu sau nó còn tựa hoặc dòng số trước đoạn văn đánh số đầu tiên
    numbered = next((i for i, x in enumerate(items) if x[0] not in ('hd', 'ct') and re.match(r'\d+\. ', plain(x[2]))), len(items))
    while first < numbered and items[first][0] == 'p' and any(items[i][0] in ('hd', 'ct') for i in range(first + 1, numbered)):
        first = next((i for i in range(first + 1, len(items)) if items[i][0] not in ('hd', 'ct')), len(items))
    head = [i for i in range(first) if items[i][0] == 'hd']
    tail = [i for i, x in enumerate(items) if i > first and x[0] == 'hd' and x[1] == 1 and (i + 1 == len(items) or items[i + 1][0] in ('hd', 'ct'))]
    if tail and not any(items[i][1] == 1 for i in head):
        title, ups = tail[0], head
    elif head:
        low = min(items[i][1] for i in head)
        title = next(i for i in head if items[i][1] == low)
        ups = [i for i in head if i < title and items[i][1] > low]
    else:
        title, ups = next((i for i, x in enumerate(items) if x[0] == 'hd'), None), []
    # dòng số đứng trước đoạn văn đầu, sau các tựa tầng trên (số đứng trước tựa tầng trên là số của tầng ấy: "2." của Pārājikakaṇḍa); số đứng trước tựa của bài; không có thì số đứng ngay sau tựa, trước đoạn văn đầu
    before = title if title is not None and title < first else first
    numbers = [i for i in range(max(ups, default=-1) + 1, before) if items[i][0] == 'ct' and NUMBER_LINE.fullmatch(plain(items[i][2]).strip())]
    if not numbers and title is not None and title < first:
        # nguồn in số ngay sau tựa, trước đoạn văn đầu ("tatiyasikkhāpadaṃ." rồi "8. 1. 4."): số ấy là của chính bài, các bài liền nhau tăng đều 8.1.4, 8.1.5, 8.1.6
        numbers = [i for i in range(title + 1, first) if items[i][0] == 'ct' and NUMBER_LINE.fullmatch(plain(items[i][2]).strip())]
    return title, ups, numbers[-1] if numbers else None


# Dòng kết của một phần ("padabhājanīyaṃ niṭṭhitaṃ.", "tikamātikā samattā"): không phải tên bài
CLOSED_LINE = re.compile(r'(?:niṭṭhit|samatt)')


def abhidhamma_parse(items):
    """Tựa và tầng trên của một bài Tạng Thắng Pháp, cùng kiểu trả về với vinaya_parse: (vị trí tựa hoặc None, [vị trí các tựa tầng trên], vị trí dòng số in hoặc None).
    Nguồn đặt tựa lúc ở đầu bài, lúc ở cuối (Dhammasaṅgaṇī, Vibhaṅga phần lớn ở cuối), nên theo thứ tự:
    1. bài có tựa chỉ là một số ("1.", Dhammahadayavibhaṅga): bài không có tên, số ấy là số của bài; các tựa ở đầu bài là tầng trên;
    2. tựa đứng ở cuối bài, sau lời kinh và không có lời kinh nối theo, không phải dòng kết ("… niṭṭhitaṃ"): đó là tựa bài; các tựa ở đầu bài là tầng trên;
    3. không có thì tựa cấp thấp nhất trong các tựa đứng trước đoạn văn đầu tiên là tựa bài, các tựa cao hơn đứng trước nó là tầng trên;
    4. không có nữa thì lấy tựa đầu tiên không phải dòng kết; bài chỉ có dòng kết thì lấy dòng kết đầu tiên làm tựa (bỏ chữ niṭṭhita ở tên, xem abhidhamma_title).
    Dòng canh giữa (centered) không là tựa bài ở ba trường hợp đầu, vì nguồn dùng chúng cho tên phần và dòng kết."""
    def closing(i):
        return bool(CLOSED_LINE.search(plain(items[i][2])))

    def number_only(i):
        return items[i][0] == 'hd' and bool(NUMBER_LINE.fullmatch(plain(items[i][2]).strip()))
    first = next((i for i, x in enumerate(items) if x[0] not in ('hd', 'ct')), len(items))
    heads = [i for i in range(first) if items[i][0] == 'hd' and not closing(i)]
    alone = [i for i, x in enumerate(items) if number_only(i)]
    if alone:
        return None, [i for i in heads if i not in alone], alone[-1]
    tail = [i for i, x in enumerate(items) if i > first and x[0] == 'hd' and not closing(i) and (i + 1 == len(items) or items[i + 1][0] in ('hd', 'ct'))]
    if tail:
        title, ups = tail[0], heads
    elif heads:
        low = min(items[i][1] for i in heads)
        title = next(i for i in heads if items[i][1] == low)
        ups = [i for i in heads if i < title and items[i][1] > low]
    else:
        title, ups = next((i for i, x in enumerate(items) if x[0] == 'hd' and not closing(i)), None), []
        if title is None:
            title = next((i for i, x in enumerate(items) if x[0] in ('hd', 'ct') and closing(i) and plain(x[2]).strip() != ''), None)
    before = title if title is not None and title < first else first
    numbers = [i for i in range(max(ups, default=-1) + 1, before) if items[i][0] == 'ct' and NUMBER_LINE.fullmatch(plain(items[i][2]).strip())]
    return title, ups, numbers[-1] if numbers else None


# Chữ kết đứng sau tên ("kusalavipākamūlakaṃ niṭṭhitaṃ.", "paṭiccasamuppādavibhaṅgo niṭṭhito chaṭṭho."), số đếm in trong ngoặc sau tên ("vatthudukaṃ. (25)") và ngoặc ôm cả tên
CLOSING_TAIL = re.compile(r' (?:niṭṭhit\w*|samatt\w*)(?: \w+)?\.?$')
COUNT_TAIL = re.compile(r'\.? \(\d+\)$')


def abhidhamma_title(text):
    """Tên ở mục lục từ dòng tựa Tạng Thắng Pháp: như vinaya_title, bỏ thêm chữ kết, số đếm trong ngoặc và ngoặc đơn ôm cả tên."""
    text = ' '.join(plain(text).split())
    text = COUNT_TAIL.sub('', CLOSING_TAIL.sub('', text)).rstrip(' :')      # "anulomaṃ:" (Indriyayamaka): dấu hai chấm là dấu câu của nguồn, không thuộc tên
    return vinaya_title(re.sub(r'^\(([^()]*)\)\.?$', r'\1', text))


def vinaya_items(entries):
    return [({'heading': 'hd', 'centered': 'ct'}.get(e['type'], 'p'), e.get('level'), e['text'].replace('\n', ' ')) for e in entries if e['text'].strip() and e['text'] not in RULES]


# Số thứ tự đứng sau tựa ("bhūtagāmavaggo dutiyo.", "kumārībhūtavaggo aṭṭhamo."): bỏ ở tên, lời kinh giữ nguyên
ORDINAL_END = re.compile(r' (?:paṭhamo|dutiyo|tatiyo|catuttho|pañcamo|chaṭṭho|sattamo|aṭṭhamo|navamo|dasamo|ekādasamo|dvādasamo)\.?$')


def vinaya_title(text):
    """Tên ở mục lục từ dòng tựa Tạng Luật: như stem, thêm bỏ số thứ tự đứng sau tựa và 'pāḷiyā' của Mahāvagga, Cullavagga."""
    return stem(ORDINAL_END.sub('', re.sub(r'pāḷiyā$', 'pāḷi', ' '.join(plain(text).split()))))


def bjt_tiers(units, key):
    """{mã bài đầu nhóm: các tầng tựa từ sách tới phẩm}, ví dụ sn-1-1-1-1: ('Sagāthavagga', '1. Devatāsaṃyutta', '1. Naḷavagga').
    Tựa cấp cao đứng ngay trước bài đầu của nhóm; số cấp của nguồn chỉ so được với nhau trong một quyển (số thứ hai của mã bài)."""
    out, stack, book, above = {}, [], None, None
    for ident, (name, _, _) in units.items():
        if key_of(ident) != key:
            continue
        if ident.split('-')[1] != book:
            stack, book = [], ident.split('-')[1]
        if key in ('vp', 'ap'):
            # sang chương mới của cùng một sách (Parivāra: Ekuttarikaṃ, Mahāvāra …) thì bỏ các tầng của chương trước, chỉ giữ tầng sách
            chapter = ident.split('-')[2]
            if chapter != above:
                stack, above = stack[:1], chapter
            items = vinaya_items([e for _, entries, _ in bjt_sheets(units, ident) for e in entries])
            title, ups, _ = (vinaya_parse if key == 'vp' else abhidhamma_parse)(items)
            for i in ups + [title] * (title is not None):
                while stack and stack[-1][0] <= items[i][1]:
                    stack.pop()
                if i != title:
                    stack.append((items[i][1], (vinaya_title if key == 'vp' else abhidhamma_title)(items[i][2])))
            if stack:
                out[ident] = tuple(t for _, t in stack)
            continue
        found = False
        sheets = bjt_sheets(units, ident)
        floor = 2 if book in NIKAYAS[key].get('plain', ()) else 1
        own = book in NIKAYAS[key].get('own', ())
        if own:
            # bài không có tựa cấp 1 (Nettippakaraṇa, Peṭakopadesa, các chương không chia mục của Paṭisambhidāmagga): tựa cấp thấp nhất là tên bài, không thành tầng,
            # nhưng vẫn khép các tầng cùng cấp hay thấp hơn đang mở ("nayasamuṭṭhānaṃ" khép "hārasampāto")
            levels = {e['level'] for _, entries, _ in sheets for e in entries if e['type'] == 'heading'}
            floor = min(levels, default=1)
        for _, entries, _ in sheets:
            for e in entries:
                if e['type'] == 'heading' and (e['level'] > floor or own and e['level'] == floor > 1):
                    while stack and stack[-1][0] <= e['level']:
                        stack.pop()
                    found = True
                    if e['level'] == floor:
                        continue
                    name = stem(plain(e['text']))
                    # tên sách, tên quyển của Tiểu Bộ: "dhammapadapāḷi" là Dhammapada, "theraapadāna pāḷi" là Theraapadāna
                    stack.append((e['level'], name.removesuffix('pāḷi').rstrip() if key == 'kn' else name))
        if found:
            out[ident] = tuple(t for _, t in stack)
    return out


# kê rõ từng số thứ tự, không bắt mọi chữ đuôi "maṃ", để tựa nhiều từ kết bằng "dhammaṃ", "kammaṃ" không bị cắt
TITLE_END = re.compile(r' (?:(?:paṭha|pañca|chaṭṭha|satta|aṭṭha|nava|\w*[drḷ]asa)maṃ|dutiyaṃ|tatiyaṃ|catutthaṃ|chaṭṭhaṃ|niṭṭhit[aā]ṃ?)\.?$')


# Số đầu dòng tựa: "1.", "409", "1. 2", "4-2", "44-49,"; theo sau là dấu chấm hay phẩy rồi dấu cách, hoặc hết dòng (dòng chỉ có số: "26.")
TITLE_NUMBER = re.compile(r'(?:((?:\d+\. )*\d+(?:-\d+)*(?:, \d+(?:-\d+)*)*)(?=[.,]? |[.,]?$)[.,]? ?)?(.*)')


def khuddaka_name(rows, ident=None):
    """(số cuối, số in đủ, tên bài) của một bài Tiểu Bộ. Mỗi bài có đúng một tựa cấp 1, đứng ở đầu bài hoặc ở cuối bài (Vimānavatthu, Petavatthu, Theragāthā, Therīgāthā, Jātaka chương 1–14 và từng phần của truyện dài ở chương 22).
    Buddhavaṃsa và năm truyện không chia phần của Jātaka chương 22 không có tựa cấp 1: tựa là dòng cấp 2 ở đầu bài; bài không có tựa cấp 1 hay cấp 2 (Nettippakaraṇa, Peṭakopadesa) thì lấy tựa cấp thấp nhất của bài.
    Số lấy ở dòng số, không có thì ở chính dòng tựa ("2. appamādavaggo", "409 jatukaṇṇittherāpadānaṃ", "1. 2 mekhalādāyikāpadānaṃ"); bài không có số nào (vatthugāthā) thì để trống.
    Chữ kết ở cuối tựa bỏ ở tên, lời kinh giữ nguyên: thứ tự ("sūkaramukhapetavatthu dutiyaṃ") lặp lại số bài, "niṭṭhitaṃ" chỉ báo phần ấy đã hết.
    Sách khai báo trong 'own' (Mahāniddesa, Cūḷaniddesa, Paṭisambhidāmagga, Nettippakaraṇa, Peṭakopadesa) có nhiều dòng số đứng ở chỗ khác (số của chương, của tụng phẩm): số của bài chỉ lấy ở chính dòng tựa,
    hoặc ở dòng số đứng liền trước dòng tựa; không có thì để trống. Dòng tựa chỉ có số (mọi bài của Mahāniddesa) thì bài không có tên."""
    parts = ident.split('-') if ident else ['', '']
    own = parts[1] in NIKAYAS['kn']['own']
    levels = sorted({r.level for r in rows if r.kind == 'hd'})
    title, = [r for r in rows if r.level == (1 if 1 in levels else 2 if 2 in levels else levels[0])]
    text = ' '.join(plain(' '.join(title.lines)).split())
    number, text = TITLE_NUMBER.fullmatch(text).groups()
    if own:
        before = rows[rows.index(title) - 1] if rows.index(title) else None
        near = plain(before.lines[-1]).strip() if before and before.kind == 'ct' and NUMBER_LINE.fullmatch(plain(before.lines[-1]).strip()) else ''
        printed = number or near
        # "3-1" của Paṭisambhidāmagga là chương 3, mục 1 (số đầu trùng số chương trong mã bài), giữ dấu gạch ngang; "44-49" là dải số, dùng dấu gạch ngang dài như bjt_name
        printed = re.sub(r'(\d+) *- *(\d+)', lambda m: m.group() if m.group(1) == parts[-2] else '%s–%s' % m.groups(), printed.rstrip('. '))
        return printed.split('. ')[-1], printed.replace('. ', '.'), bare_name(stem(TITLE_END.sub('', text)))
    printed = next((plain(r.lines[-1]).strip().rstrip('.') for r in rows if r.kind == 'ct' and NUMBER_LINE.fullmatch(plain(r.lines[-1]).strip())), number or '')
    return printed.split('. ')[-1], printed.replace('. ', '.'), bare_name(stem(TITLE_END.sub('', text)))


NUMBER_LINE = re.compile(r'[\d. ,\-–]*\d\.?')


def abhidhamma_name(rows, ident):
    """(số cuối, số in đủ, tên bài) của một bài Tạng Thắng Pháp, theo abhidhamma_parse; số chỉ hiện khi nguồn in cho chính bài (như vinaya_name), không sinh từ mã bài.
    Số đoạn đầu mỗi đoạn văn ("1. katame dhammā kusalā?") là số của đoạn, không phải của bài."""
    items = [(r.kind, r.level, ' '.join(r.lines)) for r in rows]
    title, _, at = abhidhamma_parse(items)
    text = items[title][2] if title is not None else ''
    # số ở đầu tựa: "57. cetasika dukaṃ", thiếu dấu chấm "11 rūpī dukaṃ", dải số "32-37. oghagocchakaṃ" (Dukapaṭṭhāna gộp các cặp cùng cách)
    own = re.match(r'(\d+(?:-\d+)?)\.? ', plain(text))
    printed = re.sub(r'\. +', '.', plain(items[at][2]).strip()).rstrip('.') if at is not None else own.group(1) if own else ''
    printed = printed.replace('-', '–')
    return printed.split('.')[-1], printed, bare_name(abhidhamma_title(plain(text)[own.end():] if own else text)) if text else ''


def vinaya_name(rows, ident):
    """(số cuối, số in đủ, tên bài) của một bài Tạng Luật, theo vinaya_parse. Số lấy ở dòng số đứng trước đoạn văn đầu, không có thì ở chính dòng tựa ("9. tikāpattimānattaṃ"),
    không có thì để trống: chỉ hiện số khi nguồn in cho chính bài ấy, không sinh từ mã bài (Sư và TK1 chốt 25/12/2026). Bài không số thì trang chỉ ghi tên."""
    items = [(r.kind, r.level, ' '.join(r.lines)) for r in rows]
    title, _, at = vinaya_parse(items)
    text = items[title][2] if title is not None else ''
    own = re.match(r'(\d+)\. ', plain(text))
    printed = re.sub(r'\. +', '.', plain(items[at][2]).strip()).rstrip('.') if at is not None else own.group(1) if own else ''
    return printed.split('.')[-1], printed.replace('-', '–'), bare_name(vinaya_title(text)) if text else ''


def bjt_name(rows, tiers):
    """(số cuối, số in đủ, tên bài) của một bài: "9. 2. 1558-1613." cho 1558–1613 và 9.2.1558–1613; tên là dòng tựa ngay sau dòng số.
    Nhiều bài Tăng Chi chỉ có số, nguồn không đặt tên: tên để trống, trang gọi bài bằng số in đủ. Vài bài có tựa đứng trước dòng số ("1. akusalapeyyālaṃ").
    Bài không có dòng số (an-5-6-2-2) thì lấy số đứng đầu đoạn văn của bài: "2-5. pañcahi bhikkhave…"."""
    def number_at(row):
        text = re.sub(r'\.? *- *', '-', plain(row.lines[-1]).strip().strip('[]').rstrip('.'))      # "[4. 8. 4. - 30]" là 4. 8. 4-30; hai dòng số (an-4-3-1-7) thì dòng sau là số của bài
        return text if row.kind in ('ct', 'hd') and NUMBER_LINE.fullmatch(text) else None
    at = next((i for i, r in enumerate(rows) if number_at(r)), None)
    if at is None:
        printed = next(m.group(1) for r in rows if r.kind == 'p' for m in [re.match(r'(\d+(?:-\d+)?)\.', plain(r.lines[0]))] if m)
        head = [r for r in rows if r.kind == 'hd' and stem(plain(r.lines[0])) not in tiers or r is rows[0]][-1]
    else:
        printed, head = number_at(rows[at]), rows[at + 1] if at + 1 < len(rows) and rows[at + 1].kind == 'hd' else None
        if not head and at and rows[at - 1].kind == 'hd' and stem(plain(rows[at - 1].lines[0])) not in tiers:
            head = rows[at - 1]
    title = ' '.join(map(plain, head.lines)) if head else ''
    number = printed.split('. ')[-1]
    title = stem(title.removeprefix(number + ' '))      # ba tựa ở sn-5-1-15 tự nhắc lại dải số: "5-8 esanāsuttāni"
    return number.replace('-', '–'), printed.replace('. ', '.').replace('-', '–'), re.sub(r'^\d+\. ', '', title)


# ---- Đọc ấn bản Mahāsaṅgīti ----
# Nguồn là từng câu, chưa kèm tệp ghi chỗ nào là kệ. Cách xuống dòng dưới đây suy từ mã câu và dấu câu; không đổi chữ nào.

MS_HEAD = re.compile(r':(?:\d+\.)*0(?:\.\d+)?$')
VOWEL = re.compile('[aāiīuūeo]')
CLOSING = re.compile(r'^(?:[^“”,;]*\b(?:niṭṭhit(?:aṃ|o|ā)|samatto)\b[^“”,;.]*\.|[^“”,;.]*\bsamattaṃ\.|[^“”,;.]*[Bb]hāṇavāro\.|Tassuddānaṃ)$')
FIRST = re.compile(r',[”’]*$')                                       # nửa đầu câu kệ
SECOND = re.compile(r'(?:[;.?!]|[”’]+ti[.,;]?|[.;?][”’]+)$')          # nửa sau


def verse_line(key, text):
    return key in NIKAYAS[key_of(key)]['verse'] or not MS_HEAD.search(key) and 5 <= len(VOWEL.findall(text)) <= 18 and len(text) <= 80 and not key.startswith(NIKAYAS[key_of(key)]['prose'])


def verse_keys(segments):
    """Kệ: từ hai câu liền nhau, mỗi câu hai dòng ngắn, dòng đầu hết bằng dấu phẩy. Dòng lẻ kẹp giữa hai đoạn kệ thì theo kệ."""
    keys, texts = [k for k, _ in segments], [t.strip() for _, t in segments]
    ok = [verse_line(k, t) for k, t in zip(keys, texts)]
    runs, i, n = [], 0, len(keys)
    while i < n:
        j = i
        while j + 1 < n and ok[j] and ok[j + 1] and FIRST.search(texts[j]) and SECOND.search(texts[j + 1]):
            j += 2
        if j - i >= 4:
            runs.append([i, j])
        i = max(j, i + 1)
    found = {k for a, b in runs for k in range(a, b)}
    for (_, end), (start, _) in zip(runs, runs[1:]):
        if start - end == 1 and ok[end] and re.search(r'[.;]$', texts[end]):
            found.add(end)
    # câu kệ ba dòng: dòng thứ ba khép lời nói
    found |= {b for _, b in runs if b < n and ok[b] and texts[b - 1].endswith(';') and texts[b].endswith('”ti.')}
    return {keys[k] for k in found} | set(keys) & set(NIKAYAS[key_of(keys[0])]['verse'])


PITAKA_DIRS = {'vp': 'vinaya', 'ap': 'abhidhamma'}      # thư mục dữ liệu Mahāsaṅgīti của hai Tạng không chia bộ
MS_TIERED = ('sn', 'an', 'kn', 'vp', 'ap')      # bộ mà một tệp nguồn có thể mang nhiều bài (mã bài dạng 35.33, dải 12.72-81, hay kệ Pháp Cú dhp1 trong tệp dhp1-20); tên bài lấy ở ms_names
CROSSED = ('sn', 'an')      # bộ có lối nối giữa hai ấn bản; Tiểu Bộ hai ấn bản chia bài khác nhau, chưa nối


@functools.lru_cache(maxsize=None)
def ms_units(key):
    """{mã bài: {mã câu: chữ}} của cả bộ; mã bài là phần đứng trước dấu hai chấm của mã câu."""
    out = {}
    folder = os.path.join(DATA, 'ms', PITAKA_DIRS[key]) if key in PITAKA_DIRS else os.path.join(DATA, 'ms', 'sutta', key)
    for path in glob.glob(os.path.join(folder, '**', '*.json'), recursive=True):
        for segment, text in load(os.path.relpath(path, DATA)).items():
            out.setdefault(segment.split(':')[0], {})[segment] = text
    return out


def load_ms(ident):
    key = key_of(ident)
    return ms_units(key)[ident] if key in MS_TIERED else load('ms/sutta/%s/%s.json' % (key, ident))


def ms_rows(page, ident):
    rows, segments = [], list(load_ms(ident).items())
    verses = verse_keys(segments)
    part, keys = parts_of(page, ident), [k for k, _ in segments]
    begin, end = keys.index(part[0]) if part[0] else 0, keys.index(part[1]) if part[1] else len(keys)
    last = None
    for key, text in segments[begin:end]:
        group = key.rsplit('.', 1)[0]
        line = text.strip()
        if MS_HEAD.search(key):
            kind = 'ct' if key.endswith(':0.1') else 'hd'
        elif CLOSING.search(line) and len(line) < 90:
            kind = 'ct'
        else:
            kind = 'vs' if key in verses else 'p'
        if kind == 'p' and last == ('p', group):
            rows[-1].lines[0] += text          # dấu cách giữa hai câu là của nguồn
        elif kind == 'vs' and last == ('vs', group):
            rows[-1].lines.append(line)
        elif line:
            rows.append(Row(kind, [text]))
        last = (kind, group)
    for row in rows:
        row.lines = [x.strip() for x in row.lines]
    return rows


def parts_of(page, ident):
    """Khoảng câu của trang trong một bài: (câu đầu, câu đầu của trang kế); bài một trang thì cả hai là None."""
    cuts = [p['from'] for p in load('pages-ms.json')['pages'] if p['units'] == [ident] and 'from' in p]
    if 'from' not in page:
        return None, None
    k = cuts.index(page['from'])
    return page['from'], cuts[k + 1] if k + 1 < len(cuts) else None


# Tựa các tầng của Tương Ưng, Tăng Chi lấy thẳng từ chữ của nguồn: tên tương ưng, tên sách, tên chương pháp số ở câu khép,
# tên phẩm, tên bài ở các câu đầu bài (mã :0.x). Bài lược không có câu đầu thì ở cùng phẩm với bài liền trước.
BOOK_END = re.compile(r'(\w+vagga)saṃyuttapāḷi niṭṭhitā')
SAMYUTTA_END = re.compile(r'(\w+saṃyutta)ṃ (?:samatt|\w*(?:maṃ|yaṃ|tthaṃ|ṭṭhaṃ)\.)')
NIPATA_END = re.compile(r'(\w+nipāta)pāḷi niṭṭhitā')


def ms_label(ident):
    """Số bài theo mã bài: ud1.1 là 1.1, ja547 là 547, dhp1-20 không có (kệ nằm trong tệp, mã bài là dhp1), tha-ap12 là 12; sn35.33 là 35.33."""
    if ident.startswith('pli-tv-'):      # pli-tv-bu-vb-pj1 là 1, pli-tv-bi-vb-pj1-4 là 1–4, pli-tv-pvr1.1 là 1.1; hai bộ giới bổn không có số
        return (re.search(r'\d[\d.\-]*$', ident) or re.search('$', ident)).group().replace('-', '–')
    return re.sub(r'^[a-z]+(?:-[a-z]+)?', '', ident)


def ms_order(key):
    """Mã bài của bộ theo thứ tự sách (thứ tự của tệp kê trang)."""
    return list(dict.fromkeys(u for p in load('pages-ms.json')['pages'] if key_of(p['id']) == key for u in p['units']))


@functools.lru_cache(maxsize=None)
def ms_names(key):
    """{mã bài: (các tầng tựa, số bài như nguồn ghi, tên bài)}."""
    if key == 'kn':
        return ms_names_kn()
    if key == 'vp':
        return ms_names_vp()
    if key == 'ap':
        return ms_names_ap()
    groups = {}
    for ident in ms_order(key):
        groups.setdefault(int(ident[len(key):].split('.')[0]), []).append(ident)

    def closing(idents, pattern):
        found = [m for i in idents for t in load_ms(i).values() for m in pattern.findall(t)]
        if not found:
            raise SystemExit('không thấy câu khép %s ở %s…%s' % (pattern.pattern, idents[0], idents[-1]))
        return found[-1]

    books, pending = {}, []
    if key == 'sn':
        for number, idents in groups.items():
            pending.append(number)
            if any(BOOK_END.search(t) for i in idents for t in load_ms(i).values()):
                books.update(dict.fromkeys(pending, closing(idents, BOOK_END)))
                pending = []
    out = {}
    for number, idents in groups.items():
        top = (books[number], '%d. %s' % (number, closing(idents, SAMYUTTA_END))) if key == 'sn' else ('%d. %s' % (number, closing(idents, NIPATA_END)),)
        half = vagga = ''
        for ident in idents:
            doc = load_ms(ident)
            heads = [t.strip() for k, t in doc.items() if re.search(r':0\.\d+$', k)]
            title = ''
            if heads and 'Nikāya' in heads[0]:
                rest = heads[1:]
                if rest and rest[0].endswith('paṇṇāsaka'):
                    half = rest.pop(0)
                if rest:
                    vagga = rest[0]
                    title = rest[1] if len(rest) > 1 and rest[1] != '~' else ''
            label = ident[len(key):].replace('-', '–')
            out[ident] = (tuple(filter(None, top + (half, vagga))), label, title)
    return out


LEADING_NUMBER = re.compile(r'^\d+(?:\.\d+)*\.? ?')


@functools.lru_cache(maxsize=None)
def ms_names_kn():
    """{mã bài: (các tầng tựa, số bài, tên bài)} của Tiểu Bộ ở Mahāsaṅgīti. Mỗi bài mang đủ các dòng tựa ở đầu bài (câu :0.n): tên sách (hoặc số bài, như "Udāna 1.1"),
    nipāta, phẩm, tên bài. Tên sách lấy ở MS_KN_BOOKS cho thống nhất. Kệ Pháp Cú chỉ mang tựa ở kệ đầu của mỗi truyện: kệ sau theo tầng của kệ trước, không tên.
    Dòng "Namo tassa…" ở bài đầu một số sách không phải tựa."""
    out, above = {}, ()
    for ident in ms_order('kn'):
        book = MS_KN_ID.match(ident).group(1)
        heads = [t.strip() for k, t in load_ms(ident).items() if re.search(r':0\.\d+$', k) and not t.startswith('Namo tassa')]
        if heads:
            middle = [h for h in heads[1:-1] if h != MS_KN_BOOKS[book]]
            above = (MS_KN_BOOKS[book],) + tuple(middle)
            title = LEADING_NUMBER.sub('', heads[-1]) if len(heads) > 1 else ''
        else:
            title = ''
        out[ident] = (above or (MS_KN_BOOKS[book],), ms_label(ident), title)
    return out


@functools.lru_cache(maxsize=None)
def ms_names_vp():
    """{mã bài: (các tầng tựa, số bài, tên bài)} của Tạng Luật ở Mahāsaṅgīti. Tựa ở các dòng :0.n: "Theravāda Vinaya" (chữ chung, bỏ), sách, kaṇḍa, phẩm, tên điều.
    Dòng "Ime kho panāyasmanto…" (lời mở đầu phần tụng) không phải tựa. Bài không có tựa (mấy điều cuối Adhikaraṇasamatha, Pāṭidesanīya ni) theo tầng của bài trước, không tên."""
    out, above = {}, ()
    for ident in ms_order('vp'):
        heads = [t.strip() for k, t in load_ms(ident).items() if re.search(r':0\.\d+$', k) and not t.startswith('Ime kho ')]
        if heads and heads[0].startswith('Theravāda Vinaya'):
            heads = heads[1:]
        if heads:
            title = heads[-1] if len(heads) > 1 else ''
            above = tuple(heads[:-1]) or (heads[0],)
            if title == '~':      # điều gộp không có tên (Bhikkhunivibhaṅga, pārājika 1–4)
                title = ''
            title = LEADING_NUMBER.sub('', title)
        else:
            title = ''
        out[ident] = (above, ms_label(ident), title)
    return out


@functools.lru_cache(maxsize=None)
def ms_names_ap():
    """{mã bài: (các tầng tựa, số bài, tên bài)} của Tạng Thắng Pháp ở Mahāsaṅgīti. Mỗi bài mang đủ các dòng tựa :0.n: tên bộ (Yamaka thì không, bắt đầu từ phần), các tầng giữa, tên bài.
    Tên bộ lấy ở MS_AP_BOOKS cho thống nhất; số đầu tựa ("2.1.1. Kāmāvacarakusala") đã có ở số bài nên bỏ khỏi tên."""
    out = {}
    for ident in ms_order('ap'):
        book = MS_AP_ID.match(ident).group(1)
        heads = [t.strip() for k, t in load_ms(ident).items() if re.search(r':0\.\d+$', k)]
        if heads and heads[0] == MS_AP_BOOKS[book]:
            heads = heads[1:]
        out[ident] = ((MS_AP_BOOKS[book],) + tuple(heads[:-1]), ms_label(ident), LEADING_NUMBER.sub('', heads[-1]) if heads else '')
    return out


# ---- Lối nối Tương Ưng, Tăng Chi giữa hai ấn bản ----
# Hai ấn bản đánh số bài khác nhau nên không nối theo số. Chỉ nối khi trong cùng một tương ưng (một chương pháp số)
# hai bài trùng tên và phần lớn chữ giống nhau; không chắc thì không nối.

def latin_words(text):
    return re.findall(r'\w+', unicodedata.normalize('NFC', text.lower()).replace('ṁ', 'ṃ'))


def same_text(a, b):
    a, b = a[:120], b[:120]
    return bool(a and b) and difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() >= 0.6


def crosswalk(every):
    """[(khoá bộ, mã bài bjt, mã bài ms)] đã đối được bằng tên và chữ."""
    out = []
    for key in CROSSED:
        sides = {}
        for edition, items in every.items():
            for page in items:
                if page['key'] != key or page['part'] != 1:
                    continue
                group = int(re.search(r'\d+', page['tiers'][1 if key == 'sn' else 0]).group())
                for text in page['texts']:
                    body = latin_words(' '.join(plain(line) for row in text['rows'] if row.kind in ('p', 'vs') for line in row.lines))
                    sides.setdefault(group, {}).setdefault(edition, []).append((text['unit'], ''.join(latin_words(text['title'])), body))
        for group in sides.values():
            bjt, ms = group.get('bjt', []), group.get('ms', [])
            match = difflib.SequenceMatcher(None, [t[1] or 'bjt:%d' % n for n, t in enumerate(bjt)], [t[1] or 'ms:%d' % n for n, t in enumerate(ms)], autojunk=False)
            for i, j, size in match.get_matching_blocks():
                out += [(key, bjt[i + n][0], ms[j + n][0]) for n in range(size) if same_text(bjt[i + n][2], ms[j + n][2])]
    return out


# ---- Danh sách trang ----

def number_of(edition, unit):
    """Số bài trong bộ: dn16 là 16; ở BJT dn-2-3 là bài 3 của phẩm thứ hai."""
    key = key_of(unit)
    if edition == 'ms':
        return ms_label(unit) if key in MS_TIERED else int(unit[len(key):])
    prefix, k = unit.rsplit('-', 1)
    return next(first for _, first, code in NIKAYAS[key]['vaggas'] if code == prefix) + int(k) - 1


def vagga_at(key, number):
    """Dòng phẩm trong bảng khai báo chứa bài số number của bộ."""
    return [v for v in NIKAYAS[key]['vaggas'] if number >= v[1]][-1]


def unit_of(edition, key, number):
    if edition == 'ms':
        return '%s%d' % (key, number)
    _, first, code = vagga_at(key, number)
    return '%s-%d' % (code, number - first + 1)


def bare_name(text):
    return re.sub(r'^\d+\. ', '', text)


def vagga_of(page):
    """Phần đứng trên tên trang ở dòng đầu: tên phẩm; Tương Ưng thì từ tương ưng xuống, Tăng Chi thì từ chương pháp số xuống, Tiểu Bộ thì từ tên sách xuống, không lặp lại tên phẩm đã làm tên trang."""
    if 'tiers' in page:
        names = page['tiers'][NIKAYAS[page['key']]['fold']:-1 if 'heading' in page else None]
        return ' · '.join(map(bare_name, names))
    return vagga_at(page['key'], page['number'])[0]


def capital(text):
    """Viết hoa chữ cái đầu tiên, kể cả khi nguồn mở đầu bằng dấu ngoặc: "[dutiya] devā…"."""
    return re.sub(r'[^\W\d_]', lambda m: m.group().upper(), text, count=1)


def pages(edition):
    """Các trang có dữ liệu, theo thứ tự sách: từ điển của tệp kê thêm khoá bộ, các bài (texts), mọi đoạn, chú thích.
    Trang có thể chứa vài bài ngắn; number, title là của bài đầu trang."""
    units, out = bjt_units() if edition == 'bjt' else None, []
    tiers = {key: bjt_tiers(units, key) for key in keys_of(edition) if 'vaggas' not in NIKAYAS[key]} if units else {}
    above, named = {}, {}      # bộ: các tầng tựa đang mở; mã bài: tên đã tính (phần sau của bài cắt giữa chừng dùng lại tên của phần đầu)
    listed = [p for p in load('pages-%s.json' % edition)['pages'] if key_of(p['id']) in keys_of(edition) and p['pitaka'] == pitaka_of(key_of(p['id'])) and (edition == 'ms' or is_built(p['id']))]
    for page in sorted(listed, key=lambda p: book_order(p['id'])) if units else sorted(listed, key=lambda p: list(NIKAYAS).index(key_of(p['id']))):      # Mahāsaṅgīti: giữ thứ tự của tệp kê trong từng bộ
        part, notes, texts = int(page['id'].split('--')[1]) if '--' in page['id'] else 1, {}, []
        key = key_of(page['id'])
        for ident in page['units']:
            rows = bjt_rows(units, page, ident, notes) if edition == 'bjt' else ms_rows(page, ident)
            if key_of(ident) in tiers:
                above[key_of(ident)] = tiers[key_of(ident)].get(ident) or above[key_of(ident)]
                if part > 1 and ident in named:
                    label, printed, title = named[ident]
                else:
                    label, printed, title = named[ident] = (khuddaka_name(rows, ident) if key_of(ident) == 'kn' else vinaya_name(rows, ident) if key_of(ident) == 'vp' else abhidhamma_name(rows, ident) if key_of(ident) == 'ap' else bjt_name(rows, above[key_of(ident)]))
                texts.append({'unit': ident, 'number': int(ident.rsplit('-', 1)[1]), 'label': label, 'printed': printed, 'title': title, 'part': part, 'rows': rows})
                if key in MS_TIERED:
                    texts[-1]['place'] = ident
                continue
            if edition == 'ms' and key in MS_TIERED:
                above[key], label, title = ms_names(key)[ident]
                texts.append({'unit': ident, 'place': ident, 'number': number_of(edition, ident), 'label': label, 'printed': label, 'title': title, 'part': part, 'rows': rows})
                continue
            if edition == 'bjt':
                # tên bài: dòng tựa ngay sau số bài, bỏ đuôi biến cách ṃ và viết hoa đầu chữ
                title = capital(re.sub(r'suttaṃ$', 'sutta', plain(next(r for r in rows if r.kind == 'hd' and plain(r.lines[0]).endswith('suttaṃ')).lines[0])))
            else:
                title = load_ms(ident)[ident + ':0.2'].strip()
            texts.append({'unit': ident, 'number': number_of(edition, ident), 'title': title, 'part': part, 'rows': rows})
        out.append(dict(page, script_edition=edition, key=key_of(page['id']), number=texts[0]['number'], title=texts[0]['title'], part=part, texts=texts,
                        rows=[r for t in texts for r in t['rows']], notes=notes, unmarked=unmarked_notes(units, page['units']) if edition == 'bjt' else {}))
        if 'place' in texts[0]:
            out[-1]['place'] = texts[0]['place']
        if 'label' in texts[0]:
            out[-1].update(tiers=above[out[-1]['key']], label=texts[0]['label'], printed=texts[0]['printed'])
    # trang nhiều bài của Tương Ưng, Tăng Chi mang tên phẩm; phẩm chia nhiều trang thì kèm khoảng số bài. Bài đứng một mình trong phẩm mà không tên, hay trùng tên phẩm, cũng mang tên phẩm
    shared = collections.Counter(p['tiers'] for p in out if 'tiers' in p)
    for page in out:
        if 'tiers' in page and (len(page['texts']) > 1 or page['title'] in ('', bare_name(page['tiers'][-1])) and shared[page['tiers']] == 1):
            first, last = page['texts'][0], page['texts'][-1]
            # bài không số (các phần của truyện dài, hai bài cuối Buddhavaṃsa) thì khoảng ghi bằng tên
            span = '%s–%s' % (first['label'].split('–')[0], last['label'].split('–')[-1]) if first['label'] and last['label'] else '%s – %s' % (first['label'] or first['title'], last['label'] or last['title'])
            page['heading'] = (page['tiers'][-1] + (' (%s)' % span if shared[page['tiers']] > 1 else ''),) * 2
    return out


def text_places(items):
    """{(khoá bộ, số bài): đường dẫn tới bài}; bài không đứng đầu trang thì kèm neo."""
    out = {}
    for page in items:
        for k, text in enumerate(page['texts']):
            out.setdefault((page['key'], text.get('place', text['number'])), page['id'] + '.html' + ('#' + text['unit'] if k else ''))
    return out


# ---- Khuôn trang ----

HEAD_SCRIPT = ('<script>try{var h=document.documentElement;if(/[?&]lang=en(&|$)/.test(location.search))h.lang="en";'
               'var v=localStorage.getItem("tk-script");if(v==="natv"||v==="both")h.setAttribute("data-script",v)}catch(e){}</script>')


def shell(depth, title, crumb):
    """Khung trang lấy từ mẫu site/vi/privacy.html, như các trang Tạng Luật, Tạng Kinh. depth: số tầng thư mục tính từ gốc."""
    up, h = '../' * depth, tamtang_build_page.HEAD

    def swap(old, new, count=1):
        nonlocal h
        if h.count(old) < 1 or count and h.count(old) != count:
            raise SystemExit('Mẫu trang đã đổi: ' + old[:70])
        h = h.replace(old, new)
    swap('../assets/', up + 'assets/', 0)
    swap('href="../vi/index.html"', 'href="%svi/index.html" data-en-href="%sen/index.html"' % (up, up), 0)
    swap('</head>', '<link rel="stylesheet" href="%sassets/pali.css">\n%s\n</head>' % (up, HEAD_SCRIPT))
    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % E(title), h, count=1)
    h = re.sub(r'<span class="crumb hide-s">.*?</span>\n', lambda m: '<span class="crumb hide-s"><span aria-hidden="true">› </span>%s</span>\n' % crumb, h, count=1, flags=re.S)
    h = re.sub(r'<span class="langs".*?</span>\n', '<span class="langs" role="group" aria-label="Language"><a href="?" hreflang="vi" lang="vi" aria-current="true">VI</a><i>|</i><a href="?lang=en" hreflang="en" lang="en">EN</a></span>\n', h, count=1, flags=re.S)
    swap('<a class="btn" href', '<button class="btn" id="tree-btn" type="button" hidden aria-expanded="false" aria-controls="tree" aria-label="Mở cây thư mục" data-en-aria-label="Open the tree"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>\n<a class="btn" href')
    for vi, en in (('Trang chủ', 'Home'), ('Cỡ chữ và phông', 'Text size and font'), ('Giao diện', 'Appearance')):
        swap('aria-label="%s" title="%s"' % (vi, vi), 'aria-label="%s" title="%s" data-en-aria-label="%s" data-en-title="%s"' % (vi, vi, en, en))
    swap('<a class="skip" href="#main">Đến nội dung</a>', '<a class="skip" href="#main">%s</a>' % both(('Đến nội dung', 'Skip to content')))
    swap('<a href="privacy.html">Bảo mật & Bản quyền</a>', '<a href="%svi/privacy.html" data-en-href="%sen/privacy.html">%s</a>' % (up, up, both(('Bảo mật & Bản quyền', 'Privacy & Copyright'))))
    # pali.js đổi nhãn trước khi tk.js, tree.js đọc trang
    swap('<script src="%sassets/tk.js"></script>' % up, ''.join('<script src="%sassets/%s.js"></script>\n' % (up, x) for x in ('pali-script', 'pali', 'tk', 'tree')).rstrip('\n'))
    i, j = h.index('<main'), h.index('</main>') + len('</main>')
    return h[:i], h[j:]


def frame(edition, depth, title, crumb, main):
    head, foot = shell(depth, title, crumb)
    tree = '../' * (depth - 2) + 'tree.json'
    return '%s<div class="shell" data-tree="%s" data-root="./" data-tag="Pāli · %s"><nav class="tree" id="tree" aria-label="Cây thư mục Tam tạng" data-en-aria-label="Tipiṭaka tree"></nav>%s</div>%s' % (
        head, tree, EDITIONS[edition]['tag'], main, foot)


def script_buttons(edition):
    vi, en = EDITIONS[edition]['letters']
    rows = (('latn', ('Chỉ La-tinh', 'Roman only'), ('La-tinh', 'Roman')),
            ('natv', ('Chỉ chữ ' + vi, en + ' only'), (vi, en)),
            ('both', ('Song song', 'Side by side'), ('Cả hai', 'Both')))
    button, text = tip('i-seg', ('Về ba cách hiện chữ', 'About the three views'),
                       ('Đọc chữ La-tinh, đọc chữ %s, hoặc xem cả hai: màn hình rộng đặt hai cột cạnh nhau, màn hình hẹp xếp chữ %s ngay dưới từng đoạn La-tinh. Phông chữ %s chỉ tải khi quý vị bật. Lựa chọn được nhớ trong trình duyệt này.' % (vi, vi, vi),
                        'Read in Roman script, in %s script, or see both: a wide screen places them in two columns, a narrow screen puts %s just below each Roman passage. The %s font is downloaded only when you turn it on. Your choice is remembered in this browser.' % (en, en, en)))
    return ('<div class="segr ui" hidden><div class="seg" role="group" aria-label="Chọn chữ hiện trên trang" data-en-aria-label="Choose the script shown">%s</div>%s</div>%s' % (
        ''.join('<button type="button" data-v="%s" aria-pressed="%s"><span class="w">%s</span><span class="n">%s</span></button>' % (v, 'true' if v == 'latn' else 'false', both(wide), both(narrow)) for v, wide, narrow in rows), button, text))


def notes_html(notes, seen, unmarked=None):
    """Khối chú thích cuối trang. unmarked: chú thích không có dấu dẫn trong bản nguồn, đứng sau cùng dưới một dòng nhãn riêng."""
    out, last, unmarked = [], None, unmarked or {}
    for ident, row in [*notes.items(), *unmarked.items()]:
        if ident == next(iter(unmarked), None):
            out.append('<p class="fnu ui">%s</p>' % both(('Chú thích không có dấu dẫn trong bản nguồn', 'Notes without a reference mark in the source')))
            last = None
        if row.page != last:
            out.append('<p class="fnp ui">%s</p>' % both(('Trang %d của bản in' % row.page, 'Page %d of the printed edition' % row.page)))
            last = row.page
        mark = NOTE.match(row.lines[0]).group(0).strip()
        label, rest = (mark, row.lines[0][len(mark):]) if ident in seen else ('', row.lines[0])      # có con trỏ thì số là lối quay lại
        text = ('<a href="#r%s">%s</a>' % (ident[1:], E(label)) if label else '') + inline(rest, None, {}, seen)
        native = row.native
        if native is not None:
            native = [label] * bool(label) + [v for k, v in pieces(native[len(label):]) if k == 't' and v.strip()]
        out.append('<div class="fn" id="%s"><div class="la" lang="pi-Latn"%s>%s</div></div>' % (ident, ' data-native="%s"' % E(json.dumps(native, ensure_ascii=False)) if native else '', text))
    return '<section class="fns"><h2 class="fnh">%s</h2>%s</section>' % (both(('Chú thích của ấn bản', 'Notes of the edition')), '\n'.join(out)) if out else ''


def part_name(page):
    """Tên hiện của một bài, hai thứ tiếng; page là trang (tên bài đầu trang) hoặc một mục của texts."""
    extra = ('', '') if page['part'] == 1 else (' (tiếp)', ' (continued)')
    label = page.get('label', page['number'])
    name = '%s. %s' % (label, page['title']) if page['title'] and label != '' else page['title'] or page['printed']      # label: số in trong sách khi khác số thứ tự, ví dụ dải 1558–1613
    return name + extra[0], name + extra[1]


def pager(before, after, here=None):
    """here: trang đang dựng. Sang sách khác của Tiểu Bộ thì ghi kèm tên sách, vì tên phẩm hay trùng nhau ("Paṭhamo vaggo")."""
    def link(page, arrow):
        if not page:
            return '<span></span>'
        text = page['texts'][-1 if arrow == '‹' and 'heading' not in page else 0]      # bài liền trước là bài cuối của trang trước
        anchor = '#' + text['unit'] if text is not page['texts'][0] else ''
        names = page.get('heading') or part_name(text)
        if page['key'] in ('kn', 'vp', 'ap') and here and page['tiers'][0] != here['tiers'][0] and page['tiers'][0] != names[0]:
            names = tuple('%s · %s' % (page['tiers'][0], n) for n in names)
        shown = both(names)
        name = '%s ' + shown if arrow == '‹' else shown + ' %s'
        return '<a href="%s.html%s">%s</a>' % (page['id'], anchor, name % '<span aria-hidden="true">%s</span>' % arrow)
    return '<nav class="kpn ui" aria-label="Bài trước, bài sau" data-en-aria-label="Previous and next text">%s%s</nav>' % (link(before, '‹'), link(after, '›'))


def twin_link(edition, page, text, places, extra=''):
    """Lối sang đúng bài này ở ấn bản kia; hai ấn bản gộp bài vào trang khác nhau nên nối theo số bài."""
    place = (page['key'], text.get('place', text['number']))
    if place not in places:
        return ''      # ấn bản kia chưa có bộ này thì không bày nút
    other = EDITIONS[edition]['other']
    return '<div class="same ui"><span>%s</span><ul><li><a href="../../%s/sutta/%s">%s</a></li></ul>%s</div>' % (
        both(('Ấn bản khác', 'Other editions')), other, places[place], both(EDITIONS[other]['land']), extra)


def vi_button(link, label):
    return '<a href="../../../vi/vinaya/%s.html%s" lang="vi">%s</a>' % (link.vi, '#' + link.row if link.row else '', label)


def vi_link(edition, page, unit):
    """Lối sang bản dịch Việt của đúng bài Tạng Luật này (/vi/vinaya/). Chỉ ấn bản BJT, chỉ bài có bản Việt chắc chắn (vinaya_links.py).
    Bản Việt chia bài Pāli thành nhiều bài thì bày danh sách tên các bài, kèm nút (i)."""
    links = vinaya_links.links_of(page['id'], unit) if edition == 'bjt' else []
    if not links:
        return ''
    if len(links) == 1:
        return '<div class="xlink ui"><span>%s</span><ul><li>%s</li></ul></div>' % (
            both(('Bản dịch Việt', 'Vietnamese translation')), vi_button(links[0], both(('Tỳ khưu Indacanda', 'Bhikkhu Indacanda'))))
    button, text = tip('i-vi-' + unit, ('Về các bài của bản dịch Việt', 'About the texts of the Vietnamese translation'),
                       ('Bản dịch Việt chia phần này thành %d bài. Bấm tên bài để mở bản dịch. Trong lời kinh, nút của mỗi bài đặt ngay chỗ bài ấy bắt đầu.' % len(links),
                        'The Vietnamese translation divides this part into %d texts. Choose a title to open the translation. Within the Pāli, each text has its own button where it begins.' % len(links)))
    return '<div class="xlink many ui"><span>%s %s</span><ul>%s</ul></div>%s' % (
        both(('Bản dịch Việt · Tỳ khưu Indacanda', 'Vietnamese translation · Bhikkhu Indacanda')), button,
        ''.join('<li>%s</li>' % vi_button(x, E(vinaya_links.title_of(x.vi))) for x in links), text)


def vi_marks(edition, page, unit):
    """Nút đặt giữa lời kinh, ngay trước đoạn mở đầu của từng bài Việt: {chỗ trong tệp BJT: HTML}. Neo mang mã bài Việt để trang Việt trỏ về."""
    return {x.place: '<div class="xlink mark ui" id="%s"><span>%s</span><ul><li>%s</li></ul></div>\n' % (
        x.vi, both(('Bản dịch Việt', 'Vietnamese translation')), vi_button(x, E(vinaya_links.title_of(x.vi))))
        for x in (vinaya_links.links_of(page['id'], unit) if edition == 'bjt' else []) if x.place}


def rows_html(edition, page, places, seen, chip=('', '')):
    """Lời kinh của trang. Từ bài thứ hai trở đi có tựa, neo và lối sang ấn bản kia của riêng bài ấy; số đoạn đếm liền cả trang.
    Trang của một phẩm gồm các bài rất ngắn (page['heading']) thì tựa của nguồn làm tựa bài, không thêm tựa thứ hai; mỗi bài một khung có neo,
    lối sang ấn bản kia đặt trong khung của bài. chip: nút (i) và lời giải về lối ấy, đặt một lần ở lối đầu tiên của trang."""
    out, number, (button, explain) = [], 0, chip
    for k, text in enumerate(page['texts']):
        short = 'heading' in page
        if k and not short:
            out.append('<div class="ut" id="%s"><h2 lang="pi-Latn">%s</h2>%s%s</div>' % (text['unit'], both(part_name(text)), twin_link(edition, page, text, places), vi_link(edition, page, text['unit'])))
        marks = vi_marks(edition, page, text['unit'])
        rows = [marks.pop(row.place, '') + row_html(row, number + i, page['notes'], seen) for i, row in enumerate(text['rows'], 1)]
        if marks:
            raise SystemExit('nút sang bản Việt không có đoạn để đặt: %s %s' % (text['unit'], sorted(marks)))
        number += len(rows)
        body = '<div class="rows">\n%s\n</div>' % '\n'.join(rows)
        if short:
            twin = twin_link(edition, page, text, places, button)
            if twin:
                body, button, explain = twin + explain + '\n' + body, '', ''
        out.append('<section class="ut cp" id="%s">%s%s</section>' % (text['unit'], vi_link(edition, page, text['unit']), body) if short else body)
    return '\n'.join(out)


LIST_FROM, LIST_OPEN = 4, 12      # từ mấy bài thì có khung danh sách; nhiều nhất mấy bài thì khung mở sẵn


def texts_line(page):
    """Trang có vài bài thì nói ngay ở đầu trang, kèm lối tới từng bài. Trang của một phẩm (page['heading']) từ LIST_FROM bài thì dùng khung gập mở
    <details>: chạy được khi tắt JavaScript; trên LIST_OPEN bài thì thu gọn sẵn."""
    texts = page['texts']
    if len(texts) == 1:
        return ''
    if 'heading' in page and len(texts) >= LIST_FROM:
        return '<details class="txs%s ui" id="texts"%s><summary>%s</summary><ol>%s</ol></details>' % (
            '' if any(t['title'] for t in texts) else ' num', '' if len(texts) > LIST_OPEN else ' open', both(('Trang này có %d bài' % len(texts), 'This page has %d texts' % len(texts))),
            ''.join('<li><a href="#%s">%s</a></li>' % (t['unit'], ('<b>%s</b> ' % t.get('label', t['number']) if t.get('label', t['number']) != '' else '') + '<span lang="pi-Latn">%s</span>' % E(t['title']) if t['title'] else '<b>%s</b>' % t['printed']) for t in texts))
    return '<p class="tx-l ui">%s %s</p>' % (both(('Trang này có %d bài:' % len(texts), 'This page has %d texts:' % len(texts))),
                                            ' · '.join('<a href="#%s" lang="pi-Latn">%s</a>' % (t['unit'], both(part_name(t))) for t in texts))


def page_html(edition, page, before, after, places):
    """places: chỗ của từng bài ở ấn bản kia (text_places)."""
    ed = EDITIONS[edition]
    seen = set()
    button, text = tip('i-src', ('Về nguồn chữ Pāli', 'About the source of the Pāli text'), ed['about'])
    chip, chip_text = tip('i-ed', ('Về ấn bản khác', 'About other editions'),
                          ('Mở đúng bài này ở ấn bản kia. Mỗi ấn bản được giữ riêng, chữ có chỗ khác nhau.',
                           'Opens this same text in the other edition. Each edition is kept on its own, and the wording differs in places.'))
    rows = rows_html(edition, page, places, seen, (chip, chip_text) if 'heading' in page else ('', ''))
    notes = notes_html(page['notes'], seen, page.get('unmarked'))
    stray = STRAY_TIP[1] if STRAY_TIP[0] in rows + notes else ''
    twin_ed = '' if 'heading' in page else twin_link(edition, page, page, places, chip)
    twin = twin_ed + ('' if 'heading' in page else vi_link(edition, page, page['texts'][0]['unit']))
    names, nikaya = page.get('heading') or part_name(page), NIKAYAS[page['key']]['name']
    main = ('<main id="main"><article class="read pr"%s data-script-code="pi-%s"><p class="kick ui">%s</p><h1 lang="pi-Latn">%s</h1><p class="nt" lang="pi-%s" hidden></p>'
            '%s%s%s%s%s%s%s\n%s\n%s%s<aside class="note srcn"><p>%s</p></aside></article></main>') % (
        '' if 'heading' in page else ' id="%s"' % page['units'][0], ed['script'], both(tuple(' · '.join(dict.fromkeys(filter(None, (PITAKAS[pitaka_of(page['key'])][k], nikaya[k], vagga_of(page))))) for k in (0, 1))), both(names), ed['script'],
        land_line(ed, button), text, texts_line(page), twin, chip_text if twin_ed else '', script_buttons(edition), stray,
        rows, notes, pager(before, after, page), both(ed['source']))
    crumb = '<a href="../index.html">%s</a>' % both(ed['land'])
    title = names[0] if 'heading' in page else ' · '.join(part_name(t)[0] for t in page['texts'])
    if 'tiers' in page and vagga_of(page):      # nhiều phẩm trùng tên ("1. Paṭhamo vaggo"), nên tựa cửa sổ kèm tên tương ưng
        title += ' · ' + vagga_of(page).split(' · ')[0]
    return frame(edition, 3, '%s · %s · Tipiṭaka' % (title, ed['tag']), crumb, main)


def grouped(pages, at):
    """Chia các trang theo tầng thứ at của tựa, giữ thứ tự sách: [(tên tầng, các trang)]."""
    out = []
    for page in pages:
        name = page['tiers'][at] if at < len(page['tiers']) else ''
        if not out or out[-1][0] != name:
            out.append((name, []))
        out[-1][1].append(page)
    return out


def count_of(pages):
    # trang "(tiếp)" của ấn bản Mahāsaṅgīti lặp lại bài của trang trước nên không đếm; ở BJT giữ cách đếm cũ
    n = sum(len(p['texts']) for p in pages if p['part'] == 1 or p['script_edition'] != 'ms')
    return both(('%d bài' % n, '%d text%s' % (n, '' if n == 1 else 's')))


def tier_toc(items, key):
    """Mục lục Tương Ưng: mỗi sách một tựa, mỗi tương ưng một khung bấm để mở, trong khung là các phẩm (trang nhiều bài) và bài đứng riêng.
    Tăng Chi không có tầng sách: mỗi chương pháp số (nipāta) một khung; Tiểu Bộ mỗi sách một khung. Từng bài không kê ở đây (hàng nghìn bài làm trang quá nặng): danh sách bài có ở đầu mỗi trang, ở cây thư mục và ô Tìm bài."""
    def lines(pages, at):
        out = []
        for name, group in grouped(pages, at):
            if any(len(p['tiers']) > at + 1 for p in group):      # còn tầng ở dưới: tên phần (paṇṇāsaka), rồi các phẩm
                out.append('<li class="sg-p"><span lang="pi">%s</span><ol>%s</ol></li>' % (name, lines(group, at + 1)))
                continue
            if name and (len(group) > 1 or 'heading' not in group[0]):
                out.append('<li class="sg-v"><span lang="pi">%s</span> <span class="sg-c">%s</span></li>' % (name, count_of(group)))
            for p in group:
                inner = name and (len(group) > 1 or 'heading' not in p)
                out.append('<li%s><a href="%s/%s.html" lang="pi">%s</a>%s</li>' % (
                    ' class="sg-i"' if inner else '', pitaka_of(key), p['id'], both(p.get('heading') or part_name(p)), ' <span class="sg-c">%s</span>' % count_of([p]) if 'heading' in p and not inner else ''))
        return ''.join(out)

    def folds(pages, at):
        return ''.join('<details class="sg"><summary><span lang="pi">%s</span> <span class="sg-c">%s</span></summary><ol>%s</ol></details>' % (name, count_of(group), lines(group, at + 1))
                       for name, group in grouped(pages, at))
    mine = [p for p in items if p['key'] == key]
    if not NIKAYAS[key]['fold']:
        return folds(mine, 0)
    return ''.join('<h3 class="bk-g bk-g0" lang="pi">%s</h3>%s' % (book, folds(pages, 1)) for book, pages in grouped(mine, 0))


def nikaya_toc(key, items, places):
    """Khối mục lục của một bộ: từng phẩm và các bài của phẩm. Bộ đầu mở sẵn, các bộ sau bấm để mở."""
    nikaya, parts = NIKAYAS[key], []
    total = nikaya.get('last_ms', nikaya['last']) if items and items[0]['script_edition'] == 'ms' else nikaya['last']
    if 'vaggas' not in nikaya:
        parts = [tier_toc(items, key)]
    for name, _, _ in nikaya.get('vaggas', ()):
        rows = [p for p in items if p['key'] == key and vagga_of(p) == name]
        parts.append('<h3 class="bk-g bk-g0" lang="pi">%s</h3><ol class="bk-l">%s</ol>' % (name, ''.join(
            '<li value="%d"><a href="sutta/%s" lang="pi">%s</a>%s</li>' % (t['number'], places[key, t['number']], E(t['title']), ''.join(
                ' <a class="m" href="sutta/%s.html">%s</a>' % (q['id'], both(('phần %d' % q['part'], 'part %d' % q['part']))) for q in rows if q['number'] == t['number'] and q['part'] > 1))
            for p in rows if p['part'] == 1 for t in p['texts'])))
    return '<details class="bk"%s><summary><span class="bk-n">%s</span> <span class="bk-p" lang="pi">%s</span> <span class="bk-c">%s</span></summary><div class="bk-b">%s</div></details>' % (
        ' open' if key == next(iter(NIKAYAS)) else '', both(nikaya['name']), nikaya['pali'], both(('{:,} bài'.format(total).replace(',', '.'), '{:,} texts'.format(total))), ''.join(parts))


def index_html(edition, items):
    places = text_places(items)
    ed = EDITIONS[edition]
    other = EDITIONS[ed['other']]
    button, text = tip('i-toc', ('Về ấn bản này', 'About this edition'), ed['about'])
    main = ('<main id="main"><article class="read pr kn toc"><h1>%s</h1>%s%s'
            '<div class="same ui"><span>%s</span><ul><li><a href="../%s/index.html">%s</a></li></ul></div>'
            '<div class="same ui"><span>%s</span><ul><li><a href="../../vi/councils.html" data-en-href="../../en/councils.html">%s</a></li></ul></div>'
            '%s'
            '<aside class="note srcn"><p>%s</p></aside></article></main>') % (
        both(ed['name']), land_line(ed, button), text, both(('Ấn bản khác', 'Other editions')), ed['other'], both(other['land']),
        both(('Khảo cứu', 'Study')), both(('Các kỳ Kết tập kinh điển', 'The Buddhist Councils')),
        ''.join('<h2 class="vgrp" id="%s"><svg class="h1i" viewBox="0 0 24 24" aria-hidden="true">%s</svg>%s</h2>%s' % (
            pitaka, SEAL, both(names), ''.join(nikaya_toc(key, items, places) for key in keys_of(edition) if pitaka_of(key) == pitaka))
            for pitaka, names in PITAKAS.items() if any(pitaka_of(key) == pitaka for key in keys_of(edition))), both(ed['source']))
    return frame(edition, 2, '%s · Tipiṭaka' % ed['name'][0], both(ed['land']), main)


def tree_of(edition, items):
    """Cây thư mục riêng của ấn bản; e là tên hiện ở bản Anh khi khác bản Việt."""
    def leaves(p):
        # bài không đứng đầu trang: p là mã trang, s là neo, như cây chung của trang đọc tiếng Việt
        for k, text in enumerate(p['texts']):
            vi, en = part_name(text)
            yield dict({'p': p['id'], 's': text['unit'], 't': vi} if k else {'i': p['id'], 't': vi}, **({'e': en} if p['part'] > 1 else {}))

    def node(name, english=None, **more):
        return dict({'t': name}, **({'e': english} if english and english != name else {}), **more)

    def tiers(pages, at):
        # Tương Ưng: sách, tương ưng, (phần), phẩm, bài; Tăng Chi: chương pháp số, (năm mươi bài), phẩm, bài; Tiểu Bộ: sách, (chương), (phẩm), bài. Phẩm nằm gọn một trang nhiều bài thì chính mục phẩm mở trang ấy.
        out = []
        for name, group in grouped(pages, at):
            if any(len(p['tiers']) > at + 1 for p in group):
                out.append(node(name, c=tiers(group, at + 1)))
                continue
            inner = [dict(node(p['heading'][0]), i=p['id'], c=[{'p': p['id'], 's': t['unit'], 't': part_name(t)[0]} for t in p['texts']]) if len(p['texts']) > 1 else dict(node(p['heading'][0]), i=p['id']) if 'heading' in p
                     else {'i': p['id'], 't': part_name(p)[0]} for p in group]
            out += inner if not name else [inner[0] if len(group) == 1 and 'heading' in group[0] else node(name, c=inner)]
        return out

    def branch(key, nikaya):
        if key in ('vp', 'ap'):      # Tạng Luật, Tạng Thắng Pháp không có tầng bộ: các sách đứng thẳng dưới Tạng
            return tiers([p for p in items if p['key'] == key], 0)
        if 'vaggas' not in nikaya:
            return node(*nikaya['name'], c=tiers([p for p in items if p['key'] == key], 0))
        groups = [{'t': name, 'c': [x for p in items if p['key'] == key and vagga_of(p) == name for x in leaves(p)]} for name, _, _ in nikaya['vaggas']]
        return {'t': nikaya['name'][0], 'e': nikaya['name'][1], 'c': groups}
    out = []
    for pitaka, names in PITAKAS.items():
        keys = [key for key in keys_of(edition) if pitaka_of(key) == pitaka]
        if keys:
            out.append({'t': names[0], 'e': names[1], 'k': pitaka, 'c': [x for key in keys for x in ([branch(key, NIKAYAS[key])] if pitaka == 'sutta' else branch(key, NIKAYAS[key]))]})
    return out


def build():
    """Mọi tệp cần có trong site/pali/: {đường dẫn: chữ}."""
    out, every = {}, {edition: pages(edition) for edition in EDITIONS}
    places = {edition: text_places(items) for edition, items in every.items()}
    # twin_link tra theo mã bài của trang đang dựng, nên ghi thêm chỗ của bài bên kia dưới mã bài bên này
    pairs = crosswalk(every)
    own = {edition: dict(places[edition]) for edition in places}
    for edition in places:
        places[edition] = {k: v for k, v in places[edition].items() if k[0] not in CROSSED}
    for key, bjt, ms in pairs:
        places['bjt'][key, ms] = own['bjt'][key, bjt]
        places['ms'][key, bjt] = own['ms'][key, ms]
    for edition, items in every.items():
        for before, page, after in zip([None] + items, items, items[1:] + [None]):
            # bài trước, bài sau chỉ nối trong một bộ
            before, after = (p if p and p['key'] == page['key'] else None for p in (before, after))
            out['%s/%s/%s.html' % (edition, pitaka_of(page['key']), page['id'])] = page_html(edition, page, before, after, places[EDITIONS[edition]['other']])
        out[edition + '/index.html'] = index_html(edition, items)
        out[edition + '/tree.json'] = json.dumps(tree_of(edition, items), ensure_ascii=False, separators=(',', ':')) + '\n'
    return out


def files_on_disk():
    """Các tệp đang có trong site/pali/, trừ chỉ mục tìm (<ấn bản>/search/<bộ>.json) do search_index.py ghi."""
    return {os.path.relpath(os.path.join(folder, n), OUT).replace(os.sep, '/') for folder, _, names in os.walk(OUT) for n in names if os.path.basename(folder) != 'search'}


def main():
    built = build()
    for name in files_on_disk() - set(built):
        os.remove(os.path.join(OUT, name))
    for name, text in built.items():
        path = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
    search_index.write(ROOT)
    print('Đã dựng %d trang đọc, 2 mục lục /pali/' % sum(n.split('/')[1] in PITAKAS for n in built if n.count('/') == 2))


if __name__ == '__main__':
    main()
