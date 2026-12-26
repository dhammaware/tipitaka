# Nạp Tạng Luật bản Việt từ tập 4 (Đại Phẩm, Tiểu Phẩm, Tập Yếu) thành JSON theo tụng phẩm, chỉ cột Việt, chưa ghép Pāli.
# Khác bộ nạp tập 1-3: chữ lấy thẳng từ PDF, bản chính của ngài Indacanda (source/pdf-lines/, do tamtang_pdf_lines.py rút ra),
# vì bản HTML từ tập 4 là bản dịch trước, khác PDF ở khoảng 1.500 chỗ. Không sửa chữ nào; chỗ nghi ghi ở KHANDHAKA-CHECK.md.
# Chạy: python3 -I tools/tamtang_ingest_khandhaka.py [--write]
import json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet')
LINES = os.path.join(ROOT, 'source', 'pdf-lines')
OUT = os.path.join(ROOT, 'vinaya')
BASE = 'https://www.tamtangpaliviet.net/TTPV/'
# tập -> tên sách, tiền tố mã bài (mv: Mahāvagga, cv: Cullavagga), ngày tải PDF, số trang tệp trừ số trang in
VOLUMES = {4: {'work': 'Đại Phẩm, tập I (Mahāvaggapāḷi)', 'prefix': 'mv', 'retrieved': '2026-12-25', 'offset': 42,
               'unmarked': {311: 1}},    # mục phụ chú có trong sách mà trong câu không có dấu [*] trỏ tới
           5: {'work': 'Đại Phẩm, tập II (Mahāvaggapāḷi)', 'prefix': 'mv', 'retrieved': '2026-12-25', 'offset': 40, 'unmarked': {},
               'misprinted': {119: 219}},    # phụ chú in "TRANG 79" nhưng dấu [*] và lời câu ở trang in 179: {trang tệp theo sách: trang thật}
           6: {'work': 'Tiểu Phẩm, tập I (Cullavaggapāḷi)', 'prefix': 'cv', 'retrieved': '2026-12-25', 'offset': 42, 'unmarked': {}},
           7: {'work': 'Tiểu Phẩm, tập II (Cullavaggapāḷi)', 'prefix': 'cv', 'retrieved': '2026-12-25', 'offset': 38, 'unmarked': {}}}
STARS = {'*****', '--ooOoo--'}
CHAPTER = re.compile(r'^([IVX]+)\. CHƯƠNG ')
CLOSING = re.compile(r'^(Dứt )?tụng phẩm ', re.I)
RECITATION = re.compile(r'^TỤNG PHẨM THỨ ')    # tiêu đề tụng phẩm in hoa, chỉ thấy ở tập 7
SECTION = re.compile(r'^(\d+)\. ')    # tiêu đề mục có đánh số ở Tiểu Phẩm: "1. HÀNH SỰ KHIỂN TRÁCH:"
PARA = re.compile(r'^(\d+)\.(?=\s|[^\d\s])')
NOTE = re.compile(r'⟦[^⟧]*⟧')
MARK = re.compile(r'\s*⟦(\[\*\])?(\d*)⟧')
ROMAN = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10, 'XI': 11, 'XII': 12}


def read_lines(vol):
    """(tên tệp PDF, SHA-256, [dòng]); dòng: phần sách, trang tệp, x đầu, x cuối, y, cỡ chữ, chữ."""
    with open(os.path.join(LINES, 'vinaya-%d.tsv' % vol), encoding='utf-8') as f: head, *rest = f.read().splitlines()
    rows = [dict(zip(('part', 'page', 'x0', 'x1', 'y', 'size', 't'), r.split('\t'))) for r in rest]
    for r in rows:
        r.update(page=int(r['page']), **{k: float(r[k]) for k in ('x0', 'x1', 'y', 'size')})
    return head.split()[1], head.split()[3], rows


def plain(t): return re.sub('[⟨⟩]', '', t)


def join(a, b):
    """Nối hai dòng của một đoạn: gạch nối giữa chữ và gạch dài mở ngoặc thì viết liền, còn lại cách một dấu cách."""
    x, y = plain(a), plain(b)
    if re.search(r'[^\W\d_]-$', x) or re.search(r'(^|\s)[—―]$', x) and y.startswith('('): return a + b
    return a + ' ' + b


def italics(t):
    """(chữ, [đoạn nghiêng]); hai đoạn nghiêng nối nhau qua chỗ xuống dòng là một."""
    t = re.sub(r'⟩(\s*)⟨', r'\1', t)
    return plain(t), [s for s in (x.strip() for x in re.findall('⟨(.*?)⟩', t)) if re.search(r'\w', s)]


def page_notes(rows):
    """Chú thích cuối trang: {số: chữ}. Số in nhỏ đứng ngay trên dòng đầu của chú thích."""
    notes, n = {}, None
    for r in rows:
        if r['size'] < 7: n = int(re.search(r'\d+', r['t'])[0]); notes[n] = ''
        else: notes[n] = join(notes[n], r['t']) if notes[n] else r['t']
    return notes


def appendix(rows, offset, misprinted):
    """Phần phụ chú cuối sách: {trang tệp: [mục]}, theo dòng "TRANG n:"; mục mới cách mục trước nửa dòng trở lên."""
    out, page, last = {}, None, None
    for r in rows:
        if r['size'] < 13 or r['y'] > 785: continue
        t, m = re.sub(r' ⟦(\d)⟧', lambda x: '⁰¹²³⁴⁵⁶⁷⁸⁹'[int(x[1])], r['t']), re.match(r'TRANG (\d+):$', plain(r['t']))
        if m: page = int(m[1]) + offset; page = misprinted.get(page, page); out[page] = []; last = None; continue
        if page is None or plain(t) in STARS: continue
        new = last is None or (r['page'] == last['page'] and r['y'] - last['y'] > 20) or (r['page'] != last['page'] and plain(t).startswith('- '))
        if new: out[page].append(t)
        else: out[page][-1] = join(out[page][-1], t)
        last = r
    return out


def is_caps(t): t = plain(t); return t == t.upper() and t != t.lower()


def paragraphs(rows, left, indent):
    """Ghép dòng thành khối theo lề: thụt vào là đoạn mới, sát lề là dòng nối, còn lại là dòng giữa trang (hoặc lời ký tên ở lề phải)."""
    units = []
    for r in rows:
        t, big = r['t'], r['size'] > 16
        if abs(r['x0'] - left) <= 1 and units and units[-1]['kind'] == 'body': units[-1]['t'] = join(units[-1]['t'], t); continue
        centred = abs(r['x0'] + r['x1'] - 595.2) < 5 and (is_caps(t) or plain(t).startswith('Dứt '))    # dòng giữa trang dài vừa đúng bằng lề thụt vào
        if abs(r['x0'] - indent) <= 2.5 and not centred: kind = 'body'    # tập 5 có bốn đoạn thụt vào thêm 2 điểm
        else:
            assert abs(r['x0'] + r['x1'] - 595.2) < 5 or r['part'] == 'intro' and r['x0'] > 250, ('dòng lạ', r)
            kind = 'heading' if big or plain(t).startswith('TÓM LƯỢC') else 'center'
            last = units[-1] if units else None
            if big and last and last['kind'] == 'heading' and CHAPTER.match(plain(last['t'])) and not MARK.sub('', plain(last['t'])).endswith(':') and last['page'] == r['page']:    # tên chương dài hai dòng (chương IX)
                last['t'] = join(last['t'], t); continue
            if last and last['kind'] == kind == 'center' and last['page'] == r['page'] and abs(r['x0'] + r['x1'] - 595.2) < 5 and plain(last['t']) not in STARS | {plain(last['t']).upper()} \
                    and not re.search(r'[.!:”’\]]$', plain(last['t'])):
                last['t'] = join(last['t'], t); continue
        units.append({'kind': kind, 't': t, 'page': r['page']})
    return units


def body_units(rows, extra, unmarked):
    """Các khối của chánh văn; số chú thích trong câu đổi thành ⟦trang:khoá⟧ rồi đánh số lại theo từng bài."""
    notes, kept, used = {}, [], {}
    for page in sorted({r['page'] for r in rows}):
        here = [r for r in rows if r['page'] == page and 80 < r['y'] < 785]    # bỏ đầu trang và số trang
        small = page_notes([r for r in here if r['size'] < 12]); seen = []; star = 0

        def key(m):
            nonlocal star
            name = '%d:%s%s' % (page, '*%d' % star if m[1] else '', m[2])
            text, source = '', []
            if m[2]: text = small[int(m[2])]; seen.append(int(m[2])); source.append('footnote')
            if m[1]: item = extra[page][star]; star += 1; text = join(text, item) if text else item; source.append('appendix')
            notes[name] = {'vi': text, 'source': '+'.join(source)}
            return '⟦%s⟧' % name
        for r in here:
            if r['size'] >= 12: kept.append({**r, 't': MARK.sub(key, r['t'])})
        assert sorted(set(seen)) == sorted(small), ('chú thích và số trong câu không khớp', page, seen, list(small))
        used[page] = star
    assert {p: n for p, n in used.items() if n} == {p: len(x) - unmarked.get(p, 0) for p, x in extra.items()}, 'dấu [*] và phần phụ chú không khớp'
    return paragraphs(kept, 94, 112), notes


def finish(units, notes):
    """Khối và chú thích theo khuôn JSON chung; chú thích đánh số từ 1 trong mỗi bài."""
    out, foot, numbered = [], [], {}    # một chú thích có thể được trỏ tới hai lần trong trang: dùng lại cùng một số
    for n, u in enumerate(units, 1):
        refs = []

        def number(m):
            if m[1] in numbered:
                if numbered[m[1]] not in refs: refs.append(numbered[m[1]])
                return '[%d]' % numbered[m[1]]
            text, it = italics(notes[m[1]]['vi'])
            foot.append({'n': len(foot) + 1, 'vi': text, 'italic': it, 'source': notes[m[1]]['source'], 'pdf_page': int(m[1].split(':')[0])})
            numbered[m[1]] = len(foot); refs.append(len(foot)); return '[%d]' % len(foot)
        vi, it = italics(re.sub(r'⟦([^⟧]*)⟧', number, u['t']))
        x = {'n': n, 'kind': u['kind'], 'vi': vi}
        if it: x['italic'] = it
        m = PARA.match(vi)
        if m and u['kind'] == 'body': x['para_no'] = int(m[1])
        if refs: x['footnotes'] = refs
        x.update(pdf_page=u['page'], pali_ids=[], align={'method': 'none', 'level': 'none', 'checked': False}, section=0)
        out.append(x)
    return out, foot


def section_title(units, k):
    """Tiêu đề của mục có đánh số bắt đầu ở khối k, nối các dòng in hoa kế tiếp cho tới dấu hai chấm; không phải tiêu đề mục thì trả None."""
    if units[k]['kind'] != 'center' or not SECTION.match(plain(units[k]['t'])) or not is_caps(units[k]['t']): return None
    title = plain(units[k]['t'])
    while not title.endswith(':'): k += 1; assert is_caps(units[k]['t']), ('tiêu đề mục dở dang', title); title += ' ' + plain(units[k]['t'])
    return title


def parts(units):
    """Chia bài: mỗi chương, trong chương mỗi tụng phẩm (Đại Phẩm) hoặc mỗi mục có đánh số (Tiểu Phẩm).
    Tụng phẩm chia sau câu kết ở cuối (PDF ít khi có tiêu đề tụng phẩm); mục có đánh số thì có tiêu đề, chia ngay trước tiêu đề."""
    out = []; begin = True
    for k, u in enumerate(units):
        t = plain(u['t'])
        section = section_title(units, k) and not (k and CHAPTER.match(plain(units[k - 1]['t'])))
        if begin or section or CHAPTER.match(t): out.append([]); begin = False
        out[-1].append(u)
        # Câu kết tụng phẩm, rồi dấu sao, rồi còn chánh văn thì sang tụng phẩm kế; câu đếm sự việc và phần tóm lược vẫn thuộc bài cũ.
        after = units[k + 1] if k + 1 < len(units) else None
        if t in STARS and any(CLOSING.match(plain(x['t'])) and x['kind'] == 'center' for x in units[max(0, k - 2):k]) and after and (after['kind'] == 'body' or RECITATION.match(plain(after['t']))): begin = True
    return out


def front_units(rows):
    """Phần đầu sách: lời giới thiệu, chữ viết tắt, mục lục."""
    out = []
    pick = lambda part: [r for r in rows if r['part'] == part and r['y'] < 785 and r['size'] > 13]
    out += paragraphs(pick('intro'), 101, 119)
    table = {}
    for r in pick('abbreviations'): table.setdefault((r['page'], round(r['y'])), []).append(r)
    for (page, _), cells in table.items():
        t = ' '.join(r['t'] for r in cells)
        if cells[0]['x0'] > 170 and cells[0]['size'] < 14 : out[-1]['t'] = join(out[-1]['t'], t)
        else: out.append({'kind': 'body' if cells[0]['size'] < 14 else 'heading', 't': t, 'page': page})
    entry = None
    for r in pick('contents'):
        t = r['t']
        if r['x0'] > 410 and re.match(r'(\d+ - )?\d+$', plain(t)): entry = None; continue    # số trang đứng riêng ("24" hoặc "24 - 39")
        if t.startswith('- ') and out[-1]['kind'] == 'heading': out[-1]['t'] = join(out[-1]['t'], t); continue
        if min(abs(r['x0'] - x) for x in (115, 133, 151)) > 1.5 or re.match(r'^[IVX]+\. ', plain(t)):    # 133, 151: mục con ở tập 6; tên chương có khi nằm sát lề mục lục
            out.append({'kind': 'heading' if r['size'] > 14 or re.match(r'^[IVX]+\. ', plain(t)) else 'center', 't': t, 'page': r['page']}); entry = None; continue
        done = re.search(r'\s(\d{2,3})$', plain(t)) if r['x1'] > 470 else None               # số trang dính cuối dòng
        if done: t = t[:-len(done[1])].rstrip()
        if entry: entry['t'] = join(entry['t'], t)
        else: entry = {'kind': 'body', 't': t, 'page': r['page']}; out.append(entry)
        if done: entry = None
    return out


def appendix_units(rows):
    """Phần phụ chú cuối sách, giữ trọn làm một bài: từ chuyên môn và lời giải thích theo từng trang."""
    out, last = [], None
    for r in rows:
        if not 80 < r['y'] < 785: continue
        # Số nhỏ trên cao ở phần này là số mũ (10.000.000 luỹ thừa 4), không phải số chú thích.
        t = re.sub(r' ⟦(\d)⟧', lambda m: '⁰¹²³⁴⁵⁶⁷⁸⁹'[int(m[1])], r['t']); p = plain(t)
        centred = r['x0'] > 113
        near = last and r['page'] == last['page'] and r['y'] - last['y'] < 20
        if centred or p.startswith('TRANG ') or p.startswith('- ') and (abs(r['x0'] - 112) <= 1 or not near) or (last and last['x0'] > 113) or not (near or last and r['page'] != last['page']) or re.match(r'TRANG \d+:$', plain(out[-1]['t'])):
            out.append({'kind': 'heading' if r['size'] > 16 or p.startswith('TRANG ') else 'center' if centred else 'body', 't': t, 'page': r['page']})
        else: out[-1]['t'] = join(out[-1]['t'], t)
        last = r
    return out


def run(vol):
    meta = VOLUMES[vol]; prefix = meta['prefix']
    pdf, sha, rows = read_lines(vol)
    units, notes = body_units([r for r in rows if r['part'] == 'body'], appendix([r for r in rows if r['part'] == 'appendix'], meta['offset'], meta.get('misprinted', {})), meta['unmarked'])
    first = next(k for k, u in enumerate(units) if CHAPTER.match(plain(u['t'])))
    pieces = [('%s-front-v%d' % (prefix, vol), {'title_vi': 'Lời giới thiệu, chữ viết tắt, mục lục'}, front_units(rows) + units[:first])]
    chapters = {}
    for p in parts(units[first:]):
        m = CHAPTER.match(plain(p[0]['t']))
        if m: chapter = NOTE.sub('', plain(p[0]['t'])).strip(); chapters[chapter] = []    # tên chương có khi kèm số chú thích (chương VI)
        chapters[chapter].append(p)
    for chapter, ps in chapters.items():
        no = ROMAN[CHAPTER.match(chapter)[1]]
        titles = [next((x for x in (section_title(p, j) for j in range(min(2, len(p)))) if x), None) for p in ps]
        if sum(map(bool, titles)) < 2: titles = [None] * len(ps)    # chương chỉ in một số mục "1." (chương V) thì vẫn chia theo tụng phẩm
        for k, p in enumerate(ps, 1):
            close = next((plain(u['t']) for u in reversed(p) if u['kind'] == 'center' and CLOSING.match(plain(u['t'])) and not RECITATION.match(plain(u['t']))), None)
            title = titles[k - 1]
            assert not title or int(SECTION.match(title)[1]) == k, ('số mục không liền', title)
            place = {'title_vi': chapter, 'chapter_no': no, 'chapter_vi': chapter, **({'part_no': k, **({'part_title_vi': title} if title else {'closing_title_vi': close})} if len(ps) > 1 else {})}
            pieces.append(('%s-%d-%d' % (prefix, no, k) if len(ps) > 1 else '%s-%d' % (prefix, no), place, p))
    pieces.append(('%s-appendix-v%d' % (prefix, vol), {'title_vi': 'Phần phụ chú'}, appendix_units([r for r in rows if r['part'] == 'appendix'])))
    docs = []
    for text_id, place, p in pieces:
        done, foot = finish(p, notes)
        docs.append({'schema': 2, 'id': text_id, 'pitaka': 'vinaya', 'title_pali': None, **place,
                     'translation': {'translator': 'Tỳ khưu Indacanda', 'work': meta['work'], 'volume': vol, 'source_url': BASE + pdf,
                                     'source_format': 'pdf', 'pdf_pages': [p[0]['page'], p[-1]['page']],
                                     'retrieved': meta['retrieved'], 'source_file_sha256': sha,
                                     'consent': {'date': '2026-12-19', 'note': 'data/tamtangpaliviet/LICENSE-NOTE.md'}, 'verbatim': True,
                                     'normalised': 'Nối các dòng của một đoạn; bỏ đầu trang và số trang; số chú thích đánh lại từ 1 trong mỗi bài, dấu [*] đổi thành số và kèm lời ở phần phụ chú cuối sách. Không sửa chữ hay dấu nào.',
                                     'fixes': []},
                     'pali_source': None, 'units': done, 'footnotes': foot, 'status': 'draft', 'sections': []})
    assert len({d['id'] for d in docs}) == len(docs)
    return docs


def text_of(doc): return json.dumps(doc, ensure_ascii=False, indent=1) + '\n'


if __name__ == '__main__':
    for vol in VOLUMES:
        docs = run(vol)
        print('Tập %d: %d tệp, %d khối, %d chú thích' % (vol, len(docs), sum(len(d['units']) for d in docs), sum(len(d['footnotes']) for d in docs)))
        for d in docs: print('  %-12s trang %s  %4d khối %3d chú thích  %s | %s' % (d['id'], d['translation']['pdf_pages'], len(d['units']), len(d['footnotes']), d['title_vi'], d.get('closing_title_vi', '')))
        if '--write' in sys.argv:
            for d in docs:
                with open(os.path.join(OUT, d['id'] + '.json'), 'w', encoding='utf-8') as f: f.write(text_of(d))
