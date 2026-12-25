# Chuyển các tệp HTML gốc Tạng Luật (tamtangpaliviet.net, tập 1–3) sang khối JSON, giữ nguyên chữ.
# Chỉ bỏ thẻ trình bày; đọc bảng mã windows-1252 + mã số HTML; tách chú thích chân trang.
import re, sys, json, hashlib
from html.parser import HTMLParser

BAI = re.compile(r'^\d+\.\s?\d+(\.\s?\d+)*\.?\s')  # tiêu đề h3 bắt đầu một bài, ví dụ "4. 2. ĐIỀU ..."

def norm(x):
    return re.sub(r'\s+', ' ', x.replace('\xa0', ' ')).strip()

def decode(path):
    raw = open(path, 'rb').read()
    return raw.decode('cp1252', errors='replace'), hashlib.sha256(raw).hexdigest()

class Parse(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.blocks = []      # khối thân bài
        s.notes = {}       # số chú thích -> {vi, italic}
        s.cur = None; s.ital = 0; s.istart = 0
        s.div = 0; s.fn_div = None; s.fn_n = None
        s.anchor = None; s.in_ref = False; s.in_fnmark = False
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag in ('p','h1','h2','h3','h4','div'): s.flush()
        if tag == 'div':
            s.div += 1
            if a.get('id', '').startswith('ftn'):
                s.fn_div = s.div; s.fn_n = int(a['id'][3:])
        elif tag == 'a' and a.get('name', '') and not a['name'].startswith('_ftn'):
            s.anchor = a['name']
        elif tag in ('p', 'h1', 'h2', 'h3', 'h4'):
            s.cur = {'tag': tag, 'cls': a.get('class', ''), 'align': a.get('align', ''),
                     't': '', 'ital': [], 'fn': [], 'anchor': s.anchor}
            s.anchor = None
        elif tag == 'span' and 'FormatItalic' in a.get('class', ''):
            s.ital += 1
            if s.ital == 1 and s.cur is not None: s.istart = len(s.cur['t'])
        elif tag == 'a' and a.get('name', '').startswith('_ftnref') and s.cur is not None:
            s.in_ref = True; n = int(a['name'][7:]); s.cur['fn'].append(n)
        elif tag == 'a' and a.get('name', '').startswith('_ftn'):
            s.in_fnmark = True  # dấu [n] đầu chú thích: không đưa vào lời chú thích
            s.fn_n = int(a['name'][4:])  # số lấy từ neo (nguồn có chỗ hai chú thích chung một div)
            if s.cur is not None: s.cur['fnote'] = True
    def handle_endtag(s, tag):
        if tag == 'span' and s.ital and s.cur is not None:
            s.ital -= 1
            if s.ital == 0:
                w = norm(s.cur['t'][s.istart:])
                if w: s.cur['ital'].append(w)
        elif tag == 'a':
            s.in_ref = False; s.in_fnmark = False
        elif tag == 'div':
            s.flush()
            if s.fn_div == s.div: s.fn_div = None; s.fn_n = None
            s.div -= 1
        elif tag in ('p', 'h1', 'h2', 'h3', 'h4') and s.cur is not None:
            s.flush()
    def flush(s):
        # chốt khối đang mở (nguồn có chỗ không đóng thẻ </p>)
        if s.cur is None: return
        b = s.cur; s.cur = None
        if b.get('fnote') or s.fn_n is not None and s.fn_div is not None:
            n = s.fn_n; t = norm(b['t'])
            if t:
                old = s.notes.get(n)
                s.notes[n] = {'vi': (old['vi'] + ' ' + t) if old else t,
                              'italic': (old['italic'] if old else []) + [norm(x) for x in b['ital']]}
        else:
            b['t'] = norm(b['t'])
            if b['t']: s.blocks.append(b)
    def handle_data(s, d):
        if s.cur is None or s.in_fnmark: return
        s.cur['t'] += d

def parse_file(path):
    text, sha = decode(path)
    p = Parse(); p.feed(text); p.flush()
    return p, sha

def kind_of(b):
    if b['tag'] in ('h1', 'h2', 'h3', 'h4'): return 'heading'
    if 'Center' in b['cls'] or b['align'] == 'center': return 'center'
    return 'body'

def split_bai(blocks):
    """Trả về danh sách (chỉ số đầu, chỉ số cuối) của từng bài: từ h3 có số đến trước h3 có số kế hoặc h2 kế."""
    starts = [i for i, b in enumerate(blocks) if b['tag'] == 'h3' and BAI.match(b['t'])]
    out = []
    for k, i in enumerate(starts):
        j = len(blocks)
        for m in range(i + 1, len(blocks)):
            if blocks[m]['tag'] in ('h1', 'h2') or (blocks[m]['tag'] == 'h3' and BAI.match(blocks[m]['t'])):
                j = m; break
        out.append((i, j))
    return out

def units_of(blocks, notes):
    units, used = [], []
    for n, b in enumerate(blocks, 1):
        u = {'n': n, 'kind': kind_of(b), 'vi': b['t']}
        if b['ital']: u['italic'] = b['ital']
        m = re.match(r'^(\d+)\.\s', b['t'])
        if m and u['kind'] == 'body': u['para_no'] = int(m.group(1))
        if b['fn']:
            u['footnotes'] = b['fn']; used += b['fn']
        units.append(u)
    fn = [dict(n=k, **notes[k]) for k in sorted(set(used)) if k in notes]
    missing = sorted(set(used) - set(notes))
    return units, fn, missing

if __name__ == '__main__':
    p, sha = parse_file(sys.argv[1])
    print(sha, len(p.blocks), 'khối;', len(p.notes), 'chú thích')
    for i, j in split_bai(p.blocks):
        print(p.blocks[i]['t'][:60], j - i)
