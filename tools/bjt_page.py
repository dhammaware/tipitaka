# Đưa chữ BJT vào trang đọc đã ghép (cổng P3). tamtang_build_page.py gọi khi bài có trong danh sách trắng data/bjt/PUBLISH.txt.
# Không đổi chữ nào: chỉ chia chữ của từng mục BJT vào các hàng theo tệp xếp đã rà; lệch là dừng.
import html, json, os, re

E = html.escape

REVIEWED = 'đã duyệt'      # giá trị review.status của tệp xếp khi người đọc đã rà xong từng hàng
# Dòng ghi nguồn cuối trang, bản Việt và bản Anh (câu chữ Sư chốt 24/12/2026): chữ thuần, không liên kết ra ngoài.
# Tên kho, mã commit, ngày lấy nằm ở data/bjt/LICENSE-NOTE.md và MANIFEST.json.
CREDIT = ('Pāli: Buddha Jayanti Tripitaka (Path Nirvana Foundation · tipitaka.lk, pitaka.lk · CC BY-ND 4.0). Chuyển tự từ chữ Sinhala, không sửa lời kinh.',
          'Pāli: Buddha Jayanti Tripitaka (Path Nirvana Foundation · tipitaka.lk, pitaka.lk · CC BY-ND 4.0). Transliterated from Sinhala script, text unchanged.')

# Lời giải thích ở đầu bài
TIP = (
    'Bên trái là chữ Pāli của ấn bản Buddha Jayanti (BJT, Tích Lan), chuyển tự từ chữ Sinhala sang La-tinh, không sửa chữ. '
    'Bên phải là bản dịch tiếng Việt của Tỳ khưu Indacanda. Chữ Pāli được máy xếp theo từng đoạn của bản dịch rồi rà lại từng hàng; '
    'chỉ để đối chiếu, lời dịch giữ nguyên văn.'
)

# Lời giải thích cho bài mà việc xếp hàng còn chờ duyệt (Tạng Luật tập 4 trở đi)
TIP_PENDING = (
    'Bên trái là chữ Pāli của ấn bản Buddha Jayanti (BJT, Tích Lan), chuyển tự từ chữ Sinhala sang La-tinh, không sửa chữ. '
    'Bên phải là bản dịch tiếng Việt của Tỳ khưu Indacanda, giữ nguyên văn. Chữ Pāli được máy xếp theo từng đoạn của bản dịch; '
    'mới rà lại các hàng có nghi vấn và một số hàng mẫu, chưa đọc lại hết từng hàng, nên việc xếp hàng còn chờ duyệt. '
    'Hàng cần xem kỹ hơn có dòng “Chờ duyệt” kèm lý do. Chữ Pāli ở đây chỉ để đối chiếu.'
)

# Tập 4 trở đi (Đại Phẩm, Tiểu Phẩm, Tập Yếu): tệp xếp trỏ thẳng vào data/pali/bjt/, khuôn ở đầu bjt_align_volumes.py.
VOLUME_ID = re.compile(r'(mv|cv|pv)-\d')
PENDING = 'chờ duyệt'
# Cờ trong tệp xếp -> lời ghi tại hàng cho người đọc; cờ lạ thì dừng, không bỏ qua lặng lẽ
FLAG_NOTES = (
    ('không có phần Pāli', 'chưa thấy phần Pāli tương ứng trong bản BJT'),
    ('máy nghi lệch hàng', 'máy ngờ hai bên có thể lệch hàng'),
    ('chữ hai bên ít khớp', 'máy thấy chữ hai bên ít khớp nhau'),
    ('độ dài lệch', 'hai bên dài ngắn khác nhau nhiều'),
    ('số đoạn: ', 'số đoạn in ở hai bản không giống nhau'),
    ('gộp ', 'đoạn này ứng với nhiều đoạn có số của bản BJT'),
    ('BJT viết liền', 'bản BJT viết liền một chữ thuộc hàng sau'),
    ('xếp tay', 'chỗ chia chữ Pāli đã chỉnh lại sau bước máy xếp'),
)


def is_volume_text(text_id):
    return bool(VOLUME_ID.match(text_id))


def flag_note(flags):
    """Lời ghi tại một hàng còn cờ."""
    out = []
    for flag in flags:
        if not any(flag.startswith(key) for key, _ in FLAG_NOTES):
            raise SystemExit('BJT: cờ chưa có lời ghi cho người đọc: ' + flag)
    for key, note in FLAG_NOTES:
        if any(flag.startswith(key) for flag in flags):
            out.append(note)
    return 'Chờ duyệt: %s.' % '; '.join(out)


def read_align(root, text_id):
    with open(os.path.join(root, 'data/bjt/align/%s.json' % text_id), encoding='utf-8') as f:
        return json.load(f)


def pending_notes(root, text_id):
    """None nếu việc xếp hàng đã duyệt; còn chờ duyệt thì {số hàng: lời ghi} của các hàng có cờ."""
    review = read_align(root, text_id)['review']
    if review['status'] == REVIEWED:
        return None
    return {int(key[1:]): flag_note(flags) for key, flags in review['flags'].items()}


def published(root):
    """Tập mã bài được phép đưa chữ BJT ra site/. Thiếu tệp hoặc dòng lạ thì dừng, không ngầm cho phép."""
    path = os.path.join(root, 'data/bjt/PUBLISH.txt')
    if not os.path.exists(path):
        raise SystemExit('BJT: thiếu danh sách trắng data/bjt/PUBLISH.txt')
    ids = set()
    with open(path, encoding='utf-8') as f:
        for line in f:
            text_id = line.split('#')[0].strip()
            if not text_id:
                continue
            if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', text_id):
                raise SystemExit('BJT: dòng không phải mã bài trong PUBLISH.txt: ' + text_id)
            ids.add(text_id)
    return ids


def line_ends(latin):
    """Số chữ tính tới cuối từng dòng (trừ dòng cuối); nguồn ngắt dòng ở kệ bằng \\n."""
    out, n = [], 0
    for line in latin.split('\n')[:-1]:
        n += len(line.split())
        out.append(n)
    return out


def verse(chunk, ends):
    """Chữ của một đoạn; có chỗ ngắt dòng thì mỗi dòng kệ một hàng, giữ dấu cách để chép ra không dính chữ."""
    cuts = [x for x in ends if 0 < x < len(chunk)]
    if not cuts:
        return E(' '.join(chunk))
    marks = [0] + cuts + [len(chunk)]
    return ' '.join('<span class="vl">%s</span>' % E(' '.join(chunk[a:b])) for a, b in zip(marks, marks[1:]))


def load_volume_text(a, text_id, n_units):
    """{số hàng: HTML chữ BJT} của một bài tập 4 trở đi. Bài chờ duyệt vẫn dựng được (Sư cho 26/12/2026), trang phải ghi rõ là chờ duyệt."""
    import bjt_align_volumes as volumes      # nhập ở đây để bài tập 1 đến 3 không phải nạp thêm
    if a.get('review', {}).get('status') not in (REVIEWED, PENDING):
        raise SystemExit('BJT: tệp xếp không ghi trạng thái duyệt, không đưa ra trang: ' + text_id)
    if a['source_commit'] != volumes.read_json(os.path.join(volumes.ROOT, 'data/pali/bjt/MANIFEST.json'))['commit']:
        raise SystemExit('BJT: mã commit của tệp xếp và nguồn không khớp, chạy bjt_align_volumes.py refresh: ' + text_id)
    source = volumes.latin_blocks(volumes.file_of(a))
    cells, last = {}, None
    for n in range(1, n_units + 1):
        parts = []
        for block, start, count, short_hash in a['rows'].get('k%d' % n, []):
            latin = source[block][1] if 0 <= block < len(source) and source[block][0] == short_hash else None
            if latin is None or last not in (None, (block, start)) and not (start == 0 and last[0] < block):
                raise SystemExit('BJT: hàng k%d không khớp mục nguồn %d: %s' % (n, block, text_id))
            words = latin.split()
            if last and last[0] != block and (last[1] != len(source[last[0]][1].split()) or any(source[b][1] for b in range(last[0] + 1, block))):
                raise SystemExit('BJT: còn chữ chưa xếp trước hàng k%d: %s' % (n, text_id))
            if count < 1 or start + count > len(words):
                raise SystemExit('BJT: hàng k%d lấy quá số chữ của mục %d: %s' % (n, block, text_id))
            parts.append('<span class="bjt-part">%s</span>' % verse(words[start:start + count], [x - start for x in line_ends(latin)]))
            last = (block, start + count)
        if parts:
            cells[n] = ' '.join(parts)
    if set(a['rows']) - {'k%d' % n for n in cells}:
        raise SystemExit('BJT: tệp xếp có hàng không có trong bản dịch: ' + text_id)
    return cells


def load(root, text_id, n_units):
    """Trả về ({số hàng: HTML chữ BJT}, lời ghi nguồn)."""
    # Kiểm lại ở đây để nơi gọi nào cũng không vượt được danh sách trắng.
    if text_id not in published(root):
        raise SystemExit('BJT: bài không có trong PUBLISH.txt, không đưa ra trang: ' + text_id)
    a = read_align(root, text_id)
    if is_volume_text(text_id):
        return load_volume_text(a, text_id, n_units), CREDIT[0]
    if a.get('review', {}).get('status') != REVIEWED:
        raise SystemExit('BJT: việc xếp hàng chưa được duyệt, không đưa ra trang: ' + text_id)
    d = json.load(open(os.path.join(root, a['bjt']), encoding='utf-8'))
    src = d['source']
    if src['commit'] != a['source_commit']:
        raise SystemExit('BJT: mã commit của tệp xếp và tệp bài không khớp; xin rà lại việc xếp hàng')
    blocks = d['blocks']
    words = [b['latin'].split() for b in blocks]
    breaks = [line_ends(b['latin']) for b in blocks]
    used = [0] * len(blocks)
    cells, last = {}, 0
    for n in range(1, n_units + 1):
        parts = []
        for i, count, h in a['rows'].get('k%d' % n, []):
            if i < last or not blocks[i]['content_hash'].startswith(h):
                raise SystemExit('BJT: hàng k%d không khớp mục nguồn %d' % (n, i))
            last = i
            chunk = words[i][used[i]:used[i] + count]
            if len(chunk) != count:
                raise SystemExit('BJT: hàng k%d lấy quá số chữ của mục %d' % (n, i))
            parts.append('<span class="bjt-part">%s</span>' % verse(chunk, [x - used[i] for x in breaks[i]]))
            used[i] += count
        if parts:
            cells[n] = ' '.join(parts)
    if used != [len(w) for w in words] or set(a['rows']) - {'k%d' % n for n in cells}:
        raise SystemExit('BJT: còn chữ hoặc hàng chưa được xếp')
    m = json.load(open(os.path.join(root, 'data/bjt/source/MANIFEST.json'), encoding='utf-8'))
    if m.get('source_commit') != src['commit']:
        raise SystemExit('BJT: MANIFEST và tệp bài không cùng commit nguồn')
    return cells, CREDIT[0]

