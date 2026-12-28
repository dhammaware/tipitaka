# Tên bài, tầng mục và thứ tự của Tạng Luật tập 4 đến 9 (Đại Phẩm, Tiểu Phẩm, Tập Yếu) cho trang đọc và cây thư mục.
# Mọi tên lấy từ sách: tên chương, phần, phẩm có sẵn trong dữ liệu. Bài sách không đặt tên (chỉ có câu kết tụng phẩm) thì ghi "Phần N", kèm tên trong câu kết nếu có.
# Chỉ bỏ số chú thích [n] và dấu hai chấm cuối tên, không đổi chữ; lời dịch trên trang vẫn nguyên văn.
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VINAYA = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya')
WORKS = {4: 'Đại Phẩm, tập I', 5: 'Đại Phẩm, tập II', 6: 'Tiểu Phẩm, tập I', 7: 'Tiểu Phẩm, tập II', 8: 'Tập Yếu, tập I', 9: 'Tập Yếu, tập II'}
PREFIX = {4: 'mv', 5: 'mv', 6: 'cv', 7: 'cv', 8: 'pv', 9: 'pv'}
FRONT = {'%s-front-v%d' % (p, v): 'Tập %d: mục lục, lời giới thiệu, chữ viết tắt' % v for v, p in PREFIX.items()}
APPENDIX = {'%s-appendix-v%d' % (p, v): 'Tập %d: phần phụ chú' % v for v, p in PREFIX.items()}
# Phần đầu sách và phần phụ chú: bản Việt, không có Pāli đi kèm
VIETNAMESE_ONLY = {**FRONT, **APPENDIX}
NAMES = ('Upāli', 'Campā', 'Kosambi', 'Luật')      # chữ giữ hoa trong các tên in hoa cả dòng; dịch giả viết "hành xử Luật"
ORDINALS = ('nhất', 'nhì', 'ba', 'tư', 'năm', 'sáu', 'bảy', 'tám', 'chín', 'mười')


def is_volume_text(text_id):
    return bool(re.match(r'(mv|cv|pv)-', text_id))


def clean(title):
    return re.sub(r'\[\d+\]', '', title).strip().rstrip(':').strip()


def closing_name(text):
    """Tên trong câu kết: 'Dứt tụng phẩm ‘Phần Thừa Kế’ là thứ chín.' -> 'Tụng phẩm ‘Phần Thừa Kế’'."""
    name = re.sub(r'^Dứt ', '', text.strip()).rstrip('.')
    name = re.sub(r' là (phần )?thứ [a-zà-ỹ]+$', '', name)
    return name[:1].upper() + name[1:]


def outline(d):
    """(các tầng mục bên trên, tên bài) của một bài tập 4 đến 9."""
    if d['id'] in VIETNAMESE_ONLY:
        return [], VIETNAMESE_ONLY[d['id']]
    chapter = clean(d['chapter_vi'])
    if d.get('vagga_title_vi'):
        name = clean(d['vagga_title_vi'])
        if d.get('closing_title_vi'):
            name += ' ' + closing_name(d['closing_title_vi'])
        return [chapter, clean(d['part_title_vi']), clean(d['section_title_vi'])], name
    if d.get('section_title_vi'):
        return [chapter, clean(d['part_title_vi'])], clean(d['section_title_vi'])
    if d.get('part_title_vi'):
        return [chapter], clean(d['part_title_vi'])
    if d.get('part_no') is None:
        return [], chapter
    if d['part_no'] == 0:
        return [chapter], 'Phần mở đầu'
    first = next((u['vi'] for u in d['units'] if u['kind'] == 'center'), '')
    name = 'Phần %d' % d['part_no']
    if d.get('closing_title_vi'):
        closing = closing_name(d['closing_title_vi'])
        ordinal = re.fullmatch('Tụng phẩm thứ (.+)', closing)
        if ordinal and ordinal.group(1) != ORDINALS[d['part_no'] - 1]:      # bài gồm hơn một tụng phẩm (Tiểu Phẩm, chương V)
            closing = 'đến hết tụng phẩm thứ ' + ordinal.group(1)
        name += ': ' + closing
    elif re.match('TỤNG PHẨM', first):
        name += ': ' + sentence(clean(first))
    return [chapter], name


def sentence(title):
    """Hạ chữ in hoa cả từ xuống chữ thường, giữ hoa chữ đầu câu và tên riêng; bỏ số thứ tự ở đầu."""
    text = re.sub(r'^(?:[IVX]+\.\s+|\d+\.?\s+)+', '', title)
    text = ' '.join(w.lower() if len(re.sub(r'\W', '', w)) > 1 and w == w.upper() or w == w.upper() and re.fullmatch(r'\W*[À-ỸA-Z]\W*', w) else w for w in text.split())
    for name in NAMES:
        text = re.sub(r'\b%s\b' % name.lower(), name, text)
    return re.sub(r'\w', lambda m: m.group(0).upper(), text, count=1)


def heading(d):
    """(dòng nhỏ trên tên bài, tên bài, tên trang) cho đầu trang đọc."""
    path, name = outline(d)
    title = sentence(name) or name
    kick = ' › '.join(path)
    above = list(dict.fromkeys(sentence(p) for p in reversed(path) if p in (path[0], path[-1])))
    return kick, title, ' · '.join([title] + above)


def ordered_ids():
    """Thứ tự theo sách, dựng từ dữ liệu: phần đầu sách, các bài, phần phụ chú. Kết quả ghi sẵn ở vinaya-order.json."""
    texts = []
    for name in os.listdir(VINAYA):
        if is_volume_text(name):
            with open(os.path.join(VINAYA, name), encoding='utf-8') as f:
                texts.append(json.load(f))

    def key(d):
        i = d['id']
        place = 0 if i in FRONT else 2 if i in APPENDIX else 1
        return d['translation']['volume'], place, d['translation']['pdf_pages'] if place == 1 else [], [int(n) for n in re.findall(r'\d+', i)]
    return [d['id'] for d in sorted(texts, key=key)]


def build_tree(ids, docs):
    """Các nút tập 4 đến 9 của cây thư mục: tập › chương › phần › mục › bài."""
    out = []
    for volume, work in WORKS.items():
        top = {'t': work, 'c': []}
        for i in ids:
            if not is_volume_text(i) or docs[i]['translation']['volume'] != volume:
                continue
            path, name = outline(docs[i])
            node = top
            for title in path:
                if not node['c'] or node['c'][-1]['t'] != title or 'i' in node['c'][-1]:
                    node['c'].append({'t': title, 'c': []})
                node = node['c'][-1]
            node['c'].append({'i': i, 't': name})
        out.append(top)
    return out
