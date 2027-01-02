# Chốt chặn công khai: chữ BJT chỉ được có ở trang của bài trong data/bjt/PUBLISH.txt, và ở trang đọc /pali/bjt/ của các bài đã nạp vào data/pali/bjt/.
# Soi mọi tệp chữ trong site/ theo ba lớp: dấu hiệu của bộ dựng, chữ Sinhala, cụm 4 chữ liền nhau trùng với nguồn BJT.
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page
import bjt_translit as T
import pali_build_pages
import meaning_corpus
import patimokkha_data
import search_index

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = 4
MARKERS = ('bjt-part', 'ed-bjt', 'data-pali=', 'id="psw"')
SINHALA = re.compile('[\u0D80-\u0DFF]')
BINARY = ('.png', '.jpg', '.ico', '.woff', '.woff2')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def words(text):
    return re.findall(r'[^\W\d_]+', unicodedata.normalize('NFC', text).replace('ṁ', 'ṃ').casefold())


def grams(text):
    w = words(text)
    return {tuple(w[i:i + N]) for i in range(len(w) - N + 1)}


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (dict, list)):
        for v in value.values() if isinstance(value, dict) else value:
            yield from strings(v)


def source_grams():
    out = set()
    for path in glob.glob(os.path.join(ROOT, 'data/bjt/source/vp-*.json')):
        for page in json.loads(read(path))['pages']:
            for part in ('entries', 'footnotes'):
                for e in page['pali'].get(part) or []:
                    out |= grams(T.strip_marks(T.transliterate(e['text'], strict=False))[0])
    return out


def own_grams(text_id):
    # Câu Pāli nằm sẵn trong bản dịch Việt (kể cả chú thích) và bản Mahāsaṅgīti của bài thì không phải BJT lọt ra.
    path = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % text_id)
    if not os.path.exists(path):
        return set()
    item, out = json.loads(read(path)), set()
    for s in strings(item):
        out |= grams(s)
    if item.get('pali_source'):
        segs = json.loads(read(os.path.join(ROOT, 'data/tamtangpaliviet/pali/%s.json' % item['pali_source']['id'])))['segments']
        out |= grams(' '.join(segs.values()))
    return out


SOURCE = source_grams()


# Bài Mahāsaṅgīti đã nạp, mọi bộ: {'dn16': chữ của bài, 'sn35.33': …}. Một tệp của Tương Ưng, Tăng Chi mang nhiều bài nên gom theo mã câu.
MS_UNITS = {}
for path in glob.glob(os.path.join(ROOT, 'data/pali/ms/sutta/**/*.json'), recursive=True) + glob.glob(os.path.join(ROOT, 'data/pali/ms/vinaya/**/*.json'), recursive=True) + glob.glob(os.path.join(ROOT, 'data/pali/ms/abhidhamma/**/*.json'), recursive=True):
    with open(path, encoding='utf-8') as f:
        for key, segment in json.load(f).items():
            MS_UNITS.setdefault(key.split(':')[0], []).append(segment)
MS_PAGES = os.path.join('site', 'pali', 'ms', 'sutta')


def strip_tags(text):
    # Nguồn Mahāsaṅgīti có thẻ <b> quanh chữ; trang đã bỏ thẻ khi so, nên bỏ thẻ ở nguồn trước khi lấy cụm chữ
    return re.sub(r'<[^>]+>', ' ', text)


def ms_grams(unit):
    # Trang Mahāsaṅgīti có nhiều câu trùng lời với BJT: chữ có sẵn trong dữ liệu Mahāsaṅgīti của chính bài thì không phải BJT lọt sang.
    # Chỉ gọi cho trang nằm dưới site/pali/ms/sutta/ và chỉ mục tìm của chính các trang ấy.
    # Mã bài đứng sau trong trang nhiều bài có dạng <trang>#<bài>: chỉ miễn chữ của đúng bài ấy.
    segments = MS_UNITS.get(re.split('[/#]', unit)[-1].split('--')[0])
    return grams(strip_tags(' '.join(segments))) if segments else set()


def leaks(text, text_id, is_page, ms=False, sinhala_ui=False):
    found = [m for m in MARKERS if is_page and m in text]
    plain = re.sub(r'<[^>]+>', ' ', html.unescape(text))
    if SINHALA.search(html.unescape(text)) and not sinhala_ui:
        found.append('chữ Sinhala')
    hit = grams(plain) & SOURCE
    if sinhala_ui:      # giao diện tiếng Sinhala được viết chữ Sinhala, nhưng đổi sang La-tinh thì vẫn không được trùng cụm chữ BJT
        hit |= grams(T.strip_marks(T.transliterate(plain, strict=False))[0]) & SOURCE
    if hit:
        hit -= own_grams(text_id) | (ms_grams(text_id) if ms else set())
        # trang nhiều bài: kể cả chữ Mahāsaṅgīti của các bài có trong trang, theo đúng mã bài ghi trong trang,
        # và chỗ giáp giữa hai bài liền nhau (bỏ thẻ đi thì câu cuối bài này nối vào câu đầu bài sau)
        units = re.findall(r'<(?:div|section) class="ut(?: cp)?" id="((?:mn|sn|an|kp|dhp|ud|iti|snp|vv|pv|thag|thig|tha-ap|thi-ap|bv|cp|ja|mnd|cnd|ps|ne|pe|mil|pli-tv-[a-z\-]+?|ds|vb|dt|pp|kv|ya|patthana)\d[\d.\-]*)">', text) if ms and is_page else []
        if units:
            page = list(dict.fromkeys([text_id.split('--')[0]] + units))
            hit -= set().union(*(ms_grams(u) for u in page))
            hit -= grams(strip_tags(' '.join(x for u in page for x in MS_UNITS.get(u, ()))))
    return found + [' '.join(g) for g in sorted(hit)[:3]]


def index_leaks(root, allowed, pitaka='vinaya'):
    # Chỉ mục tìm kiếm gom chữ của mọi bài nên soi từng bài một: lớp BJT chỉ được có ở bài đã mở, chữ còn lại soi như trang thường.
    out = []
    for text_id, rows in search_index.load(root, pitaka).items():
        if text_id not in allowed and any(layer == 'bjt' for _, layer, _ in rows):
            out.append(text_id + ': lớp BJT của bài chưa mở')
        out += ['%s: %s' % (text_id, x) for x in leaks(' | '.join(t for _, layer, t in rows if layer != 'bjt' or text_id not in allowed), text_id, False, search_index.edition_of(pitaka) == 'ms')]
    return out


PATIMOKKHA = os.path.join('site', 'patimokkha', 'rules.json')
PATIMOKKHA_MS = {r['id']: patimokkha_data.pali_lines(r) for r in patimokkha_data.read_json(patimokkha_data.RULES)['rules']}


def patimokkha_rest(raw):
    bundle = json.loads(raw)
    for rule in bundle['rules']:
        if rule['pali'] == PATIMOKKHA_MS.get(rule['id']):
            rule['pali'] = []
    return json.dumps(bundle, ensure_ascii=False)


COUNCILS = [os.path.join('site', lang, 'councils.html') for lang in ('vi', 'en')]
# tệp chữ của giao diện tiếng Sinhala: liệt kê đích danh, không miễn cả thư mục
SINHALA_UI = [os.path.join('site', 'si', n + '.html') for n in ('index', 'privacy', 'councils')] + [os.path.join('site', 'assets', 'i18n', n) for n in ('si.json', os.path.join('pali', 'si.json'), 'languages.json')]


def scan(root):
    allowed = bjt_page.published(root)
    pali = {os.path.join('site', 'pali', 'bjt', 'sutta', unit + '.html') for unit in pali_build_pages.bjt_units()}
    pali |= {os.path.join('site', 'pali', 'bjt', 'vinaya', p['id'] + '.html') for p in pali_build_pages.load('pages-bjt.json')['pages'] if p['pitaka'] == 'vinaya'}      # trang Tạng Luật /pali/bjt/vinaya/
    pali |= {os.path.join('site', 'pali', 'bjt', 'abhidhamma', p['id'] + '.html') for p in pali_build_pages.load('pages-bjt.json')['pages'] if p['pitaka'] == 'abhidhamma' and pali_build_pages.is_built(p['id'])}      # trang Tạng Thắng Pháp /pali/bjt/abhidhamma/ (chỉ các sách đã dựng)
    pali |= {os.path.normpath(f) for p in search_index.PARTS if search_index.edition_of(p) == 'bjt' for f in search_index.all_files(root, p)}      # chỉ mục tìm của chính các trang ấy, kể cả tệp con của chỉ mục đã chia
    children = {os.path.normpath(f) for p in search_index.PARTS for f in search_index.part_files(root, p)}      # tệp con của chỉ mục đã chia: soi cùng tệp chính, từng bài một
    out, count = [], 0
    for folder, _, names in os.walk(os.path.join(root, 'site')):
        for name in names:
            path = os.path.join(folder, name)
            if name.endswith(BINARY):
                continue
            count += 1
            if os.path.relpath(path, root) in pali or os.path.relpath(path, root) in children:
                continue
            # kho kệ Pháp Cú của "Tìm theo ý nghĩa": chỉ miễn soi khi trùng từng byte với bản dựng từ chỉ mục các trang đã đăng
            if os.path.relpath(path, root) == meaning_corpus.OUT and read(path) == meaning_corpus.build(root):
                continue
            text_id = os.path.splitext(name)[0]
            # chỉ đúng trang đọc của bài được phép mới miễn soi
            if text_id in allowed and os.path.relpath(path, root) == os.path.join('site', 'vi', 'vinaya', text_id + '.html'):
                continue
            # gói của trang học Pātimokkha: bỏ lời Pāli trùng từng chữ với nguồn Mahāsaṅgīti, phần còn lại vẫn soi
            if os.path.relpath(path, root) == PATIMOKKHA:
                found = leaks(patimokkha_rest(read(path)), 'rules', False)
                if found:
                    out.append((PATIMOKKHA, found))
                continue
            pitaka = next((p for p in search_index.PARTS if os.path.relpath(path, root) == search_index.index_file(p)), None)
            if pitaka:
                found = index_leaks(root, allowed, pitaka)
            else:
                raw = read(path)
                if os.path.relpath(path, root) in COUNCILS:      # câu trích ngắn đã duyệt; test_councils.py buộc đúng danh sách, phần còn lại của trang vẫn soi
                    raw = re.sub(r'<q lang="pi">[^<]{1,200}</q>', '', raw)
                found = leaks(raw, text_id, name.endswith('.html'), os.path.relpath(folder, root) in (MS_PAGES, MS_PAGES[:-len('sutta')] + 'vinaya', MS_PAGES[:-len('sutta')] + 'abhidhamma'),
                              sinhala_ui=os.path.relpath(path, root) in SINHALA_UI)
            if found:
                out.append((os.path.relpath(path, root), found))
    return out, count


# 1. site/ đang có: ngoài danh sách không trang nào có chữ BJT; bài trong danh sách thì có thật
assert len(SOURCE) > 50000, 'nguồn BJT đọc thiếu, phép soi không đáng tin'
found, count = scan(ROOT)
assert not found, found
assert count > 300, 'soi thiếu tệp: %d' % count
for text_id in bjt_page.published(ROOT):
    assert 'bjt-part' in read(os.path.join(ROOT, 'site/vi/vinaya/%s.html' % text_id)), 'bài trong danh sách nhưng trang chưa có BJT: ' + text_id

# gói học Pātimokkha chỉ được miễn lời Mahāsaṅgīti đúng giới: đổi lời một giới, hay thêm câu BJT vào chỗ khác, vẫn bị bắt
for field in ('pali', 'vi'):
    study = json.loads(read(os.path.join(ROOT, PATIMOKKHA)))
    study['rules'][0][field].append(next(b['latin'] for b in json.loads(read(os.path.join(ROOT, 'data/bjt/sample/bu-vb-1.bjt.json')))['blocks'] if len(b['latin'].split()) > 8))
    assert leaks(patimokkha_rest(json.dumps(study, ensure_ascii=False)), 'rules', False), field

# 2. phép soi phải bắt được: dấu hiệu, chữ Sinhala, và chữ BJT trần không có dấu hiệu nào
plain = read(os.path.join(ROOT, 'site/vi/vinaya/bu-vb-4-1.html'))
sample = json.loads(read(os.path.join(ROOT, 'data/bjt/sample/bu-vb-1.bjt.json')))['blocks']
line = next(b for b in sample if len(b['latin'].split()) > 8)
assert not leaks(plain, 'bu-vb-4-1', True)
assert leaks(plain + '<span class="bjt-part">x</span>', 'bu-vb-4-1', True)
assert leaks(plain + line['native'], 'bu-vb-4-1', True)
assert leaks(plain + line['native'], 'bu-vb-4-1', True, sinhala_ui=True)      # tệp giao diện Sinhala vẫn không được chép câu BJT
assert not leaks('<p>සිංහල</p>', 'si', True, sinhala_ui=True)
assert leaks(plain + '<p>' + line['latin'] + '</p>', 'bu-vb-4-1', True)
assert leaks(json.dumps([line['latin']], ensure_ascii=False), 'tree', False)
# lời Mahāsaṅgīti trùng BJT chỉ được miễn ở đúng trang của bài ấy; nơi khác, dù tệp mang cùng tên, vẫn bị bắt
assert {'dn16', 'mn1', 'sn1.1', 'an1.1'} <= set(MS_UNITS) and len(MS_UNITS) == 34 + 152 + 1937 + 2033 + 2748 + 442 + 1102, len(MS_UNITS)
for unit in ('dn16', 'mn1'):
    segments = ' '.join(MS_UNITS[unit])
    assert leaks(segments, unit, True) and not leaks(segments, unit, True, ms=True), unit
    assert leaks(segments, 'dn1', True, ms=True), 'miễn nhầm sang bài khác: ' + unit
# trang nhiều bài: miễn thêm đúng bài có ghi trong trang, không miễn cho bài khác
second = '<div class="ut" id="mn111">' + ' '.join(MS_UNITS['mn111'])
assert not leaks(second, 'mn110', True, ms=True) and leaks(second.replace('mn111', 'mn112'), 'mn110', True, ms=True) and leaks(second, 'mn110', True)


# 3. bộ dựng trên bản chép tạm, lần lượt từng bài trong danh sách trắng
def item_of(text_id):
    return json.loads(read(os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % text_id)))


def page_of(root, text_id):
    return os.path.join(root, 'site/vi/vinaya/%s.html' % text_id)


def build(root, text_id, publish):
    """Dựng một bài với danh sách trắng cho sẵn (None: không có tệp). Trả về (mã thoát, lời báo, trang hoặc None)."""
    path = os.path.join(root, 'data/bjt/PUBLISH.txt')
    if os.path.exists(path):
        os.remove(path)
    if publish is not None:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(publish)
    page = page_of(root, text_id)
    if os.path.exists(page):
        os.remove(page)
    r = subprocess.run([sys.executable, '-I', os.path.join(root, 'tools/tamtang_build_page.py'),
                        os.path.join(root, 'data/tamtangpaliviet/vinaya/%s.json' % text_id)], capture_output=True, text=True)
    text = read(page) if os.path.exists(page) else None
    if text is not None:
        os.remove(page)
    return r.returncode, r.stdout + r.stderr, text


everything = sorted(bjt_page.published(ROOT))
# Tập 4 đến 9 (285 bài) dựng gộp một lượt; các ca từ chối chỉ thử bài đầu của mỗi sách, vì cùng một đường mã
volume_texts = [t for t in everything if bjt_page.is_volume_text(t)]
opened = [t for t in everything if t not in volume_texts] + ['mv-1-1', 'cv-1-1', 'pv-1-1-1']
assert set(opened) <= set(everything)
with tempfile.TemporaryDirectory() as td:
    for d in ('tools', 'data', 'site'):
        shutil.copytree(os.path.join(ROOT, d), os.path.join(td, d))
    # bỏ mọi trang được phép có BJT, để phép soi bên dưới chỉ thấy trang vừa dựng
    for text_id in everything:
        os.remove(page_of(td, text_id))
    r = subprocess.run([sys.executable, '-I', os.path.join(td, 'tools/tamtang_build_page.py'), 'volumes'], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    for text_id in volume_texts:
        assert read(page_of(td, text_id)) == read(page_of(ROOT, text_id)), 'trang trong kho khác bản dựng lại: ' + text_id
        os.remove(page_of(td, text_id))
    for text_id in opened:
        code, out, page = build(td, text_id, text_id + '\n')
        assert code == 0 and page == read(page_of(ROOT, text_id)), 'trang trong kho khác bản dựng lại: %s %s' % (text_id, out)

        # tệp xếp vẫn còn nhưng danh sách trống
        code, out, page = build(td, text_id, '# chưa mở bài nào\n')
        assert code != 0 and page is None, 'bài ngoài danh sách phải bị từ chối: ' + text_id

        for publish in (None, text_id + ' bu-vb-1\n'):
            code, out, page = build(td, text_id, publish)
            assert code != 0 and page is None, (text_id, publish, out)

        align = os.path.join(td, 'data/bjt/align/%s.json' % text_id)
        os.rename(align, align + '.bak')
        code, out, page = build(td, text_id, text_id + '\n')
        assert code != 0 and page is None, 'thiếu tệp xếp phải dừng: ' + text_id
        os.rename(align + '.bak', align)
    build(td, opened[0], '# chưa mở bài nào\n')
    # chỉ mục cũ còn chữ BJT của bài đã rút thì phép soi phải bắt được; dựng lại từ các trang còn lại thì sạch
    found, _ = scan(td)
    assert [f[0] for f in found] == [search_index.INDEX], found
    search_index.write(td)
    found, _ = scan(td)
    assert not found, found
    # chữ BJT nằm sai lớp trong chỉ mục cũng phải bắt được
    index = search_index.load(td)
    index['bu-vb-4-1'].append([999, 'vi', line['latin']])
    with open(os.path.join(td, search_index.INDEX), 'w', encoding='utf-8') as f:
        f.write(search_index.dump(index))
    assert scan(td)[0], 'phải bắt được chữ BJT ghi nhầm lớp trong chỉ mục'
    # chép nguyên một trang Mahāsaṅgīti sang chỗ khác, giữ tên tệp: vẫn phải bắt được
    search_index.write(td)
    copy = os.path.join(td, 'site/vi/sutta/dn16.html')
    shutil.copy(os.path.join(td, MS_PAGES, 'dn16.html'), copy)
    assert [f[0] for f in scan(td)[0]] == [os.path.relpath(copy, td)], 'chữ Mahāsaṅgīti trùng BJT ngoài /pali/ms/sutta/ phải bị bắt'

# 4. gọi thẳng bộ nạp với bài ngoài danh sách cũng bị từ chối
try:
    bjt_page.load(ROOT, 'bu-vb-4-1', 1)
except SystemExit as e:
    assert 'PUBLISH.txt' in str(e), e
else:
    raise AssertionError('bjt_page.load phải từ chối bài ngoài danh sách')
print('ĐẠT (%d tệp trong site/, %d bài được mở)' % (count, len(everything)))
