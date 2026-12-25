# So trọn văn bản một tập đã nạp từ HTML với tệp PDF song ngữ của Tỳ khưu Indacanda. PDF là chuẩn (sổ lệch PDF-DIFF.md lưu ở kho docs).
# Dùng: python3 -I tools/tamtang_pdf_diff.py <tập: 1|2|3|28|30a|30b|31a|31b> <tệp.pdf>
# Chỉ in chỗ lệch để người xem, không sửa dữ liệu. Tệp PDF không đưa vào kho. Cần pdftotext và diff.
# Phần đầu sách và phụ chú cuối sách không so trọn vì thứ tự hai bản khác nhau.
import collections, glob, json, os, re, subprocess, sys, tempfile, unicodedata

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet')
VI = set('ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệịỉọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹĂÂĐÊÔƠƯ')
TOK = re.compile(r'[^\W\d_]+|\d+|[^\w\s]')
HEAD = re.compile(r'\s*(Phân Tích Giới|Tiểu Bộ Kinh)')
KN = {'khp': 0, 'dhp': 1, 'ud': 2, 'iti': 3}


def nfc(s): return unicodedata.normalize('NFC', s).replace('Ð', 'Đ')


def natural(s): return [(0, int(x)) if x.isdigit() else (1, x) for x in re.split(r'(\d+)', s) if x]


def simplify(t):
    # Bỏ những khác biệt trình bày: dấu [*], "―nt―" viết tắt của "―(như trên)―", kiểu gạch và ba chấm.
    t = re.sub(r'\[\s*\*\s*\]|\*|\xad', '', t)
    t = re.sub(r'[―—–-]+\s*nt\s*[―—–-]+|[―—–-]*\s*\(\s*(?:như\s+trên|nt)\s*\.?\s*\)\s*[―—–-]*', ' ( như trên) ', t, flags=re.I)
    t = re.sub(r'\s*(…|\.\s?\.\s?\.)', ' ELIP ', t)
    return re.sub('[–—―‒]', '-', t).replace('’', "'").replace('‘', "'")


def tokens(t, meta):
    for m in TOK.finditer(t):
        s, k = m[0], m.start()
        if s == '-': continue
        if s in ',.;:?!)”' and k and t[k - 1].isspace() and t[k - 1] != '\n': s = '␣' + s   # dấu cách thừa trước dấu câu
        yield (s, meta, t, k)


def html_text(d):
    # Trả khối về chữ của HTML gốc (đảo các chỗ đã sửa).
    fx = collections.defaultdict(list)
    for x in d['translation'].get('fixes', []): fx[x['unit']].append(x)
    for u in d['units']:
        t = u.get('vi') or ''
        for x in reversed(fx[u['n']]):
            if x.get('after') and x['after'] in t: t = t.replace(x['after'], x['before'], 1)
        yield u['n'], re.sub(r'\s*\[\d+\]', '', nfc(t))


def html_tokens(vol):
    ds = [json.load(open(f, encoding='utf-8')) for s in ('vinaya', 'khuddaka') for f in glob.glob(os.path.join(D, s, '*.json'))]
    ds = [d for d in ds if str(d['translation']['volume']) == vol and 'front' not in d['id'] and not re.search(r'-f\d\d-', d['id'])]
    if not ds: raise SystemExit('Không có bài nào của tập ' + vol)
    ds.sort(key=lambda d: (KN.get(d['id'].split('-')[1], 0), natural({'bu-vb-ay2': 'bu-vb-4-2'}.get(d['id'], d['id']))))
    return [k for d in ds for n, t in html_text(d) for k in tokens(simplify(t), (d['id'], n))]


def note_text(vol):
    # Chữ của mọi chú thích đã nạp, viết liền, để nhận ra chú thích cuối trang của PDF.
    out = []
    for s in ('vinaya', 'khuddaka'):
        for f in glob.glob(os.path.join(D, s, '*.json')):
            d = json.load(open(f, encoding='utf-8'))
            if str(d['translation']['volume']) == vol: out += [nfc(n['vi']) for n in d.get('footnotes') or []]
    return ''.join(m[0].lower() for t in out for m in re.finditer(r'[^\W\d_]+', t))


def pdf_tokens(path):
    raw = subprocess.run(['pdftotext', path, '-'], capture_output=True, text=True, check=True).stdout.split('\f')
    out = []
    for pg, p in enumerate(raw, 1):
        p = nfc(p); letters = sum(c.isalpha() for c in p)
        if letters < 41 or sum(c in VI for c in p) / letters < 0.08: continue   # trang Pāli
        L = p.split('\n'); ne = [i for i, l in enumerate(L) if l.strip()]
        if any(HEAD.match(L[i]) for i in ne[:2]):
            for i in ne[:2]: L[i] = ''
        out += tokens(simplify('\n'.join(L)), pg)
    return out


def hunks(H, Q):
    with tempfile.TemporaryDirectory() as tmp:
        fs = [os.path.join(tmp, x) for x in 'ab']
        for f, S in zip(fs, (H, Q)): open(f, 'w', encoding='utf-8').write('\n'.join(x[0].lower() for x in S) + '\n')
        r = subprocess.run(['diff', '-d'] + fs, capture_output=True, text=True).stdout
    for m in re.finditer(r'^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$', r, re.M):
        a1, a2, c, b1, b2 = int(m[1]), int(m[2] or m[1]), m[3], int(m[4]), int(m[5] or m[4])
        yield ((a1, a1) if c == 'a' else (a1 - 1, a2)), ((b1, b1) if c == 'd' else (b1 - 1, b2))


def differences(H, Q, notes=''):
    low = lambda S: [x[0].lower() for x in S]
    for a, b in hunks(H, Q):
        h, p = low(H[a[0]:a[1]]), low(Q[b[0]:b[1]])
        if h == [x for x in p if not x.isdigit() and x not in '[]:']: continue      # số chú thích, số kệ, dấu ":" tiêu đề
        if not h and len(p) >= 12:
            # Đoạn dài chỉ có ở PDF: thường là chú thích cuối trang, đôi khi là lời HTML bỏ sót (chín kệ 326 đến 334 Trưởng Lão Ni Kệ).
            w = [x for x in p if x[0].isalpha()]
            if sum(''.join(w[k:k + 4]) not in notes for k in range(len(w) - 3)) < 8: continue
        if h and ''.join(h) == ''.join(p) and '-' in H[a[0]][2][H[a[0]][3]:H[a[1] - 1][3] + 12]: continue   # gạch nối cuối dòng
        ctx = lambda S, r: ' '.join(x[0] for x in S[max(0, r[0] - 6):r[0]]) + ' [' + ' '.join(x[0] for x in S[r[0]:r[1]])[:300] + '] ' + ' '.join(x[0] for x in S[r[1]:r[1] + 4])
        i = H[min(a[0], len(H) - 1)][1]
        yield i[0], i[1], Q[min(b[0], len(Q) - 1)][1], ctx(H, a), ctx(Q, b)


if __name__ == '__main__':
    if len(sys.argv) != 3: raise SystemExit('Dùng: python3 -I tools/tamtang_pdf_diff.py <tập> <tệp.pdf>')
    H, Q = html_tokens(sys.argv[1]), pdf_tokens(sys.argv[2]); n = 0
    for i, u, pg, h, p in differences(H, Q, note_text(sys.argv[1])):
        n += 1; print('%s · %d | trang tệp %d\n  HTML: %s\n  PDF : %s' % (i, u, pg, h, p))
    print('%d chỗ lệch; %d chữ và dấu ở HTML' % (n, len(H)))
