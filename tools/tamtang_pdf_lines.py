# Rút từng dòng chữ kèm toạ độ của các trang tiếng Việt trong tệp PDF song ngữ (ngài Indacanda), ghi ra TSV để bộ nạp đọc.
# Chữ và vị trí lấy bằng pdftotext (poppler), chữ nghiêng lấy bằng pdfminer.six; ngài đã cho phép dùng bản dịch (LICENSE-NOTE.md).
# PDF là bản chính nhưng không đưa vào kho; tệp TSV cho phép dựng lại và kiểm dữ liệu mà không cần PDF.
# Dùng: python3 tools/tamtang_pdf_lines.py <tập> <tệp.pdf>
import hashlib, html, os, re, subprocess, sys, unicodedata

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet', 'source', 'pdf-lines')
# Trang lấy: phần đầu sách (giới thiệu, chữ viết tắt, mục lục), trang Việt của chánh văn (số lẻ), phụ chú.
# Không lấy: lời tựa của người khác (chưa có phép riêng), trang Pāli, thư mục từ, danh sách thí chủ.
PAGES = {4: {'intro': range(27, 30), 'abbreviations': range(31, 32), 'contents': range(35, 41), 'body': range(45, 560, 2), 'appendix': range(561, 565)},
         5: {'intro': range(27, 30), 'abbreviations': range(31, 32), 'contents': range(35, 40), 'body': range(43, 418, 2), 'appendix': range(419, 421)},
         6: {'intro': range(27, 30), 'abbreviations': range(31, 32), 'contents': range(35, 41), 'body': range(45, 478, 2), 'appendix': range(479, 481)},
         7: {'intro': range(27, 31), 'abbreviations': range(31, 32), 'contents': range(35, 39), 'body': range(41, 638, 2), 'appendix': range(639, 641)},
         8: {'intro': range(27, 31), 'abbreviations': range(31, 32), 'contents': range(35, 42), 'body': range(45, 438, 2), 'appendix': range(439, 441)},
         9: {'intro': range(27, 31), 'abbreviations': range(31, 32), 'contents': range(35, 39), 'body': range(43, 360, 2), 'appendix': range(361, 388)}}
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def clean(s): return unicodedata.normalize('NFC', html.unescape(s)).replace('Ð', 'Đ')


def lines(path):
    """[(trang, x đầu, x cuối, y chân dòng, cỡ chữ, chữ)]; số chú thích in nhỏ trong câu ghi thành ⟦n⟧."""
    xml = subprocess.run(['pdftotext', '-bbox-layout', path, '-'], capture_output=True, text=True, check=True).stdout
    for page, body in enumerate(re.findall(r'<page [^>]*>(.*?)</page>', xml, re.S), 1):
        rows = []
        for line in re.findall(r'<line [^>]*>(.*?)</line>', body, re.S):
            words = [(float(a), float(b), float(c), float(d), clean(t)) for a, b, c, d, t in WORD.findall(line)]
            size = max(w[3] - w[1] for w in words)
            small = lambda w: size > 9 and w[3] - w[1] < 10.5 or size > 18 and w[3] - w[1] < size * .7 and w[4].isdigit()    # số chú thích ở tiêu đề lớn in cỡ 13
            text = ' '.join('⟦%s⟧' % w[4] if small(w) else w[4] for w in words)
            rows.append((page, words[0][0], words[-1][2], max(w[3] for w in words if w[3] - w[1] > size - 1), size, text))
        # Số chú thích đứng ngay sau tiêu đề lớn có khi bị tách thành một dòng riêng: nối lại vào tiêu đề (tập 9, trang 43 và 331).
        for mark in [r for r in rows if r[4] < 8]:
            title = next((r for r in rows if r[4] > 18 and abs(mark[1] - r[2]) < 4 and 0 < r[3] - mark[3] < 12), None)
            if title:
                rows.remove(mark); rows[rows.index(title)] = (page, title[1], mark[2], title[3], title[4], '%s ⟦%s⟧' % (title[5], mark[5].replace(' ', '')))
        yield from sorted(rows, key=lambda r: (round(r[3]), r[1]))


def italic_flags(path, pages):
    """{trang: [(y chân, x, ký tự, có nghiêng, cỡ chữ)]}, bỏ khoảng trắng."""
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTChar

    def chars(o):
        if isinstance(o, LTChar): yield o
        elif hasattr(o, '__iter__'):
            for x in o: yield from chars(x)
    out = {}
    for page, layout in zip(pages, extract_pages(path, page_numbers=[p - 1 for p in pages])):
        out[page] = [(layout.height - c.y0, c.x0, c.get_text(), 'Italic' in c.fontname, c.size) for c in chars(layout) if c.get_text().strip()]
    return out


def mark_italic(row, flags):
    """Bọc phần chữ nghiêng của một dòng bằng ⟨…⟩; hai bộ đọc phải ra cùng một dãy ký tự, không thì trả nguyên dòng."""
    page, x0, x1, y, size, text = row
    near = sorted((c for c in flags[page] if (-8 < c[0] - y < 0 if c[4] < size - 3 else abs(c[0] - y) < 5) and x0 - 2 <= c[1] <= x1 + 1), key=lambda c: c[1])
    plain = [c for c in text if c not in ' ⟦⟧']
    if clean(''.join(c[2] for c in near)) != ''.join(plain) or len(near) != len(plain): return text, False
    out, k, on = '', 0, False
    for ch in text:
        if ch not in ' ⟦⟧':
            if near[k][3] != on:
                out, on = out + ('⟨' if near[k][3] else '⟩'), near[k][3]
            k += 1
        out += ch
    out = re.sub(r'⟦([⟨⟩])', r'\1⟦', out + ('⟩' if on else ''))    # dấu nghiêng không nằm trong số chú thích
    return re.sub(r'(\s+)⟩', r'⟩\1', out), True


if __name__ == '__main__':
    vol, path = int(sys.argv[1]), sys.argv[2]
    part = {p: name for name, pages in PAGES[vol].items() for p in pages}
    with open(path, 'rb') as f: sha = hashlib.sha256(f.read()).hexdigest()
    os.makedirs(OUT, exist_ok=True)
    rows = [r for r in lines(path) if r[0] in part]
    flags, unmatched = italic_flags(path, sorted(part)), 0
    with open(os.path.join(OUT, 'vinaya-%d.tsv' % vol), 'w', encoding='utf-8') as f:
        f.write('# %s sha256 %s\n' % (os.path.basename(path), sha))
        for row in rows:
            page, x0, x1, y, size, _ = row
            text, ok = mark_italic(row, flags)
            if not ok: unmatched += 1; print('không khớp chữ nghiêng:', row)
            f.write('%s\t%d\t%.0f\t%.0f\t%.1f\t%.1f\t%s\n' % (part[page], page, x0, x1, y, size, text))
    print('%d dòng, %d trang, %d dòng không khớp chữ nghiêng, sha256 %s' % (len(rows), len({r[0] for r in rows}), unmatched, sha))
