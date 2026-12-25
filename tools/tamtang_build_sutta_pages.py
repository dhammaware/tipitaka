# Dựng trang đọc và mục lục Tạng Kinh (/vi/sutta/) từ bản dịch Tiểu Bộ ở data/tamtangpaliviet/khuddaka/ (cột Việt, chưa ghép Pāli).
# Lời dịch, số kệ, nhãn [01] và chú thích giữ nguyên văn; chỉ tên bài viết hoa cả dòng ở nguồn được hạ xuống hoa đầu chữ,
# và bỏ các dòng hoa văn (*****, --ooOoo--). Pháp Cú theo phẩm; Phật Thuyết Như Vậy gộp mỗi phẩm một trang, Trưởng Lão Kệ và Trưởng Lão Ni Kệ
# gộp mỗi nhóm một trang, mỗi bài một neo (Sư chốt 23/12/2026).
# Chỉ sách có tên trong BOOKS mới lên trang; mở thêm sách là thêm một dòng ở đây, khi Sư duyệt.
# Chạy: python3 -I tools/tamtang_build_sutta_pages.py
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import search_index
import tamtang_build_vi_pages as vinaya

ROOT = vinaya.ROOT
DATA = os.path.join(ROOT, 'data/tamtangpaliviet/khuddaka')
OUT = os.path.join(ROOT, 'site/vi/sutta')
TREE = os.path.join(ROOT, 'site/assets/tree.json')
E = html.escape
NIKAYA = 'Tiểu Bộ'
# dpt: mã sách ở DhammaPāṭha (bản dịch của Hòa thượng Thích Minh Châu), chỉ ghi khi mọi bài của sách đều có trang ở đó
# unit: cách gọi một bài; merge: gộp các bài cùng phẩm (hoặc cùng nhóm) vào một trang; open: mở sẵn ở mục lục
BOOKS = {
    'khp': {'vi': 'Tiểu Tụng', 'pali': 'Khuddakapāṭha', 'unit': 'bài', 'dpt': 'kp'},
    'dhp': {'vi': 'Pháp Cú', 'pali': 'Dhammapada', 'unit': 'phẩm', 'open': True},
    'ud': {'vi': 'Phật Tự Thuyết', 'pali': 'Udāna', 'unit': 'bài'},
    'iti': {'vi': 'Phật Thuyết Như Vậy', 'pali': 'Itivuttaka', 'unit': 'bài', 'merge': True},
    'vv': {'vi': 'Chuyện Thiên Cung', 'pali': 'Vimānavatthu', 'unit': 'chuyện'},
    'pv': {'vi': 'Chuyện Ngạ Quỷ', 'pali': 'Petavatthu', 'unit': 'chuyện'},
    'thag': {'vi': 'Trưởng Lão Kệ', 'pali': 'Theragāthā', 'unit': 'bài', 'merge': True},
    'thig': {'vi': 'Trưởng Lão Ni Kệ', 'pali': 'Therīgāthā', 'unit': 'bài', 'merge': True},
}
ORNAMENT = re.compile(r'^(\*+|-+ooOoo-+)$')
LABEL = re.compile(r'^\[\d+\] ')                          # nhãn đầu kệ Pháp Cú: [01]
VERSE_NUMBER = re.compile(r'^\d+(?:\s?-\s?\d+)?\.')       # số kệ in liền lời dịch: "7." hoặc "204-205."
OTHER_ROWS = 9000     # trang có số kệ: neo kN là số kệ, các đoạn khác đánh từ đây
JUMP_FROM = 8         # từ chừng này kệ hoặc bài trở lên thì có dãy số "Tới kệ", "Tới bài"
JUMP_LONG = 60        # dãy dài hơn thế thì trên màn hình hẹp nằm trong khung cuộn, để lời kinh không bị đẩy xuống quá xa


def readable(caps):
    """Tên viết hoa cả dòng -> hoa đầu mỗi chữ; phần "thứ nhất, thứ nhì" viết thường. Không đổi chữ nào."""
    text = re.sub(r'[^\W\d_]+', lambda m: m.group(0)[0].upper() + m.group(0)[1:].lower(), caps)
    return re.sub(r'\bThứ (Nhất|Nhì|Ba|Tư|Năm|Sáu|Bảy|Tám|Chín|Mười)$', lambda m: m.group(0).lower(), text)


def strip_number(title):
    return re.sub(r'^(?:\d+\. ?)+', '', title)


def closing_name(line):
    """Tên bài lấy từ dòng cuối bài, bỏ phần đếm thứ tự và chữ "Kệ ngôn của"; dòng cuối vẫn có đủ trong phần đọc.
    'Chuyện Ngạ Quỷ Rắn là thứ mười hai.' -> 'Chuyện Ngạ Quỷ Rắn'; 'Kệ ngôn của trưởng lão Subhūti.' -> 'Trưởng lão Subhūti'"""
    name = re.sub(r' là thứ [^.]+$', '', line.rstrip('.'))
    name = re.sub(r'^Kệ ngôn của ', '', name)
    return name[0].upper() + name[1:]


def load_book(book):
    texts = []
    for name in os.listdir(DATA):
        m = re.fullmatch(r'kn-%s-([\d-]+)\.json' % book, name)
        if m:
            with open(os.path.join(DATA, name), encoding='utf-8') as f:
                texts.append((tuple(map(int, m.group(1).split('-'))), json.load(f)))
    return [make_text(book, path, doc) for path, doc in sorted(texts, key=lambda x: x[0])]


def make_text(book, path, doc):
    """Tách phần đầu bài (tên Tạng, tên sách, tên nhóm, tên phẩm, tên bài) khỏi các đoạn để đọc."""
    units, groups, lead, title_at = doc['units'], [], [], None
    for k, unit in enumerate(units):
        if unit['kind'] in ('heading', 'center') and unit['vi'] == doc['title_vi']:      # sáu bài Trưởng Lão Ni Kệ in số bài ở dòng canh giữa
            title_at = k
            break
        if unit['kind'] != 'heading':
            lead.append(unit)
        elif unit['vi'] not in ('TẠNG KINH - TIỂU BỘ', BOOKS[book]['vi'].upper()):
            # sách có ghi tên nhóm trong dữ liệu: tiêu đề khác (KỆ NGÔN MỞ ĐẦU) là chữ để đọc, không phải tên nhóm
            if unit['vi'] == doc.get('group_title_vi', unit['vi']):
                groups.append(unit['vi'])
            else:
                lead.append(unit)
    if title_at is None:
        raise SystemExit('Không thấy tên bài ở đầu tệp: ' + doc['id'])
    rows = [u for u in lead + units[title_at + 1:] if not ORNAMENT.match(u['vi'])]
    name, number = readable(strip_number(doc['title_vi'])), ''.join('%d. ' % n for n in path)
    if doc.get('closing_title_vi'):       # đầu bài chỉ có số, tên bài nằm ở dòng cuối
        name = closing_name(doc['closing_title_vi'])
    if 'group_no' in doc:                 # số bài đếm suốt cả sách; nhóm lấy ở dữ liệu
        path, number = (doc['group_no'],) + path, '%d. ' % path[-1]
    return {'book': book, 'path': path, 'doc': doc, 'groups': groups, 'lead': len(lead), 'rows': rows, 'name': name,
            'number': number, 'no': doc.get('text_no', path[-1])}


def group_name(caps, number):
    """'PHẨM GIÁC NGỘ - THỨ NHẤT' -> '1. Phẩm Giác Ngộ'; tên đã có số hay chữ cái thứ tự thì giữ."""
    name = readable(caps)
    short = re.sub(r' - thứ \S+$', '', name)
    return '%d. %s' % (number, short) if short != name else name


def make_pages(book):
    """Các trang của một sách: mã trang, tên, nhánh cây phía trên, các bài trong trang."""
    pages, above = [], []
    for text in load_book(book):
        groups = [group_name(g, text['path'][0]) for g in text['groups']]
        if len(groups) == 1 and len(above) == 2 and re.match(r'\d+\. |Phẩm', groups[0]):
            above = [above[0], groups[0]]      # sang phẩm mới trong cùng nhóm
        elif groups:
            above = groups
        path = text['path']
        if BOOKS[book].get('merge'):
            page_id = 'kn-%s-%s' % (book, '-'.join(map(str, path[:-1])))
            if not pages or pages[-1]['id'] != page_id:
                pages.append({'id': page_id, 'book': book, 'name': above[-1], 'number': '', 'above': above[:-1], 'texts': []})
        else:
            pages.append({'id': text['doc']['id'], 'book': book, 'name': text['name'], 'number': '%d. ' % path[-1], 'above': list(above), 'texts': []})
        pages[-1]['texts'].append(text)
    return pages


def render_text(text, unit, prefix, quoted):
    """Chữ của một đoạn, từng dòng kệ một <span class="vl">; chữ nghiêng và số chú thích giữ như nguồn."""
    vi, at, italic = unit['vi'], 0, [False] * len(unit['vi'])
    for part in unit.get('italic') or []:
        i = vi.find(part, at)
        if i < 0:
            raise SystemExit('Không tìm thấy chữ nghiêng: %s, đoạn %d' % (text['doc']['id'], unit['n']))
        at = i + len(part)
        if not quoted:
            italic[i:at] = [True] * len(part)

    def piece(a, b):
        out = ''
        while a < b:
            c = a
            while c < b and italic[c] == italic[a]:
                c += 1
            out += ('<i>%s</i>' if italic[a] else '%s') % E(vi[a:c])
            a = c
        for n in unit.get('footnotes', []):
            out = out.replace('[%d]' % n, '<a class="fr" id="fr%s%d" href="#fn%s%d">[%d]</a>' % (prefix, n, prefix, n, n), 1)
        return out

    head, start, anchor = '', 0, '#k%s' % unit.get('verse_no')
    if 'verse_no' in unit:
        label, number = LABEL.match(vi), VERSE_NUMBER.match(vi)
        if label:
            start = label.end()
            head = '<a class="vno" href="%s">%s</a> ' % (anchor, vi[:start - 1])
        elif number:
            start = number.end()
            head = '<a class="vnn" href="%s">%s</a>' % (anchor, vi[:start])
    if not unit.get('lines') and 'verse_no' not in unit and not quoted:
        return piece(0, len(vi))
    if ' '.join(unit.get('lines') or [vi]) != vi:
        raise SystemExit('Dòng kệ không khớp: %s, đoạn %d' % (text['doc']['id'], unit['n']))
    spans, a = [], 0
    for line in unit.get('lines') or [vi]:
        spans.append((max(a, start), a + len(line)))
        a += len(line) + 1
    lines = ['<span class="vl">%s</span>' % piece(*s) for s in spans]
    if head and 'vnn' in head:      # số kệ nằm trong dòng đầu
        lines[0] = lines[0].replace('<span class="vl">', '<span class="vl">' + head, 1)
        head = ''
    return head + ' '.join(lines)


def is_quoted(unit):
    """Kệ nằm giữa bài văn xuôi: ở nguồn in nghiêng trọn đoạn."""
    if unit['kind'] not in ('body', 'verse') or 'verse_no' in unit:
        return False
    letters = len(re.findall(r'[^\W\d_]', unit['vi']))
    return letters > 20 and sum(len(re.findall(r'[^\W\d_]', p)) for p in unit.get('italic') or []) >= .9 * letters


def row_id(page, text, unit):
    if 'verse_no' in unit:
        return unit['verse_no']
    if 'group_no' in text['doc']:         # trang gộp có số kệ: đủ xa để không trùng số kệ nào
        return text['no'] * 10000 + unit['n']
    if BOOKS[page['book']].get('merge'):
        return text['no'] * 1000 + unit['n']
    if any('verse_no' in u for u in text['rows']):
        return OTHER_ROWS + unit['n']
    return unit['n']


def missing_note(gap):
    """Chỗ nguồn thiếu lời dịch: một dòng nhắc của trang, không phải lời dịch nên không có neo và không vào chỉ mục tìm."""
    return '<p class="gap ui">Kệ %d–%d: nguồn chưa có lời dịch.</p>' % (gap['from'], gap['to'])


def render_rows(page, text, prefix=''):
    out, gaps = [], {g['after_unit']: g for g in text['doc'].get('missing_verses', [])}
    for unit in text['rows']:
        quoted = is_quoted(unit)
        cls = {'heading': 'rw hd', 'center': 'rw ct'}.get(unit['kind'], 'rw')
        if quoted:
            cls += ' vq'
        elif LABEL.match(unit['vi']) and 'verse_no' in unit:
            cls += ' vs'
        # một đoạn gộp nhiều kệ: mỗi số kệ còn lại vẫn có neo
        extra = ''.join('<span id="k%d"></span>' % n for n in range(unit.get('verse_no', 0) + 1, unit.get('verse_to', 0) + 1))
        out.append('<div class="%s" id="k%d">%s<div class="vn" lang="vi">%s</div></div>' % (cls, row_id(page, text, unit), extra, render_text(text, unit, prefix, quoted)))
        if unit['n'] in gaps:
            out[-1] += missing_note(gaps[unit['n']])
    notes = ''.join('<p class="fn" id="fn%s%d"><a href="#fr%s%d">[%d]</a> <span lang="vi">%s</span></p>' % (
        prefix, f['n'], prefix, f['n'], f['n'], vinaya.italic_soft(f['vi'], f.get('italic'))) for f in text['doc']['footnotes'])
    return '\n'.join(out) + ('\n<section class="fns" aria-label="Chú thích">%s</section>' % notes if notes else '')


def jump_bar(page):
    """Dãy số tới từng bài (trang gộp nhiều bài) hoặc từng kệ trong trang."""
    if BOOKS[page['book']].get('merge') and (len(page['texts']) >= JUMP_FROM or not verse_range(page)):
        links = [('s%d' % t['no'], str(t['no'])) for t in page['texts']]
        word, tip = 'bài', 'Bấm một số để tới bài ấy trong trang. Số này là số thứ tự của bài trong cả sách, cũng là %s.' % (
            'số đứng trước tên bài' if 'group_no' in page['texts'][0]['doc'] else 'số trong ngoặc vuông ở đầu bài')
    else:
        links = [('k%d' % u['verse_no'], '%d–%d' % (u['verse_no'], u['verse_to']) if 'verse_to' in u else str(u['verse_no']))
                 for t in page['texts'] for u in t['rows'] if 'verse_no' in u]
        word, tip = 'kệ', 'Bấm một số để tới kệ ấy trong trang. Mỗi kệ có đường dẫn riêng: bấm số ở đầu kệ rồi chép địa chỉ trang.'
    if len(links) < JUMP_FROM:
        return ''
    return ('<nav class="vj%s ui" aria-label="Tới %s"><span class="vj-l">Tới %s</span>%s'
            '<button class="ibtn" type="button" aria-expanded="false" aria-controls="i-vj" aria-label="Về dãy số %s">i</button></nav>'
            '<div class="itip" id="i-vj" hidden>%s</div>') % (' vj-long' if len(links) > JUMP_LONG else '', word, word, ' '.join('<a href="#%s">%s</a>' % x for x in links), word, tip)


def page_label(page):
    """Tên trên nút chuyển bài: đủ số phẩm và số bài."""
    if BOOKS[page['book']].get('merge'):
        return ' · '.join(page['above'] + [page['name']])
    return page['texts'][0]['number'] + page['name']


def template():
    page = vinaya.template()
    for old, new in ((' · Tạng Luật · ', ' · Tạng Kinh · '), ('<a href="index.html">Tạng Luật</a>', '<a href="index.html">Tạng Kinh</a>')):
        if page.count(old) != 1:
            raise SystemExit('Mẫu trang đã đổi: ' + old)
        page = page.replace(old, new)
    return re.sub(r'<style>:root\{--hero:.*?</style>\n?', '', page)      # dòng ảnh nền cũ, không trang nào còn dùng


def dpt_line(page):
    # Phân biệt hai nơi (Sư dặn 23/12/2026): bài có ở DhammaPāṭha thì chỉ đường sang đó; bản ở trang này là bản lưu trữ tham khảo
    code = BOOKS[page['book']].get('dpt')
    if not code:
        return ''
    return ('<p class="src ui dpl">Bài này cũng có ở <a href="https://dhammaware.org/dpt/%s%d/">DhammaPāṭha</a>, theo bản dịch của Hòa thượng Thích Minh Châu.</p>\n'
            % (code, page['texts'][0]['path'][-1]))


def build_page(page, prev, following, shell):
    book, first = BOOKS[page['book']], page['texts'][0]['doc']['translation']
    if book.get('merge'):
        parts = []
        for t in page['texts']:
            number, rows = t['no'], render_rows(page, t, '%d-' % t['no'])
            if t['lead']:      # câu kính lễ và kệ ngôn mở đầu sách đứng trên tên bài, như ở nguồn
                *lead, rows = rows.split('\n', t['lead'])
                parts += lead
            parts.append('<section class="tx" aria-labelledby="s%d"><h2 id="s%d">%s</h2>\n%s</section>' % (
                number, number, E(t['number'] + t['name']), rows))
        body = '\n'.join(parts)
    else:
        body = render_rows(page, page['texts'][0])
    kick = ' · '.join([NIKAYA, book['vi']] + [strip_number(x) for x in page['above']])
    source = vinaya.source_line()
    pager = '<nav class="kpn ui" aria-label="Chuyển bài">%s%s</nav>' % (
        '<a href="%s.html">‹ %s</a>' % (prev['id'], E(page_label(prev))) if prev else '<span></span>',
        '<a href="%s.html">%s ›</a>' % (following['id'], E(page_label(following))) if following else '<span></span>')
    main = ('<main id="main"><article class="read vo kn"><p class="kick ui">%s</p><h1>%s</h1>'
            '<p class="src ui">Tập %s · bản lưu trữ tham khảo, chỉ có tiếng Việt <button class="ibtn" type="button" aria-expanded="false" aria-controls="i-vo" aria-label="Về trang này">i</button></p>'
            '<div class="itip" id="i-vo" hidden>Trang này lưu giữ bản dịch tiếng Việt của Tỳ khưu Indacanda để tham khảo, giữ nguyên văn. Phần chữ Pāli đối chiếu sẽ thêm sau. Phần rà soát bản dịch của Hòa thượng Thích Minh Châu nằm ở DhammaPāṭha, là một trang riêng.</div>\n'
            '%s%s\n%s\n<aside class="note srcn">%s</aside>%s</article></main>') % (E(kick), E(page['name']), first['volume'], dpt_line(page), jump_bar(page), body, source, pager)
    title = page['name'] + ' · ' + (page['above'][0] + ' · ' if book.get('merge') and page['above'] else '') + book['vi']
    return shell.replace('{{TITLE}}', E(title)).replace('{{MAIN}}', main)


def verse_range(page):
    verses = [n for t in page['texts'] for u in t['rows'] if 'verse_no' in u for n in (u['verse_no'], u.get('verse_to', u['verse_no']))]
    return (verses[0], verses[-1]) if verses else None


def verse_label(texts):
    """'kệ 4–6', 'kệ 809'; sách không đánh số kệ thì để trống."""
    span = verse_range({'texts': texts})
    return '' if not span else 'kệ %d–%d' % span if span[0] != span[1] else 'kệ %d' % span[0]


def book_count(book, pages):
    texts = [t for p in pages for t in p['texts']]
    if book == 'dhp':
        return '%d phẩm · %d kệ' % (len(pages), verse_range(pages[-1])[1])
    chapters = {t['path'][0] for t in texts if len(t['path']) > 1}
    lead = '%d %s · ' % (len(chapters), 'nhóm' if BOOKS[book].get('merge') else 'phẩm') if chapters else ''
    return lead + '%d %s' % (len(texts), BOOKS[book]['unit'])


def index_entries(page):
    """Các dòng của một trang ở mục lục: (liên kết, số, tên, ghi chú)."""
    if BOOKS[page['book']].get('merge'):
        return [('%s.html#s%d' % (page['id'], t['no']), t['path'][-1], t['name'], verse_label([t])) for t in page['texts']]
    return [(page['id'] + '.html', page['texts'][0]['path'][-1], page['name'], verse_label(page['texts']))]


def build_index(books, shell):
    cards = []
    for book, pages in books.items():
        parts, last = [], None
        for page in pages:
            # tên nhóm và tên phẩm đứng trên danh sách; nhóm chỉ ghi một lần
            above = page['above'] + ([page['name']] if BOOKS[book].get('merge') else [])
            if above != last:
                fresh = [k for k, name in enumerate(above) if not last or last[:k + 1] != above[:k + 1]]
                parts += ['<h3 class="bk-g%s">%s</h3>' % ('' if k == len(above) - 1 else ' bk-g0', E(above[k])) for k in fresh]
                parts.append([])
                last = above
            parts[-1] += ['<li value="%d"><a href="%s">%s</a>%s</li>' % (n, href, E(name), ' <span class="m">%s</span>' % note if note else '') for href, n, name, note in index_entries(page)]
        note = ('<p class="src ui dpl">Các bài trong sách này cũng có ở <a href="https://dhammaware.org/dpt/kn/">DhammaPāṭha</a>, theo bản dịch của Hòa thượng Thích Minh Châu.</p>'
                if BOOKS[book].get('dpt') else '')
        body = note + ''.join(x if isinstance(x, str) else '<ol class="bk-l">%s</ol>' % ''.join(x) for x in parts)
        cards.append('<details class="bk"%s><summary><span class="bk-n">%s</span> <span class="bk-p" lang="pi">%s</span> <span class="bk-c">%s</span></summary><div class="bk-b">%s</div></details>' % (
            ' open' if BOOKS[book].get('open') else '', E(BOOKS[book]['vi']), E(BOOKS[book]['pali']), book_count(book, pages), body))
    main = ('<main id="main"><article class="read vo kn toc"><h1><svg class="h1i" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.5C10 5 7 4.5 3 4.5v14c4 0 7 .5 9 2 2-1.5 5-2 9-2v-14c-4 0-7 .5-9 2zM12 6.5v14"/></svg>Tạng Kinh</h1>'
            '<p class="src ui">Bản lưu trữ tham khảo: bản dịch tiếng Việt của Tỳ khưu Indacanda, giữ nguyên văn <button class="ibtn" type="button" aria-expanded="false" aria-controls="i-toc" aria-label="Về mục lục này">i</button></p>'
            '<div class="itip" id="i-toc" hidden>Bấm tên sách để mở hoặc gập danh sách bài. Tên bài theo bản dịch; ở nguồn viết hoa cả dòng, ở đây chỉ viết hoa đầu chữ. Các sách khác sẽ thêm dần. Phần rà soát bản dịch của Hòa thượng Thích Minh Châu nằm ở DhammaPāṭha, là một trang riêng.</div>'
            '<h2 class="vgrp">%s</h2><p class="vwork" lang="pi">Khuddakanikāya</p>%s</article></main>') % (NIKAYA, ''.join(cards))
    return shell.replace('{{TITLE}} · Tạng Kinh', 'Mục lục Tạng Kinh').replace('{{MAIN}}', main)


def short_code(text):
    """Tên tắt cho ô Tìm bài, theo cách đánh số quen dùng: dhp1-20 (số kệ), iti3, thag12 (số bài), ud1.4 (phẩm và bài)."""
    book, path = text['book'], text['path']
    if book == 'dhp':
        return 'dhp%d-%d' % verse_range({'texts': [text]})
    if BOOKS[book].get('merge'):
        return '%s%d' % (book, text['no'])
    return book + '.'.join(map(str, path))


def build_tree(books):
    """Nhánh Tạng Kinh của cây thư mục. Bài nằm trong trang gộp không có mã riêng: p là mã trang, s là neo."""
    top = []
    for book, pages in books.items():
        node = {'t': BOOKS[book]['vi'], 'c': []}
        top.append(node)
        for page in pages:
            into = node['c']
            for name in page['above']:
                if not into or into[-1]['t'] != name:
                    into.append({'t': name, 'c': []})
                into = into[-1]['c']
            leaf = {'i': page['id'], 't': page['number'] + page['name']}
            if BOOKS[book].get('merge'):
                leaf['c'] = [{'p': page['id'], 's': 's%d' % t['no'], 't': '%d. %s' % (t['path'][-1], t['name']), 'a': short_code(t)} for t in page['texts']]
            else:
                leaf['a'] = short_code(page['texts'][0])
            into.append(leaf)
    return {'t': 'Tạng Kinh', 'k': 'sutta', 'c': [{'t': NIKAYA, 'c': top}]}


def all_books():
    return {book: make_pages(book) for book in BOOKS}


def write_tree(books):
    with open(TREE, encoding='utf-8') as f:
        tree = [n for n in json.load(f) if n.get('k') != 'sutta']
    tree.insert(1, build_tree(books))
    with open(TREE, 'w', encoding='utf-8') as f:
        json.dump(tree, f, ensure_ascii=False, separators=(',', ':'))


def main():
    books, shell = all_books(), template()
    pages = [p for group in books.values() for p in group]
    os.makedirs(OUT, exist_ok=True)
    for k, page in enumerate(pages):
        with open(os.path.join(OUT, page['id'] + '.html'), 'w', encoding='utf-8') as f:
            f.write(build_page(page, pages[k - 1] if k else None, pages[k + 1] if k + 1 < len(pages) else None, shell))
    with open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(build_index(books, shell))
    write_tree(books)
    search_index.write(ROOT)      # trang đổi thì chỉ mục tìm kiếm đổi theo
    print('đã dựng %d trang Tạng Kinh và trang mục lục' % len(pages))


if __name__ == '__main__':
    main()
