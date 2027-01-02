# Dựng chỉ mục cho phần "Tìm trong nội dung bài": mỗi Tạng một tệp cạnh trang của Tạng ấy (site/vi/<tạng>/search.json),
# mỗi bộ của mỗi ấn bản Pāli một tệp (site/pali/<bjt|ms>/search/<bộ>.json, chỉ mang chữ La-tinh, mã bài có tên ấn bản đứng trước: bjt/dn-1-1;
# bài không đứng đầu một trang nhiều bài thì kèm neo: bjt/mn-1-1-6#mn-1-1-7),
# và tệp kê site/assets/search-index.json ghi phần nào đã có, dung lượng tải (MB, đã nén) để ghi trên nút. Tạng hay bộ chưa có trang thì không có tệp.
# Chỉ mục quá WARN_BYTES (Tiểu Bộ có hơn 6 MB chữ) thì chia thành nhiều tệp cho điện thoại tải nhẹ: tệp chính (kn.json) chỉ liệt kê các tệp con
# {"v":1,"parts":["kn-1.json","kn-2.json","kn-3.json"]}, mỗi tệp con (kn-1.json…) cùng dạng với tệp thường và mang trọn các bài liền nhau; nút và mã bài vẫn là một (bjt/kn).
# Chỉ đọc trang đã dựng trong site/, không mở data/, nên bài chưa lên trang thì không thể có trong chỉ mục.
# Chữ giữ nguyên văn như trang, chỉ bỏ số chú thích [n], bỏ dấu nối ẩn và gộp khoảng trắng. Mỗi bài một dòng, xếp theo thứ tự sách của cây thư mục.
# Chạy: python3 -I tools/search_index.py          ghi lại chỉ mục (hai bộ dựng trang tự gọi bước này)
#       python3 -I tools/search_index.py --check  so chỉ mục với trang
import glob
import gzip
import json
import math
import os
import re
import sys
import unicodedata
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PITAKAS = ('vinaya', 'sutta', 'abhidhamma')      # khoá Tạng, đúng tên thư mục trang và khoá k trong tree.json
EDITIONS = ('bjt', 'ms')                         # hai ấn bản Pāli
NIKAYAS = ('dn', 'mn', 'sn', 'an', 'kn', 'vp', 'ap')    # các bộ của ấn bản Pāli: chữ đầu mã bài (dn-1-1, dn16); vp là Tạng Luật, ap là Tạng Thắng Pháp (chỉ ấn bản bjt), trang ở thư mục vinaya, abhidhamma
FOLDERS = {'vp': 'vinaya', 'ap': 'abhidhamma'}   # bộ không chia nikāya: thư mục trang của Tạng; các bộ khác ở sutta
PARTS = PITAKAS + tuple('%s/%s' % (e, n) for e in EDITIONS for n in NIKAYAS)
PAGES = 'site/vi/vinaya'
INDEX = PAGES + '/search.json'
MANIFEST = 'site/assets/search-index.json'
WARN_BYTES, MAX_BYTES = 4 * 2 ** 20, 5 * 2 ** 20        # chưa nén; một tệp quá mức này thì điện thoại tải lâu và tốn bộ nhớ, phải chia nhỏ hơn
SPLIT_BYTES, PART_BYTES = 4 * 2 ** 20, 3 * 2 ** 20      # chỉ mục chưa chia quá SPLIT_BYTES thì chia; mỗi tệp con cỡ ngần này hoặc nhỏ hơn
VERSION = 1
SOFT_HYPHEN = '\u00ad'
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
BLOCK = {'blockquote', 'div', 'li', 'ol', 'p', 'table', 'td', 'tr', 'ul'}      # ranh giới khối tính như một dấu cách


class Rows(HTMLParser):
    """Lấy chữ từng hàng <div class="rw" id="kN"> thành [N, lớp, chữ]; lớp là vi, bjt hoặc ms. edition: ấn bản của trang Pāli, None là trang có bản dịch."""

    def __init__(self, edition=None):
        super().__init__(convert_charrefs=True)
        self.edition = edition
        self.stack, self.rows, self.row, self.text = [], [], None, None
        self.parts = []      # [(neo của bài trong trang, số hàng đã đọc trước bài ấy)]

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            if tag == 'br':
                self.handle_data(' ')
            return
        if tag in BLOCK:
            self.handle_data(' ')
        attrs = dict(attrs)
        classes = (attrs.get('class') or '').split()
        layer = self.stack[-1][1] if self.stack else None
        if self.edition and 'ut' in classes:
            self.parts.append((attrs['id'], len(self.rows)))
        if 'rw' in classes:
            self.row, self.text = re.fullmatch(r'k(\d+)', attrs['id']).group(1), {}
        elif self.row:
            if 'vn' in classes:
                layer = 'vi'
            elif 'pl' in classes:
                layer = 'bjt'      # cả ô Pāli, nên dấu cách giữa hai đoạn BJT không bị rơi
            elif self.edition and 'la' in classes:
                layer = self.edition
            elif tag == 'a' and 'fr' in classes or self.edition and (tag == 'sup' or 'stray' in classes):      # stray: dấu Sinhala lạc chỗ và nút (i) của nó
                layer = None
        self.stack.append((tag, layer, 'rw' in classes))

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        opened, _, is_row = self.stack.pop()
        if opened != tag:
            raise ValueError('thẻ đóng không khớp: <%s> … </%s>' % (opened, tag))
        if is_row:
            for layer in ('vi', 'bjt', 'ms'):
                text = clean(self.text.get(layer, ''))
                if text:
                    self.rows.append([int(self.row), layer, text])
            self.row = None

    def handle_data(self, data):
        layer = self.stack[-1][1] if self.stack else None
        if self.row and layer:
            self.text[layer] = self.text.get(layer, '') + data


def clean(text):
    # Dấu nối ẩn (U+00AD) không hiện trên trang; bỏ ở chỉ mục để từ không bị cắt đôi. Trang và dữ liệu nguồn giữ nguyên.
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', text.replace(SOFT_HYPHEN, ''))).strip()


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def edition_of(part):
    """Ấn bản của một phần Pāli ('bjt/dn' là bjt); Tạng có bản dịch thì None."""
    return part.split('/')[0] if '/' in part else None


def pages_dir(part):
    return 'site/pali/%s/%s' % (edition_of(part), FOLDERS.get(part.split('/')[-1], 'sutta')) if edition_of(part) else 'site/vi/' + part


def index_file(part):
    return 'site/pali/%s/search/%s.json' % tuple(part.split('/')) if edition_of(part) else pages_dir(part) + '/search.json'


def part_files(root, pitaka):
    """Các tệp con của chỉ mục đã chia: [đường dẫn tương đối]; chưa chia thì rỗng."""
    path = os.path.join(root, index_file(pitaka))
    if not os.path.exists(path):
        return []
    data = json.loads(read(path))
    return [os.path.join(os.path.dirname(index_file(pitaka)), n) for n in data.get('parts', [])]


def all_files(root, pitaka):
    """Mọi tệp của một chỉ mục: tệp chính, rồi các tệp con nếu đã chia."""
    return [index_file(pitaka)] + part_files(root, pitaka)


def stale_parts(root, pitaka):
    """Tệp con cũ nằm cạnh chỉ mục mà tệp chính không còn liệt kê."""
    base = os.path.join(root, index_file(pitaka))[:-5]
    keep = {os.path.join(root, f) for f in part_files(root, pitaka)}
    return sorted(f for f in glob.glob(base + '-[0-9]*.json') if re.fullmatch(re.escape(base) + r'-\d+\.json', f) and f not in keep)


# Sách Tiểu Bộ ở Mahāsaṅgīti: mã bài bắt đầu bằng tên sách (ja547, tha-ap12, dhp1-20), khác mã BJT (kn-ja-…); cùng danh sách MS_KN_BOOKS ở pali_build_pages.py
MS_AP = re.compile(r'(?:ds|vb|dt|pp|kv|ya|patthana)(?=\d)')      # Tạng Thắng Pháp Mahāsaṅgīti (ds1.1, patthana24.3); mã BJT là ap-…
MS_KN = re.compile(r'(?:kp|dhp|ud|iti|snp|vv|pv|thag|thig|tha-ap|thi-ap|bv|cp|ja|mnd|cnd|ps|ne|pe|mil)(?=\d)')


def nikaya_of(page_id):
    if MS_AP.match(page_id):
        return 'ap'
    if page_id.startswith('pli-tv-'):      # Tạng Luật Mahāsaṅgīti
        return 'vp'
    return 'kn' if MS_KN.match(page_id) else re.match('[a-z]*', page_id).group()


def stray_pages(root):
    """Trang Pāli không thuộc bộ nào trong NIKAYAS: không có chỉ mục nào nhận nên người đọc sẽ không tìm thấy."""
    out = []
    for edition in EDITIONS:
        for pitaka in ('sutta', 'vinaya', 'abhidhamma'):
            folder = os.path.join(root, 'site/pali/%s/%s' % (edition, pitaka))
            names = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
            out += ['%s/%s' % (edition, n[:-5]) for n in names if n.endswith('.html') and nikaya_of(n) not in NIKAYAS]
    return out


def read_page(root, text_id, pitaka):
    parser = Rows(edition_of(pitaka))
    parser.feed(read(os.path.join(root, pages_dir(pitaka), text_id.split('/')[-1] + '.html')))
    return parser


def page_rows(root, text_id, pitaka='vinaya'):
    return read_page(root, text_id, pitaka).rows


def page_texts(root, text_id, pitaka):
    """[(mã bài, các hàng)] của một trang; trang Pāli có thể chứa vài bài ngắn."""
    page = read_page(root, text_id, pitaka)
    starts = [('%s#%s' % (text_id, anchor), at) for anchor, at in page.parts]
    if not starts or starts[0][1]:      # trang của một phẩm (Tương Ưng) có neo ngay từ bài đầu; trang khác thì bài đầu mang mã trang
        starts.insert(0, (text_id, 0))
    return [(i, page.rows[at:end]) for (i, at), end in zip(starts, [at for _, at in starts[1:]] + [None])]


def page_ids(root, pitaka='vinaya'):
    """Mã các trang bài đang có, theo thứ tự sách; trang chưa có trong cây thư mục đứng cuối."""
    folder = os.path.join(root, pages_dir(pitaka))
    if not os.path.isdir(folder):
        return []
    edition = edition_of(pitaka)
    have = {n[:-5] for n in os.listdir(folder) if n.endswith('.html') and n != 'index.html' and (not edition or nikaya_of(n) == pitaka.split('/')[1])}
    order = []

    def walk(nodes):
        for node in nodes:
            if node.get('i') in have and node['i'] not in order:
                order.append(node['i'])
            walk(node.get('c', []))
    walk(json.loads(read(os.path.join(root, 'site/pali/%s/tree.json' % edition if edition else 'site/assets/tree.json'))))
    mark = edition + '/' if edition else ''
    return [mark + i for i in order + sorted(have - set(order))]


def build(root, pitaka='vinaya'):
    return {i: rows for page in page_ids(root, pitaka) for i, rows in page_texts(root, page, pitaka)}


def dump(texts):
    """Mỗi bài một dòng để diff và gộp nhánh dễ đọc."""
    lines = ['%s:%s' % (json.dumps(i), json.dumps(rows, ensure_ascii=False, separators=(',', ':'))) for i, rows in texts.items()]
    return '{"v":%d,"texts":{\n%s\n}}\n' % (VERSION, ',\n'.join(lines))


def split(texts, size):
    """Chia các bài, giữ thứ tự, thành các nhóm liền nhau cỡ đều nhau, mỗi nhóm không quá PART_BYTES nếu có thể (một bài không bị cắt đôi)."""
    count = max(2, math.ceil(size / PART_BYTES))
    target, groups, used = size / count, [{}], 0
    for text_id, rows in texts.items():
        line = len(dump({text_id: rows}).encode('utf-8'))
        if groups[-1] and used + line / 2 > target and len(groups) < count:
            groups.append({})
            used = 0
        groups[-1][text_id] = rows
        used += line
    return groups


def write_file(root, name, text):
    path = os.path.join(root, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def write(root):
    """Ghi chỉ mục của mọi phần đã có trang và tệp kê; trả về {khoá phần: các bài}."""
    out, sizes = {}, {}
    for pitaka in PARTS:
        texts, path = build(root, pitaka), os.path.join(root, index_file(pitaka))
        old = [os.path.join(root, f) for f in part_files(root, pitaka)] + stale_parts(root, pitaka)
        whole = dump(texts) if texts else ''
        size = len(whole.encode('utf-8'))
        if size > SPLIT_BYTES:
            groups = split(texts, size)
            names = ['%s-%d.json' % (os.path.basename(path)[:-5], k) for k, _ in enumerate(groups, 1)]
            for name, group in zip(names, groups):
                write_file(root, os.path.join(os.path.dirname(index_file(pitaka)), name), dump(group))
            write_file(root, index_file(pitaka), json.dumps({'v': VERSION, 'parts': names}) + '\n')
        elif texts:
            write_file(root, index_file(pitaka), whole)
        elif os.path.exists(path):
            os.remove(path)
        for f in old:
            if os.path.exists(f) and (not texts or os.path.relpath(f, root) not in all_files(root, pitaka)):
                os.remove(f)
        if not texts:
            continue
        out[pitaka], sizes[pitaka] = texts, megabytes(root, pitaka)
    with open(os.path.join(root, MANIFEST), 'w', encoding='utf-8') as f:
        json.dump({'v': VERSION, 'mb': sizes}, f)
        f.write('\n')
    return out


def megabytes(root, pitaka):
    # Một số lẻ là đủ cho câu "khoảng 0,4 MB"; các bản zlib nén hơi khác nhau nên phép kiểm cho lệch 0,1. Chỉ mục đã chia thì cộng các tệp con (người đọc tải đủ cả).
    total = 0
    for name in all_files(root, pitaka):
        with open(os.path.join(root, name), 'rb') as f:
            total += len(gzip.compress(f.read(), 9))
    return max(0.1, round(total / 1e6, 1))


def load_file(path):
    data = json.loads(read(path))
    if data['v'] != VERSION:
        raise SystemExit('chỉ mục tìm kiếm: phiên bản lạ')
    return data['texts']


def load(root, pitaka='vinaya'):
    path = os.path.join(root, index_file(pitaka))
    if not os.path.exists(path):
        return {}
    data = json.loads(read(path))
    if data['v'] != VERSION:
        raise SystemExit('chỉ mục tìm kiếm: phiên bản lạ')
    if 'parts' in data:
        return {i: rows for name in part_files(root, pitaka) for i, rows in load_file(os.path.join(root, name)).items()}
    return data['texts']


def check_files(root):
    """Trả về (lỗi, nhắc) về dung lượng từng tệp và tệp kê."""
    errors, notes, mb = [], [], json.loads(read(os.path.join(root, MANIFEST)))['mb']
    have = [p for p in PARTS if os.path.exists(os.path.join(root, index_file(p)))]
    if list(mb) != have:
        errors.append('tệp kê ghi %s, chỉ mục đang có %s' % (list(mb), have))
    if stray_pages(root):
        errors.append('trang Pāli không thuộc bộ nào trong NIKAYAS: ' + ', '.join(stray_pages(root)[:5]))
    for pitaka in have:
        if stale_parts(root, pitaka):
            errors.append('tệp con của chỉ mục %s không còn trong tệp chính: %s' % (pitaka, ', '.join(os.path.basename(f) for f in stale_parts(root, pitaka))))
        lost = [n for n in all_files(root, pitaka) if not os.path.exists(os.path.join(root, n))]
        errors += ['thiếu tệp con %s của chỉ mục %s' % (n, pitaka) for n in lost]
        for name in all_files(root, pitaka):
            if name in lost:
                continue
            size = os.path.getsize(os.path.join(root, name))
            if size > MAX_BYTES:
                errors.append('%s quá 5 MiB, phải chia nhỏ hơn' % name)
            elif size > WARN_BYTES:
                notes.append('%s quá 4 MiB, nên chia nhỏ hơn' % name)
        if pitaka in mb and not lost and abs(mb[pitaka] - megabytes(root, pitaka)) > 0.11:
            notes.append('dung lượng ghi trên nút của %s đã cũ' % pitaka)
    return errors, notes


def compare(root):
    """So mọi phần. Trả về (sai, thiếu). Sai: chỉ mục có chữ mà trang không có, phải chặn. Thiếu: trang có chữ mới mà chỉ mục chưa có."""
    fresh, index, wrong, missing = {}, {}, [], []
    for pitaka in PARTS:
        fresh.update(build(root, pitaka))
        index.update(load(root, pitaka))
    for text_id, rows in index.items():
        extra = {tuple(r) for r in rows} - {tuple(r) for r in fresh.get(text_id, [])}
        if text_id not in fresh or extra:
            wrong.append((text_id, sorted(extra)))
    for text_id, rows in fresh.items():
        lost = {tuple(r) for r in rows} - {tuple(r) for r in index.get(text_id, [])}
        if text_id not in index or lost:
            missing.append((text_id, sorted(lost)))
    return wrong, missing


def main():
    if '--check' not in sys.argv[1:]:
        for pitaka, texts in write(ROOT).items():
            print('Chỉ mục tìm kiếm %s: %d bài, %d đoạn' % (pitaka, len(texts), sum(map(len, texts.values()))))
        return 0
    wrong, missing = compare(ROOT)
    hint = 'Chạy: python3 -I tools/search_index.py'
    errors, notes = check_files(ROOT)
    for text in notes:
        print('::warning::' + text)
    for text in errors:
        print('::error::%s. %s' % (text, hint))
    if missing:
        # Chưa đủ thì chỉ nhắc, để PR dựng trang của làn khác không bị vướng.
        print('::warning::Chỉ mục tìm kiếm chưa có chữ mới của %d bài (%s). %s' % (len(missing), ', '.join(m[0] for m in missing[:5]), hint))
    if wrong:
        print('::error::Chỉ mục tìm kiếm có chữ không còn trên trang ở %d bài (%s). %s' % (len(wrong), ', '.join(w[0] for w in wrong[:5]), hint))
    if wrong or errors:
        return 1
    print('ĐẠT: mọi đoạn trong chỉ mục đều có trên trang')
    return 0


if __name__ == '__main__':
    sys.exit(main())
