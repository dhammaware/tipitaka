# Danh sách bổ sung các chỗ lỗi kỹ thuật đã sửa ở Tiểu Bộ, để gửi Tỳ khưu Indacanda. Dựng từ translation.fixes, không gõ tay.
# Bảng đã gửi (mục reported của tech-fixes-khuddaka.json) giữ nguyên, không dựng lại; danh sách bổ sung chỉ có chỗ mới, đánh số nối tiếp.
# Dùng: python3 -I tools/tamtang_khuddaka_report.py write | check | docx <đường dẫn>
import hashlib
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_khuddaka as K
import tamtang_source_errors as E

with open(os.path.join(K.DATA, 'tech-fixes-khuddaka.json'), encoding='utf-8') as source_file:
    LISTS = json.load(source_file)
REPORTED = LISTS['reported']
# Báo cáo gửi ngài là thư riêng, không nằm trong kho: lưu ở kho docs. Dựng và kiểm ở thư mục cục bộ này (mặc định reports-local/, đã bỏ qua trong git).
REPORT_DIR = os.environ.get('TIPITAKA_REPORT_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports-local')
OUT = os.path.join(REPORT_DIR, 'BAO-CAO-INDACANDA-TIEU-BO-DOT-%d.md' % (len(REPORTED) + 1))      # đợt kế, chỉ có tệp khi có chỗ mới
SENT = {tuple(item) for batch in REPORTED for item in batch['items']}
FIRST = 1 + sum(len(batch['items']) for batch in REPORTED)
TITLE = 'Danh sách bổ sung lỗi kỹ thuật Tiểu Bộ, từ số %d' % FIRST


def intro():
    text = ('Nối tiếp bảng đã gửi ngài ngày %s. Danh sách này chỉ có các chỗ mới. Tệp gốc tải từ tamtangpaliviet.net giữ nguyên từng byte. '
            'Ngoài các chỗ này, lời dịch giữ nguyên. ' % '/'.join(reversed(REPORTED[-1]['date'].split('-'))))
    known = {book for batch in REPORTED for book in batch['code_books']}
    books = [K.BOOKS[b]['work'].split(' (')[0] for b in K.BOOKS if b not in known and has_wrong_code(b)]
    if books:
        text += 'Chữ Đ gõ bằng mã khác (Ð) đã được đổi về đúng mã ở: %s. ' % ', '.join(books)
    return text + ('Chữ đậm màu đỏ ở cột Trước là chỗ có lỗi; chữ đậm ở cột Sau là chỗ đã sửa. '
                   'Cột Pāli chép đoạn tương ứng ở ấn bản BJT (tipitaka.lk), số trang theo ấn bản ấy; dấu — là chỗ không cần đối chiếu Pāli. '
                   'Chúng con chưa đối chiếu các chỗ này với bản PDF.')


def has_wrong_code(book):
    for rel in K.BOOKS[book]['files']:
        if '\u00d0' in html.unescape(K.base.decode(os.path.join(K.RAW, rel))[0]):
            return True
    return False


HEAD = ['Số', 'Sách và bài', 'Trang gốc', 'Loại lỗi', 'Trước', 'Sau', 'Bản Pāli gốc (BJT)', 'Ghi chú']


def rows():
    late = {(f['id'], f['find']) for f in LISTS['fixes'] if f.get('late')}
    second = {(f['id'], f['find']) for f in LISTS['fixes'] if f.get('round') == 2}
    out, last = [], []          # last: chỗ tìm ra ở lần quét lại cả tám sách, xếp cuối danh sách
    for book, spec in K.BOOKS.items():
        for gap in LISTS['gaps']:           # chỗ nguồn thiếu lời dịch: báo ngài, không phải chỗ đã sửa
            doc = next((d for d in K.build_book(book)[0] if d['id'] == gap['id']), None)
            if doc and (gap['id'], 'missing', gap['from']) not in SENT:
                source = doc['translation']
                out.append(('%s, %s, %s, kệ %d đến %d' % (spec['work'].split(' (')[0], doc['title_vi'].rstrip('.'), doc['closing_title_vi'].rstrip('.'), gap['from'], gap['to']),
                            source['source_url'], 'thiếu lời dịch', ['Kệ %d, rồi đến ' % (gap['from'] - 1), 'kệ %d' % (gap['to'] + 1), ''], ['Để trống, chưa sửa', '', ''],
                            ' … '.join('%s (tr. %d)' % (p['text'], p['page']) for p in gap['pali']), gap['note']))
        after = []          # chỗ tìm ra sau: xếp cuối sách, giữ nguyên số các dòng trước
        for doc in K.build_book(book)[0]:
            source = doc['translation']
            for fix in source['fixes']:
                if (doc['id'], fix['unit'], fix.get('find', fix['before'])) in SENT:
                    continue
                unit = next(u for u in doc['units'] if u['n'] == fix['unit'])
                place = spec['work'].split(' (')[0] + ', ' + doc['title_vi'].rstrip('.')
                if 'closing_title_vi' in doc:
                    place += ', ' + doc['closing_title_vi'].rstrip('.')
                if 'verse_no' in unit:
                    place += ', kệ %d' % unit['verse_no'] + ('-%d' % unit['verse_to'] if 'verse_to' in unit else '')
                if 'footnote' in fix:
                    place += ', chú thích %d' % fix['footnote']
                old, new = E.fix_mark(fix)
                key = (doc['id'], fix.get('find'))
                (last if key in second else after if key in late else out).append((place, source['source_url'] + ('#' + source['source_anchor'] if source['source_anchor'] else ''), E.FIX_LABEL[fix['kind']],
                            bold(fix['before'], old), bold(fix['after'], new),
                            '%s (tr. %d)' % (fix['pali']['text'], fix['pali']['page']) if 'pali' in fix else '—',
                            plain_note(fix['note'])))
        out += after
    return out + last


OPEN_TITLE = 'Các chỗ chúng con chưa sửa, xin ngài chỉ dạy khi thuận tiện'
OPEN_HEAD = ['Số', 'Sách và bài', 'Nguyên văn', 'Điều muốn hỏi']


def open_rows():
    asked = {tuple(key) for batch in REPORTED for key in batch['open']}
    out = []
    for item in LISTS['open']:
        if (item['id'], item['unit'], item['text']) in asked:
            continue
        with open(os.path.join(K.OUT, item['id'] + '.json'), encoding='utf-8') as f:
            doc = json.load(f)
        work = doc['translation']['work'].split(' (')[0]
        name = ', ' + doc['closing_title_vi'].rstrip('.') if 'closing_title_vi' in doc else ''
        out.append((work + ', ' + doc['title_vi'].rstrip('.') + name, '… ' + item['text'] + ' …', item['note']))
    return out


def is_empty():
    return not (rows() or open_rows() or remarks())


def remarks():
    return [x['text'] for x in LISTS['remarks'] if x['after'] == REPORTED[-1]['date']]


def plain_note(note):
    """Bỏ phần ghi nội bộ (căn cứ thư đã nêu ở lời đầu, ai duyệt ngày nào) khỏi bản gửi ngài."""
    note = re.sub(r'[;,] (?:sửa )?theo thư cho phép của ngài Indacanda [0-9/]+', '', note)
    return re.sub(r' Sư (?:và Gemini )?(?:đối chiếu Pāli|duyệt) [0-9/]+\.', '', note)


def bold(text, word):
    """Tách câu quanh chữ được sửa: [trước, chữ, sau]."""
    at = text.find(word)
    return [text, '', ''] if at < 0 else [text[:at], word, text[at + len(word):]]


def markdown():
    lines = ['# ' + TITLE, '', intro(), '', '| ' + ' | '.join(HEAD) + ' |', '|---' * len(HEAD) + '|']
    for k, (place, url, kind, old, new, pali, note) in enumerate(rows(), FIRST):
        cells = [str(k), place, url, kind] + ['%s**%s**%s' % tuple(p) if p[1] else p[0] for p in (old, new)] + [pali, note]
        lines.append('| ' + ' | '.join(c.replace('|', '\\|') for c in cells) + ' |')
    lines += ['', '## ' + OPEN_TITLE, '', '| ' + ' | '.join(OPEN_HEAD) + ' |', '|---' * len(OPEN_HEAD) + '|']
    lines += ['| %d | %s | %s | %s |' % ((k,) + row) for k, row in enumerate(open_rows(), 1)]
    lines += ['', '## Ghi thêm', ''] + ['- ' + x for x in remarks()]
    return '\n'.join(lines) + '\n'


def make_docx(path):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt, RGBColor
    red = RGBColor(0xC0, 0x00, 0x00)
    doc = Document()
    page = doc.sections[0]
    page.orientation = WD_ORIENT.LANDSCAPE
    page.page_width, page.page_height = Cm(29.7), Cm(21)
    page.left_margin = page.right_margin = page.top_margin = page.bottom_margin = Cm(1.5)
    doc.styles['Normal'].font.size = Pt(10)
    doc.add_heading(TITLE, 1)
    doc.add_paragraph(intro())
    table = doc.add_table(rows=1, cols=len(HEAD))
    table.style = 'Table Grid'
    table.autofit = False
    widths = [Cm(w) for w in (1.0, 3.5, 2.9, 2.0, 5.1, 5.1, 3.9, 3.2)]
    for cell, name in zip(table.rows[0].cells, HEAD):
        cell.text = ''
        cell.paragraphs[0].add_run(name).bold = True
    for k, (place, url, kind, old, new, pali, note) in enumerate(rows(), FIRST):
        cells = table.add_row().cells
        for column, (cell, value) in enumerate(zip(cells, (str(k), place, re.sub(r'^https://www\.', '', url), kind, old, new, pali, note))):
            if isinstance(value, str):
                cell.text = value
            else:
                for i, part in enumerate(value):
                    run = cell.paragraphs[0].add_run(part)
                    run.bold = i == 1
                    if i == 1 and HEAD[column] == 'Trước':        # chỗ lỗi tô đỏ cho dễ thấy
                        run.font.color.rgb = red
    ns = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    for column, width in zip(table.columns, widths):
        column.width = width
    for row in table.rows:
        prop = row._tr.get_or_add_trPr()
        prop.append(prop.makeelement(ns + 'cantSplit', {}))      # mỗi dòng nằm trọn một trang
        for cell, width in zip(row.cells, widths):
            cell.width = width
    head = table.rows[0]._tr.get_or_add_trPr()
    head.append(head.makeelement(ns + 'tblHeader', {}))
    doc.add_heading(OPEN_TITLE, 2)
    small = doc.add_table(rows=1, cols=len(OPEN_HEAD))
    small.style = 'Table Grid'
    small.autofit = False
    for cell, name in zip(small.rows[0].cells, OPEN_HEAD):
        cell.paragraphs[0].add_run(name).bold = True
    for k, row in enumerate(open_rows(), 1):
        for cell, value in zip(small.add_row().cells, (str(k),) + row):
            cell.text = value
    for i, width in enumerate((1.0, 7.0, 7.0, 11.7)):
        small.columns[i].width = Cm(width)
        for row in small.rows:
            row.cells[i].width = Cm(width)
    doc.add_heading('Ghi thêm', 2)
    for text in remarks():
        doc.add_paragraph(text, style='List Bullet')
    doc.save(path)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args == ['write']:
        os.makedirs(REPORT_DIR, exist_ok=True)
        if is_empty():
            if os.path.exists(OUT):
                os.remove(OUT)
        else:
            with open(OUT, 'w', encoding='utf-8') as f:
                f.write(markdown())
    elif args == ['check']:
        if not os.path.isdir(REPORT_DIR):
            print('BỎ QUA: chưa có thư mục báo cáo (bảng đã gửi lưu ở kho docs); chép về rồi đặt TIPITAKA_REPORT_DIR để kiểm')
            raise SystemExit(0)
        for batch in REPORTED:
            with open(os.path.join(REPORT_DIR, batch['file']), 'rb') as f:
                if hashlib.sha256(f.read()).hexdigest() != batch['sha256']:
                    raise SystemExit('bảng đã gửi bị sửa: ' + batch['file'])
        if is_empty() == os.path.exists(OUT):
            raise SystemExit(os.path.basename(OUT) + ' thừa hoặc thiếu: chạy write')
        if not is_empty():
            with open(OUT, encoding='utf-8') as f:
                if f.read() != markdown():
                    raise SystemExit(os.path.basename(OUT) + ' không khớp dữ liệu: chạy write')
    elif args[:1] == ['docx'] and len(args) == 2:
        make_docx(args[1])
    else:
        raise SystemExit('write | check | docx <đường dẫn>')
    print('ĐẠT: đã gửi %d dòng, bổ sung %d dòng' % (FIRST - 1, len(rows())))
