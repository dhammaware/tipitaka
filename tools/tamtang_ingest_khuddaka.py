# Nạp Tiểu Bộ (bản dịch Tỳ khưu Indacanda, bản gốc ở source/raw/VHoc) thành JSON theo bài, dạng cột Việt, chưa ghép Pāli.
# Quy tắc: không sửa lời dịch. Lỗi kỹ thuật rõ ràng chỉ sửa khi có ghi ở tech-fixes-khuddaka.json (thư ngài Indacanda 21/12/2026). Kệ được giữ theo từng dòng của nguồn (lines). Số kệ có trong lời dịch để yên; para_no, verse_no chỉ chép lại để ghép.
# Chỗ dính chữ rõ ràng (tai.Kín) chỉ thêm đúng một dấu cách và ghi ở translation.fixes, theo quy tắc Sư dặn 20/12/2026.
# Chạy: python3 -I tools/tamtang_ingest_khuddaka.py [--write]
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_vinaya as ingest
import tamtang_vinaya_convert as base
import tamtang_pdf_text as pdf_text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data/tamtangpaliviet')
RAW = os.path.join(DATA, 'source/raw')
OUT = os.path.join(DATA, 'khuddaka')
NOTED = json.load(open(os.path.join(DATA, 'tech-fixes-khuddaka.json'), encoding='utf-8'))
TECH = NOTED['fixes']
POSITIONS = NOTED['positions']['items']
GAPS = NOTED['gaps']        # chỗ nguồn thiếu lời dịch: để trống, chỉ ghi ở missing_verses của bài
# Kho công khai không có bản gốc: vẫn nạp được mô-đun để kiểm báo cáo và dựng trang, chỉ không nạp lại được bản dịch.
MANIFEST_PATH = os.path.join(RAW, 'MANIFEST-tieu-bo-28-31.json')
MANIFEST = json.load(open(MANIFEST_PATH, encoding='utf-8')) if os.path.exists(MANIFEST_PATH) else None
# Mã sách theo tên tệp BJT (kn-khp); thêm sách mới ở đây khi tới bước của sách ấy.
# verse: cách nguồn trình bày kệ. 'stanza' nhóm dòng mở bằng số kệ; 'label' nhóm dòng mở bằng nhãn [01]; 'italic' các dòng in nghiêng trọn dòng;
# 'number' mỗi kệ là một đoạn liền, mở bằng số kệ đếm suốt cả sách (ghi ở verse_no).
BOOKS = {
    'kn-khp': {'files': ['VHoc/28/Kh_01.htm'], 'work': 'Tiểu Tụng (Khuddakapāṭhapāḷi)', 'volume': '28', 'texts': 9, 'verse': 'stanza'},
    'kn-dhp': {'files': ['VHoc/28/Kh_02.htm'], 'work': 'Pháp Cú (Dhammapadapāḷi)', 'volume': '28', 'texts': 26, 'verse': 'label'},
    'kn-ud': {'files': ['VHoc/28/Kh_03.htm', 'VHoc/28/Kh_04.htm', 'VHoc/28/Kh_05.htm'], 'work': 'Phật Tự Thuyết (Udānapāḷi)', 'volume': '28',
              'texts': 80, 'verse': 'italic'},
    'kn-iti': {'files': ['VHoc/28/Kh_06.htm', 'VHoc/28/Kh_07.htm'], 'work': 'Phật Thuyết Như Vậy (Itivuttakapāḷi)', 'volume': '28',
               'texts': 112, 'verse': 'italic'},
    'kn-vv': {'files': ['VHoc/30a/Vv_0%d.htm' % i for i in range(1, 5)], 'work': 'Chuyện Thiên Cung (Vimānavatthupāḷi)', 'volume': '30a',
              'texts': 85, 'verse': 'number'},
    'kn-pv': {'files': ['VHoc/30b/Pv_01.htm', 'VHoc/30b/Pv_02.htm'], 'work': 'Chuyện Ngạ Quỷ (Petavatthupāḷi)', 'volume': '30b',
              'texts': 51, 'verse': 'number'},
    # Trưởng Lão Kệ: mỗi vị trưởng lão một bài, mang số thứ tự toàn sách của nguồn (tiêu đề h4 "56."); nhóm (h3) ghi ở group_no, group_title_vi
    'kn-thag': {'files': ['VHoc/31a/Thag_0%d.htm' % i for i in range(1, 4)], 'work': 'Trưởng Lão Kệ (Theragāthāpāḷi)', 'volume': '31a',
                'texts': 264, 'verse': 'number', 'head': 'h4'},
    'kn-thig': {'files': ['VHoc/31b/Thig_0%d.htm' % i for i in (1, 2)], 'work': 'Trưởng Lão Ni Kệ (Therīgāthāpāḷi)', 'volume': '31b',
                'texts': 73, 'verse': 'number', 'head': 'h4'},
}
STRAY = 1000        # chú thích sót của trang khác, xem Parse
INDENT = 8          # dòng kệ thụt bằng nhiều dấu cách cứng
LINE = 100          # một dòng kệ của nguồn ngắn hơn chừng này; dài hơn là cả kệ dịch liền một đoạn
NUMBERED = re.compile(r'^(\d+)\.\s')
TITLE = re.compile(r'^(?:\d+\.\s)+(?:\d+$)?')         # "1. 1. KINH THAM" hoặc chỉ có số: "1. 1"
VERSES = re.compile(r'^(\d+)(?:\s?-\s?(\d+))?\.\s')        # "204. " hoặc nhiều kệ gộp một đoạn: "204-205. "
ELDER = re.compile(r'^\d+\.?$')       # tiêu đề chỉ có số thứ tự của vị trưởng lão; vài số ở tập 31b nguồn đặt trong thẻ p giữa trang
LABEL = re.compile(r'^\[(\d+)\] (\d+)\.\s')


class Parse(base.Parse):
    """Như bộ đọc Tạng Luật, thêm: đoạn này có đứng sau dòng trống không (gap), và dòng thụt đầu bằng dấu cách cứng (indent)."""

    def __init__(self):
        super().__init__()
        self.gap, self.spans, self.note_numbers = True, [], set()
        self.after_line = False         # đã qua gạch ngang: từ đây là phần chú thích, không còn lời kinh

    # Thẻ span lồng nhau: chỉ hết nghiêng khi đúng thẻ nghiêng đóng lại, không phải khi một thẻ khác bên trong đóng
    def handle_starttag(self, tag, attrs):
        if tag == 'hr':
            self.flush()
            self.after_line = True
        if tag == 'span':
            italic = 'FormatItalic' in (dict(attrs).get('class') or '')
            self.spans.append(italic)
            if not italic:
                return
        # Lời chú thích lấy số theo liên kết quay về chỗ gọi (#_ftnref1 là [1]), vì tên neo của nguồn có chỗ lệch (_ftn29).
        # Số đã có rồi mà gặp lại là chú thích sót của trang khác: đánh số từ STRAY để tách riêng, không đè lên chú thích đúng.
        back = re.match(r'#_ftnref(\d+)$', dict(attrs).get('href') or '') if tag == 'a' else None
        if back:
            number = int(back.group(1))
            number += STRAY if number in self.note_numbers else 0
            self.note_numbers.add(number)
            attrs = [(k, '_ftn%d' % number if k == 'name' else v) for k, v in attrs]
        super().handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag == 'span' and not (self.spans and self.spans.pop()):
            return
        super().handle_endtag(tag)

    def flush(self):
        block = self.cur
        before = len(self.blocks)
        raw = block['t'] if block else ''
        super().flush()
        if len(self.blocks) > before:
            block['gap'], self.gap = self.gap, False
            block['after_line'] = self.after_line
            block['indent'] = len(raw) - len(raw.lstrip()) >= INDENT and '\xa0' * INDENT in raw
        elif block is not None and not block.get('fnote') and self.fn_div is None:
            self.gap = True


def fix_code(text):
    """Đ, đ gõ bằng chữ Ð, ð của bảng mã khác (U+00D0, U+00F0): nhìn như nhau nhưng tìm không ra; đổi về đúng mã."""
    return text.replace('\u00d0', 'Đ').replace('\u00f0', 'đ')


def parse_file(path):
    text, sha = base.decode(path)
    text = fix_code(re.sub('&#(?:208|240);|&(?:ETH|eth);', lambda m: html.unescape(m.group()), text))
    if '\ufffd' in text:
        raise SystemExit('có byte không đọc được: ' + path)
    parser = Parse()
    parser.feed(text)
    parser.flush()
    return parser, sha


def is_nav(text):
    return text == '<Mục Lục><Đầu Trang>' or bool(re.match(r'^\|( \d\d \|)+$', text))


def groups(blocks):
    """Gom các dòng liền nhau, không có dòng trống xen giữa, thành một nhóm; tiêu đề và dòng giữa trang luôn đứng riêng."""
    out = []
    for block in blocks:
        body = base.kind_of(block) == 'body'
        if out and body and not block['gap'] and base.kind_of(out[-1][-1]) == 'body' and out[-1][-1]['cls'] == block['cls']:
            out[-1].append(block)
        else:
            out.append([block])
    return out


def is_italic(block):
    """Cả dòng in nghiêng: bỏ các đoạn nghiêng, số kệ và số chú thích thì không còn chữ nào."""
    rest, at = '', 0
    for part in block['ital']:
        start = block['t'].find(part, at)
        rest, at = rest + block['t'][at:start], start + len(part)
    rest = re.sub(r'\[\d+\]', '', NUMBERED.sub('', rest + block['t'][at:]))
    return bool(block['ital']) and not re.search(r'\w', rest)


def split_verse(group, style):
    """Chia một nhóm dòng liền nhau thành [(có phải kệ, các dòng)] theo cách trình bày của sách."""
    if base.kind_of(group[0]) != 'body':
        return [(False, group)]
    if style == 'stanza':
        first = group[0]
        verse = first['cls'] == 'MsoNormalIndent' or first['indent'] or len(group) > 1 and bool(NUMBERED.match(first['t']))
        return [(bool(verse), group)]
    if style == 'number':
        return [(False, group)]
    runs = []
    for block in group:             # kiểu 'italic': số kệ mới, hay dòng trước dài cả đoạn, thì không phải dòng kệ nối tiếp
        same = runs and (not LABEL.match(block['t']) if style == 'label' else is_italic(block) and is_italic(runs[-1][-1])
                         and not NUMBERED.match(block['t']) and len(runs[-1][-1]['t']) < LINE)
        if same:
            runs[-1].append(block)
        else:
            runs.append([block])
    return [(len(run) > 1, run) for run in runs]


def units_of(blocks, notes, style):
    units, used = [], []
    summary = False         # sau tiêu đề h4 là phần tóm lược, số ở đó không phải số kệ hay số đoạn của bài

    def add(kind, members):
        text = ' '.join(b['t'] for b in members)
        unit = {'n': len(units) + 1, 'kind': kind, 'vi': text}
        if kind == 'verse':
            unit['lines'] = [b['t'] for b in members]
        italic = [w for b in members for w in b['ital']]
        if italic:
            unit['italic'] = italic
        number = NUMBERED.match(text)
        label = LABEL.match(text)
        if label:
            unit['verse_no'], unit['para_no'] = int(label.group(1)), int(label.group(2))
        elif style == 'number':
            verses = VERSES.match(text)
            if verses and kind == 'body' and not summary:
                unit['verse_no'] = int(verses.group(1))
                if verses.group(2):
                    unit['verse_to'] = int(verses.group(2))
        elif number and kind in ('body', 'verse') and not summary:
            unit['para_no'] = int(number.group(1))
        refs = [n for b in members for n in b['fn']]
        if refs:
            unit['footnotes'] = refs
            used.extend(refs)
        unit.update(pali_ids=[], align={'method': 'none', 'level': 'none', 'checked': False}, section=0)
        units.append(unit)

    for group in groups(blocks):
        summary = summary or group[0]['tag'] == 'h4' and not ELDER.match(group[0]['t'])
        for verse, run in split_verse(group, style):
            if verse:
                add('verse', run)
            else:
                for block in run:
                    add(base.kind_of(block), [block])
    missing = sorted(set(used) - set(notes))
    if missing:
        raise SystemExit('chú thích không có lời: %s' % missing)
    return units, [dict(n=n, **notes[n]) for n in used]


def apply_tech(text_id, units, footnotes, tech):
    """Áp các chỗ sửa đã ghi cho bài này; trả về danh sách trước và sau. Chữ cần tìm phải có đúng một lần."""
    fixes = []
    for t in (x for x in tech if x['id'] == text_id):
        note = int(t['unit'][2:]) if isinstance(t['unit'], str) else None
        target = next(x for x in (units if note is None else footnotes) if x['n'] == (t['unit'] if note is None else note))
        old = target['vi']
        if old.count(t['find']) != 1:
            raise SystemExit('chỗ sửa không duy nhất: %s %s %s' % (text_id, t['unit'], t['find']))
        at = old.index(t['find'])
        target['vi'] = old.replace(t['find'], t['replace'])
        for key in ('lines', 'italic'):
            if key in target:
                target[key] = [x.replace(t['find'], t['replace']) for x in target[key]]
        if t['kind'] == 'paragraph_no':
            target['para_no'] = int(NUMBERED.match(target['vi']).group(1))
        if t['kind'] == 'verse_no':
            target['verse_no'] = int(VERSES.match(target['vi']).group(1))
        fix = {'unit': target['n'] if note is None else next(u['n'] for u in units if note in u.get('footnotes', []))}
        if note is not None:
            fix['footnote'] = note
        fix.update(kind=t['kind'], before=ingest.sf.context(old, at, at + len(t['find'])),
                   after=ingest.sf.context(target['vi'], at, at + len(t['replace'])), find=t['find'], replace=t['replace'], note=t['note'], date=t['date'])
        if 'pali' in t:
            fix['pali'] = t['pali']
        fixes.append(fix)
    return fixes


def set_positions(text_id, units):
    """Ghi số thứ tự thật ở chỗ PDF in số khác, để neo không trùng; không đổi chữ nào của lời dịch."""
    for item in POSITIONS:
        if item['id'] == text_id:
            next(u for u in units if u['n'] == item['unit']).update({k: item[k] for k in ('para_no', 'verse_no') if k in item})


def add_spaces(units, date):
    """Thêm một dấu cách vào chỗ dính chữ rõ ràng; trả về danh sách chỗ đã thêm."""
    fixes = []
    for unit in units:
        found = ingest.fix_text(unit['vi'])[1]
        if found:
            for key in ('lines', 'italic'):
                if key in unit:
                    unit[key] = [ingest.fix_text(x)[0] for x in unit[key]]
            unit['vi'] = ingest.fix_text(unit['vi'])[0]
        fixes += [{'unit': unit['n'], 'kind': 'missing_space', 'before': a, 'after': b,
                   'note': 'Nguồn gõ dính chữ; thêm một dấu cách, không đổi chữ nào.', 'date': date} for a, b in found]
    return fixes


def stray_notes(book):
    """Lời các chú thích sót của trang khác còn nằm cuối tệp nguồn; không đưa vào bài nào."""
    out = []
    for rel in BOOKS[book]['files']:
        notes = parse_file(os.path.join(RAW, rel))[0].notes
        out += [(rel, n - STRAY, notes[n]['vi']) for n in sorted(notes) if n > STRAY]
    return out


def build_book(book, tech=None, pdf=None):
    tech = TECH if tech is None else tech
    spec, docs, dropped = BOOKS[book], [], []
    head_tag = spec.get('head', 'h3')
    pattern, above = (ELDER, ('h1', 'h2', 'h3')) if head_tag == 'h4' else (TITLE, ('h1', 'h2'))
    group = None
    for rel in spec['files']:
        parser, sha = parse_file(os.path.join(RAW, rel))
        source = next(f for f in MANIFEST['files'] if f['path'] == rel)
        if source['sha256'] != sha:
            raise SystemExit('tệp gốc khác MANIFEST: ' + rel)
        first = next(i for i, b in enumerate(parser.blocks) if b['tag'] in above)
        anchor = None
        kept = []
        for i, block in enumerate(parser.blocks):
            (dropped if i < first or is_nav(block['t']) or block['after_line'] else kept).append(block)
        starts = [i for i, b in enumerate(kept) if pattern.match(b['t']) and (b['tag'] == head_tag or head_tag == 'h4' and base.kind_of(b) == 'center')]
        # tên sách và câu kính lễ đi cùng bài đầu; tên nhóm (h1), tên phẩm (h2) đi cùng bài đầu của nhóm, của phẩm
        cuts = [0]
        for i in starts[1:]:
            while kept[i - 1]['tag'] in above:
                i -= 1
            cuts.append(i)
        cuts.append(len(kept))
        for start, end, head in zip(cuts, cuts[1:], starts):
            title = kept[head]
            units, footnotes = units_of(kept[start:end], parser.notes, spec['verse'])
            text_id = '-'.join([book] + re.findall(r'\d+', pattern.match(title['t']).group()))
            fixes = add_spaces(units, MANIFEST['retrieved']) + apply_tech(text_id, units, footnotes, tech)
            set_positions(text_id, units)
            from_pdf = pdf_text.apply(text_id, units, footnotes, pdf)
            if head_tag == 'h4':        # neo của nguồn đặt ở kệ đầu phẩm, tức sau tiêu đề
                group = next((b['t'] for b in kept[start:head] if b['tag'] == 'h3'), group)
                title = dict(title, t=next(u['vi'] for u in units if ELDER.match(u['vi'])))
            anchor = next((b['anchor'] for b in kept[start:end if head_tag == 'h4' else head + 1] if b['anchor']), anchor)      # sách chỉ đặt neo ở đầu phẩm thì mọi bài của phẩm dùng neo ấy
            # Phật Thuyết Như Vậy: số thứ tự toàn sách [n]. đứng đầu bài; để yên trong lời, chỉ chép lại ở text_no
            numbered = next(filter(None, (re.match(r'^\[(\d+)\]\. ', u['vi']) for u in units)), None)
            # Chuyện Thiên Cung, Chuyện Ngạ Quỷ, Trưởng Lão Kệ chỉ ghi số ở đầu bài; tên bài đứng ở dòng giữa trang sau kệ cuối
            closing = None
            if spec['verse'] == 'number':
                last = max(u['n'] for u in units if 'verse_no' in u)
                closing = re.sub(r'(?:\[\d+\])+$', '', next(u['vi'] for u in units if u['n'] > last and u['kind'] == 'center'))
            missing = [{'from': g['from'], 'to': g['to'], 'after_unit': next(u['n'] for u in units if u.get('verse_no') == g['from'] - 1)} for g in GAPS if g['id'] == text_id]
            docs.append({
                'schema': 2, 'id': text_id, 'pitaka': 'sutta', 'collection': 'khuddaka',
                'title_pali': None, 'title_vi': title['t'],
                'translation': {
                    'translator': 'Tỳ khưu Indacanda', 'work': spec['work'], 'volume': spec['volume'], 'source_url': source['url'],
                    'source_anchor': anchor, 'retrieved': MANIFEST['retrieved'], 'source_file_sha256': sha,
                    'consent': {'date': '2026-12-19', 'note': 'data/tamtangpaliviet/LICENSE-NOTE.md'}, 'verbatim': True,
                    'normalised': 'Bỏ thẻ trình bày; mã số HTML đổi thành chữ Unicode; chữ Đ gõ nhầm mã (U+00D0) đổi về Đ (U+0110); khoảng trắng liền nhau gộp một dấu cách; bỏ thanh điều hướng '
                                  'và phần đầu trang lặp tên tập. Kệ giữ từng dòng của nguồn ở lines; vi là các dòng ấy nối bằng một dấu cách. Không sửa lời dịch; chỗ lỗi kỹ thuật đã sửa ghi ở fixes.',
                    'fixes': fixes, **({'pdf_text': from_pdf} if from_pdf else {})},
                **({'text_no': int(numbered.group(1))} if numbered else {}),
                **({'closing_title_vi': closing} if closing else {}),
                **({'group_no': int(NUMBERED.match(group).group(1)), 'group_title_vi': group} if group else {}),
                **({'missing_verses': missing} if missing else {}),
                'pali_source': None, 'units': units, 'footnotes': footnotes, 'status': 'draft', 'sections': []})
    if len(docs) != spec['texts']:
        raise SystemExit('%s: có %d bài, mong %d' % (book, len(docs), spec['texts']))
    return docs, [b['t'] for b in dropped]


def dump(doc):
    return json.dumps(doc, ensure_ascii=False, indent=1) + '\n'


def main():
    for book in BOOKS:
        docs, dropped = build_book(book)
        for doc in docs:
            kinds = [u['kind'] for u in doc['units']]
            print('%s  %s  %d hàng (%d kệ), %d chú thích' % (doc['id'], doc['title_vi'], len(kinds), kinds.count('verse'), len(doc['footnotes'])))
            for fix in doc['translation']['fixes']:
                print('  %s, hàng %d: %s' % (fix['kind'], fix['unit'], fix.get('find', fix['before']) + ' → ' + fix.get('replace', fix['after'])))
            if '--write' in sys.argv[1:]:
                os.makedirs(OUT, exist_ok=True)
                with open(os.path.join(OUT, doc['id'] + '.json'), 'w', encoding='utf-8') as f:
                    f.write(dump(doc))
        print('đã bỏ (điều hướng, đầu trang):', dropped)
        for rel, n, text in stray_notes(book):
            print('  chú thích sót của trang khác, %s [%d]: %s' % (rel, n, text[:60]))


if __name__ == '__main__':
    main()
