# Dựng bảng báo cáo lỗi nguồn gửi Tỳ khưu Indacanda: nguyên văn, đề xuất sửa, đường dẫn tới trang gốc.
# Dùng: python3 -I tools/tamtang_indacanda_report.py write           (ghi vào $TIPITAKA_REPORT_DIR, mặc định reports-local/)
#       python3 -I tools/tamtang_indacanda_report.py check           (kiểm tệp .md còn khớp dữ liệu)
#       python3 -I tools/tamtang_indacanda_report.py docx <đường dẫn>  (bản Word để gửi thư; không đưa vào kho)
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_source_errors as E

BASE = 'https://www.tamtangpaliviet.net/VHoc/'
# Báo cáo gửi ngài là thư riêng, không nằm trong kho: lưu ở kho docs. Dựng và kiểm ở thư mục cục bộ này (mặc định reports-local/, đã bỏ qua trong git).
REPORT_DIR = os.environ.get('TIPITAKA_REPORT_DIR') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reports-local')
OUT = os.path.join(REPORT_DIR, 'BAO-CAO-INDACANDA-2026-12-21.md')
# Đề xuất đặt tay cho chỗ không suy ra được bằng quy tắc.
MANUAL = {
    ('bu-vb-6-3-5', 1): 'Bỏ dấu cách trước dấu chấm và thêm dấu cách sau: "6. 3. 5. ĐIỀU HỌC VỀ CHO Y"',
    ('bu-vb-6-4-4-b', 1): 'Hai tiêu đề cùng mang số "6. 4. 4."; có thể số đúng của tiêu đề thứ hai là "6. 4. 5."',
    ('bu-vb-2-4', 1): 'Đổi "CHƯƠNG" thành "ĐIỀU": "2. 4. ĐIỀU PĀRĀJIKA THỨ TƯ"',
}
NEEDLES = {(i, n): (needle, kind, note) for i, n, needle, kind, note, _ in E.ITEMS}


XC = json.load(open(os.path.join(E.D, 'pdf-crosscheck.json'), encoding='utf-8'))
XC_RES = {(x['id'], x['unit']): x['status'] for x in XC['results']}
XC_TXT = {'pdf_co': 'PDF cũng ghi như vậy (chữ trong bản của ngài)', 'pdf_dung': 'PDF đã đúng; lỗi chỉ ở bản HTML', 'khong_ro': 'chưa phân định'}


def pdf_note(row):
    """Cột PDF: kết quả đối chiếu với ba tệp PDF song ngữ của ngài (ttpv_01_Pr, ttpv_02_Pc_I, ttpv_03_Pc_II)."""
    m = XC['manual'].get('%s|%s' % (row[1], row[2]))
    if m: return m
    return XC_TXT[XC_RES[(row[1], row[2])]]


def pdf_counts():
    r = [pdf_note(x) for x in rows() if (x[1], x[2]) in XC_RES]
    return len(r), sum(1 for t in r if t == XC_TXT['pdf_dung']), sum(1 for t in r if t == XC_TXT['pdf_co'])


DOC = {'01': 'Phân Tích Giới Tỳ Khưu I (Pārājika)', '02': 'Phân Tích Giới Tỳ Khưu II (Pācittiya)', '03': 'Phân Tích Giới Tỳ Khưu Ni'}


PDF_URL = {'01': 'https://www.tamtangpaliviet.net/TTPV/ttpv_01_Pr.pdf', '02': 'https://www.tamtangpaliviet.net/TTPV/ttpv_02_Pc_I.pdf',
           '03': 'https://www.tamtangpaliviet.net/TTPV/ttpv_03_Pc_II.pdf'}


def pdf_url(src):
    return PDF_URL[src.split('/')[0]]


def add_link(d, para, url, text):
    """Chèn liên kết bấm được vào đoạn của bản Word."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    rid = d.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
    h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
    r = OxmlElement('w:r'); rpr = OxmlElement('w:rPr')
    u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rpr.append(u)
    col = OxmlElement('w:color'); col.set(qn('w:val'), '0563C1'); rpr.append(col)
    r.append(rpr); tx = OxmlElement('w:t'); tx.text = text; r.append(tx); h.append(r); para._p.append(h)


def doc_name(src):
    """Tên tài liệu theo thư mục của tệp nguồn (VHoc/01, 02, 03)."""
    return DOC[src.split('/')[0]]


def link(src):
    return BASE + src.rstrip('#')


def suggestion(row):
    src, bid, unit, kind, ctx, handling, date, mark = row
    if handling.startswith('đã sửa'):
        return 'Đã sửa: "%s"' % re.search(r'→ "(.*)"', handling).group(1)
    if (bid, unit) in MANUAL:
        return MANUAL[(bid, unit)]
    if kind == 'thiếu dấu cách':
        m = re.search(r'→ "(.*)"', handling)
        return 'Đã thêm một dấu cách trong bản JSON: "%s"' % m.group(1)
    needle, k, note = NEEDLES[(bid, unit)]
    if k == E.K_LAP:
        w = needle.split(' ')[0]
        return '"%s"' % ctx.replace(needle, w, 1)
    if k == E.K_SP:
        return '"%s"' % re.sub(needle, lambda m: m.group(0)[:-2] + m.group(0)[-1], ctx, count=1)
    m = re.search(r'có thể là "([^"]+)"', note)
    return '"%s"' % ctx.replace(needle, m.group(1), 1) if m else '(chưa có đề xuất)'


def pieces(text, word, hint=None):
    """Tách text thành [(đoạn, đậm?)] quanh chữ cần tô; hint là vị trí gần đúng nếu chữ xuất hiện nhiều lần."""
    if not word or word not in text: return [(text, False)]
    i = text.find(word) if hint is None or text[hint:hint + len(word)] != word else hint
    return [(t, b) for t, b in ((text[:i], False), (word, True), (text[i + len(word):], False)) if t]


def old_pieces(row):
    m = row[7]
    return pieces(row[4], m[0] if m else None)


def new_pieces(row):
    """Câu sau khi sửa (hoặc đề xuất) kèm chữ mới tô đậm; chỉ dòng có chữ mới mới tô."""
    sug = suggestion(row); m = row[7]
    pre = ''
    if sug.startswith('Đã sửa: "') or sug.startswith('Đã thêm'):
        pre = sug[:sug.index('"') + 1]; body = sug[sug.index('"') + 1:-1]; post = '"'
    elif sug.startswith('"'):
        pre = '"'; body = sug[1:-1]; post = '"'
    else:
        return [(sug, False)]
    if not m or not m[1]: return [(sug, False)]
    hint = row[4].find(m[0]) if m[0] in row[4] else None
    out = [(pre, False)] + pieces(body, m[1], hint) + [(post, False)]
    return out


def md_pieces(ps):
    return ''.join('**%s**' % t if b else t for t, b in ps)


def state(row):
    return 'Đã sửa trong bản dữ liệu của chúng con (tệp gốc giữ nguyên)' if row[5].startswith('đã sửa') else 'Giữ nguyên như nguồn, chờ ý ngài'


def rows():
    r = E.rows()
    r.sort(key=lambda x: (x[0], x[2] if isinstance(x[2], int) else 0))
    return r


INTRO = """# Báo cáo lỗi kỹ thuật khi nạp bản dịch Tạng Luật (tập 1–3), gửi Tỳ khưu Indacanda

Kính bạch Bhante Indacanda. Trong quá trình nạp và kiểm tra tập 1–3 của bộ Phân Tích Giới (Tỳ Khưu I, II và Tỳ Khưu Ni), chúng con ghi lại các chỗ nghi lỗi kỹ thuật dưới đây. Theo thư ngài ngày 21/12/2026, chúng con đã sửa các chỗ này trong bản dữ liệu của chúng con (chỉ đổi đúng chỗ ghi ở cột "Sau khi sửa / đề xuất", không đổi lời dịch nào khác). Tệp gốc tải về từ tamtangpaliviet.net giữ nguyên từng byte, để đối chiếu. Còn một số chỗ chúng con chưa sửa và xin ngài chỉ giúp (cột "Tình trạng" ghi "chờ ý ngài").

Mỗi dòng có đường dẫn tới trang gốc trên tamtangpaliviet.net (neo `#` đưa tới đúng điều học nếu trình duyệt hỗ trợ), nguyên cả câu chứa chỗ có lỗi (đã đổi sang Unicode, chữ giữ nguyên) và câu sau khi sửa; chữ có lỗi và chữ thay vào được in đậm. Cột "Khối" là số thứ tự khối chữ trong tệp dữ liệu của chúng con, để tiện tìm lại. Mục lục và danh sách chữ viết tắt lặp lại ở mỗi tập, nên có những lỗi giống nhau ở cả ba tập (cùng một câu, ba dòng).

Chúng con chưa quét các lỗi thiếu dấu thanh hay sai chữ nhưng vẫn đúng cấu tạo âm tiết; cần ngài chỉ cho những chỗ ấy.

"""


def table():
    L = ['| Số | Tài liệu và trang gốc | Mã bài · khối | Loại lỗi | Nguyên văn | Sau khi sửa / đề xuất | Đối chiếu bản PDF | Tình trạng |', '|---|---|---|---|---|---|---|---|']
    for k, x in enumerate(rows(), 1):
        L.append('| %d | %s | `%s` · %d | %s | "%s" | %s | %s | %s |' % (k, doc_name(x[0]) + ' (bản HTML): ' + link(x[0]), x[1], x[2], x[3], md_pieces(old_pieces(x)).replace('|', '\\|'), md_pieces(new_pieces(x)).replace('|', '\\|'), pdf_note(x) + ' — ' + pdf_url(x[0]), state(x)))
    return '\n'.join(L) + '\n'


def pdf_section():
    n, dung, co = pdf_counts()
    return ('## Đối chiếu bản HTML với bản PDF song ngữ\n\nChúng con đã đối chiếu từng chỗ sửa với ba tệp PDF song ngữ của ngài (Pārājika, Pācittiya I, Pācittiya Ni; trang `TTPV_BanDich.htm`). '
            'Trong %d chỗ sửa: %d chỗ PDF đã đúng, lỗi chỉ sinh ra ở bản HTML; %d chỗ PDF cũng ghi y như bản HTML, nghĩa là chữ ấy nằm sẵn trong bản của ngài. '
            'Hai tiêu đề còn chờ (mục 2. 4. và số "6. 4. 4.") cũng có trong PDF như vậy. Cột "Đối chiếu bản PDF" ghi kết quả từng dòng. '
            'Chỗ chữ trong cả hai bản đều có thì chúng con chỉ sửa khi rõ là lỗi gõ hoặc lỗi trình bày (dính chữ, dấu cách thừa, chữ lặp thừa, chữ sai rõ); xin ngài xem lại nếu có chỗ chúng con sửa chưa đúng ý.\n\n') % (n, dung, co)


def text():
    return INTRO + pdf_section() + table()


def make_docx(path):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Pt, Cm
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d = Document()
    sec = d.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for a in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'):
        setattr(sec, a, Cm(1.5))
    d.styles['Normal'].font.size = Pt(10)
    d.add_heading('Báo cáo lỗi kỹ thuật khi nạp bản dịch Tạng Luật (tập 1–3)', 1)
    for para in INTRO.split('\n\n')[1:4]:
        d.add_paragraph(re.sub(r' Cột "Khối"[^.]*\.', '', para.replace('`', '')))  # bản Word bỏ cột Khối (số khối chỉ có ở bản trong kho)
    d.add_heading('Đối chiếu bản HTML với bản PDF song ngữ', 2)
    d.add_paragraph(pdf_section().split('\n\n')[1])
    hdr = ['Số', 'Tài liệu và trang gốc', 'Loại lỗi', 'Nguyên văn', 'Sau khi sửa / đề xuất', 'Đối chiếu bản PDF', 'Tình trạng']
    t = d.add_table(rows=1, cols=len(hdr))
    t.style = 'Table Grid'
    for c, h in zip(t.rows[0].cells, hdr):
        c.text = h
        for r in c.paragraphs[0].runs:
            r.bold = True
    for k, x in enumerate(rows(), 1):
        cells = t.add_row().cells
        cells[0].text = str(k)
        # liên kết bấm được
        p = cells[1].paragraphs[0]
        p.add_run(doc_name(x[0]) + ' (bản HTML)\n').bold = True
        url = link(x[0])
        rid = d.part.relate_to(url, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink', is_external=True)
        h = OxmlElement('w:hyperlink'); h.set(qn('r:id'), rid)
        r = OxmlElement('w:r'); rpr = OxmlElement('w:rPr')
        u = OxmlElement('w:u'); u.set(qn('w:val'), 'single'); rpr.append(u)
        col = OxmlElement('w:color'); col.set(qn('w:val'), '0563C1'); rpr.append(col)
        r.append(rpr); tx = OxmlElement('w:t'); tx.text = x[0].rstrip('#'); r.append(tx); h.append(r); p._p.append(h)
        cells[2].text = x[3]
        for cell, ps, q in ((cells[3], old_pieces(x), '"'), (cells[4], new_pieces(x), '')):
            para = cell.paragraphs[0]
            if q: para.add_run(q)
            for seg, b in ps:
                para.add_run(seg).bold = b
            if q: para.add_run(q)
        cells[5].text = pdf_note(x) + '\n'
        add_link(d, cells[5].paragraphs[0], pdf_url(x[0]), pdf_url(x[0]))
        cells[6].text = state(x)
    d.save(path)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['write']:
        os.makedirs(REPORT_DIR, exist_ok=True)
        open(OUT, 'w', encoding='utf-8').write(text())
        print('Đã ghi', OUT)
    elif a == ['check']:
        if not os.path.exists(OUT):
            print('BỎ QUA: chưa có %s (báo cáo lưu ở kho docs); chép về rồi đặt TIPITAKA_REPORT_DIR để kiểm' % os.path.basename(OUT))
            raise SystemExit(0)
        if open(OUT, encoding='utf-8').read() != text():
            raise SystemExit('BAO-CAO-INDACANDA không khớp dữ liệu: chạy write')
        print('ĐẠT: %d dòng khớp dữ liệu' % len(rows()))
    elif a[:1] == ['docx'] and len(a) == 2:
        make_docx(a[1]); print('Đã ghi', a[1])
    else:
        raise SystemExit(__doc__)
