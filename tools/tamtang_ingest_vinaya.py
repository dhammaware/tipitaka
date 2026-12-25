# Nạp Tạng Luật tập 1–3 (bản gốc ở source/raw) thành các tệp JSON theo bài, dạng cột Việt, chưa ghép Pāli.
# Quy tắc: giữ nguyên lời dịch; chỉ sửa lỗi kỹ thuật: thêm dấu cách vào chỗ dính chữ rõ ràng (tự động) và các chỗ ở tech-fixes.json (thư ngài Indacanda 21/12/2026); mọi chỗ ghi ở fixes;
# bỏ thanh điều hướng của trang (không phải lời dịch), ghi từng chuỗi bỏ ở NAV-DROPPED.md; không thêm số hay ký hiệu.
import os, re, sys, json, glob, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_vinaya_convert as c
import tamtang_space_fixes as sf
import tamtang_pdf_text as pdf_text
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet')
RAW = os.path.join(ROOT, 'source', 'raw', 'VHoc')
BASE = 'https://www.tamtangpaliviet.net/VHoc/'
NAV = {'Trang Chính', 'Trang Các Bản Dịch Mới', 'Font VU-Times', '<Mục Lục><Đầu Trang>'}
STRIP = re.compile(r'^\|( \d\d \|)+$')           # dải "| 00 | 01 | ..." chuyển giữa các tệp
WORK = {1: 'Phân Tích Giới Tỳ Khưu, tập I (Pārājikapāḷi)', 2: 'Phân Tích Giới Tỳ Khưu, tập II', 3: 'Phân Tích Giới Tỳ Khưu Ni'}
PREFIX = {1: 'bu-vb', 2: 'bu-vb', 3: 'bi-vb'}
EXISTING = {'bu-vb-4-2': 'bu-vb-ay2'}            # bài mẫu đã duyệt giữ mã cũ, không nạp lại
DATE = '2026-12-20'  # ngày nạp gốc
TECH = json.load(open(os.path.join(ROOT, 'tech-fixes.json'), encoding='utf-8'))['fixes']

def is_nav(b): return b['t'] in NAV or bool(STRIP.match(b['t']))

def pieces(blocks, is_front):
    """Chia các khối đã giữ thành các bài: dãy tiêu đề h1/h2 đứng liền nhau hoặc h3 có số mở một bài mới."""
    if is_front: return [list(range(len(blocks)))]
    starts = []
    for i, b in enumerate(blocks):
        prev = blocks[i - 1]['tag'] if i else None
        if i == 0: starts.append(i)
        elif b['tag'] in ('h1', 'h2') and prev not in ('h1', 'h2'): starts.append(i)
        elif b['tag'] == 'h3' and c.BAI.match(b['t']) and prev not in ('h1', 'h2'): starts.append(i)
    starts.append(len(blocks))
    return [list(range(a, z)) for a, z in zip(starts, starts[1:])]

def piece_id(prefix, vol, fno, k, blocks, front):
    if front: return '%s-front%s' % (prefix, '' if vol == 3 else '-v%d' % vol)
    nums = [b for b in blocks if b['tag'] == 'h3' and c.BAI.match(b['t'])] or [b for b in blocks if re.match(r'^\d+\.', b['t']) and b['tag'] in ('h2', 'h3')]
    if nums: return prefix + '-' + '-'.join(re.findall(r'\d+', re.match(r'^[\d.\s]+', nums[0]['t']).group(0)))
    return '%s-v%d-f%s-p%d' % (prefix, vol, fno, k)

def fix_text(t):
    """Thêm một dấu cách vào mọi chỗ dính chữ rõ ràng; trả (chữ mới, danh sách (trước, sau))."""
    out = []; pos = 0; res = ''
    for m in sf.cands(t):
        a = m.start() + 2   # sau dấu câu
        w0 = t.rfind(' ', 0, m.start()) + 1; w1 = t.find(' ', m.end()); w1 = len(t) if w1 < 0 else w1
        pw = t.rfind(' ', 0, max(w0 - 1, 0)) + 1; nw = t.find(' ', w1 + 1); nw = len(t) if nw < 0 else nw
        before = t[pw:nw]; after = t[pw:a] + ' ' + t[a:nw]
        out.append((before, after)); res += t[pos:a] + ' '; pos = a
    return res + t[pos:], out

def apply_tech(pid, units):
    """Sửa lỗi kỹ thuật đã duyệt (tech-fixes.json): thay đúng một chỗ trong khối; chữ nghiêng đổi theo nếu chứa chỗ ấy."""
    res = []
    for t in TECH:
        if t['id'] != pid: continue
        u = next(x for x in units if x['n'] == t['unit'])
        assert u['vi'].count(t['find']) == 1, ('tech-fixes không duy nhất', pid, t['unit'], t['find'])
        s = u['vi'].find(t['find'])
        before = sf.context(u['vi'], s, s + len(t['find']))
        u['vi'] = u['vi'].replace(t['find'], t['replace'], 1)
        after = sf.context(u['vi'], s, s + len(t['replace']))
        if u.get('italic'): u['italic'] = [i.replace(t['find'], t['replace']) for i in u['italic']]
        res.append({'unit': t['unit'], 'kind': t['kind'], 'before': before, 'after': after, 'find': t['find'], 'replace': t['replace'],
                    'note': t['note'], 'date': t['date']})
    return res

def build(vol, fno, f, relpath, sha, p, idx, front):
    blocks = [p.blocks[i] for i in idx]
    pid = piece_id(PREFIX[vol], vol, fno, 0, blocks, front)
    units, fn, miss = c.units_of(blocks, p.notes); assert not miss, (pid, miss)
    fixes = []
    for u in units:
        new, ch = fix_text(u['vi'])
        if ch:
            for before, after in ch:
                fixes.append({'unit': u['n'], 'kind': 'missing_space', 'before': before, 'after': after,
                              'note': 'Nguồn gõ dính chữ; thêm một dấu cách, không đổi chữ nào.', 'date': DATE})
            u['vi'] = new
            # chữ nghiêng là đoạn con của lời: thêm dấu cách tương ứng nếu chỗ dính nằm trong đó
            u['italic'] = [fix_text(it)[0] for it in u.get('italic', [])] if u.get('italic') else None
            if u['italic'] is None: del u['italic']
        u.setdefault('pali_ids', []); u['align'] = {'method': 'none', 'level': 'none', 'checked': False}
        u['section'] = 0
    fixes += apply_tech(pid, units)
    from_pdf = pdf_text.apply(pid, units, fn)
    anchor = next((b['anchor'] for b in blocks if b['anchor']), None)
    title = next((b['t'] for b in blocks if b['tag'] == 'h3' and c.BAI.match(b['t'])), None) or \
        next((b['t'] for b in blocks if b['tag'] in ('h3', 'h2', 'h1') and re.match(r'^\d', b['t'])), blocks[0]['t'])
    doc = {'schema': 2, 'id': pid, 'pitaka': 'vinaya', 'title_pali': None, 'title_vi': title,
           'translation': {'translator': 'Tỳ khưu Indacanda', 'work': WORK[vol], 'volume': vol,
                           'source_url': BASE + relpath, 'source_anchor': anchor, 'retrieved': DATE,
                           'source_file_sha256': sha, 'consent': {'date': '2026-12-19', 'note': 'data/tamtangpaliviet/LICENSE-NOTE.md'},
                           'verbatim': True,
                           'normalised': 'Bỏ thẻ trình bày (phông VU Times, căn lề); mã số HTML đổi thành chữ Unicode; khoảng trắng liền nhau gộp một dấu cách; bỏ thanh điều hướng của trang (xem NAV-DROPPED.md). Không sửa chữ. Chỗ dính chữ rõ ràng chỉ được thêm một dấu cách (xem fixes); tệp HTML gốc trong source/raw giữ nguyên.',
                           'fixes': fixes, **({'pdf_text': from_pdf} if from_pdf else {})},
           'pali_source': None, 'units': units, 'footnotes': fn, 'status': 'draft', 'sections': []}
    return doc

def run():
    docs = []; dropped = {}; cover = []
    for f in sorted(glob.glob(os.path.join(RAW, '0[123]', '*.htm*'))):
        rel = os.path.relpath(f, RAW).replace(os.sep, '/'); vol = int(rel[1]); fno = os.path.basename(f)[3:5]
        front = fno == '00'
        p, sha = c.parse_file(f); b = p.blocks
        keep = []; first_head = next((i for i, x in enumerate(b) if x['tag'] in ('h1', 'h2', 'h3', 'h4')), 0)
        for i, x in enumerate(b):
            drop = is_nav(x) or (not front and i < first_head)   # đầu tệp lặp lại tên tập (không phải lời dịch của bài)
            if drop: dropped.setdefault(x['t'], []).append(rel)
            else: keep.append(x)
        p.blocks = keep
        total = 0
        for idx in pieces(keep, front):
            d = build(vol, fno, f, rel, sha, p, idx, front); total += len(d['units']); docs.append(d)
        cover.append((rel, len(b), len(b) - len(keep), total))
        assert len(keep) == total, rel
    seen = {}; notes = []
    for d in docs:
        if d['id'] in seen:                      # nguồn đánh số trùng: bài sau thêm hậu tố -b (ghi ở SOURCE-ERRORS.md)
            notes.append((d['id'], d['title_vi'])); d['id'] += '-b'
        seen[d['id']] = 1
    assert len(seen) == len(docs)
    docs = [d for d in docs if d['id'] not in EXISTING]
    return docs, dropped, cover, notes

def write_all(docs, dropped):
    out = os.path.join(ROOT, 'vinaya')
    for d in docs:
        with open(os.path.join(out, d['id'] + '.json'), 'w', encoding='utf-8') as fh:
            json.dump(d, fh, ensure_ascii=False, indent=1); fh.write('\n')
    lines = ['# Chuỗi điều hướng của trang nguồn đã bỏ khi nạp (không phải lời dịch)', '',
             'Các dòng này là thanh liên kết và dải số tệp của trang `tamtangpaliviet.net`, lặp lại ở nhiều tệp; đầu mỗi tệp còn có phần tên tập lặp lại (trước tiêu đề đầu tiên). Lời dịch, chú thích, mục lục và lời giới thiệu giữ nguyên. Tệp HTML gốc ở `source/raw/` còn đủ.', '',
             '| Chuỗi | Số lần bỏ |', '|---|---|']
    for t, fs in sorted(dropped.items(), key=lambda kv: -len(kv[1])):
        lines.append('| `%s` | %d |' % (t.replace('|', '\\|')[:80], len(fs)))
    open(os.path.join(ROOT, 'NAV-DROPPED.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    docs, dropped, cover, notes = run()
    print(len(docs), 'bài mới (chưa kể bài mẫu);', sum(len(d['units']) for d in docs), 'khối;',
          sum(len(d['translation']['fixes']) for d in docs), 'chỗ sửa kỹ thuật;', 'số tiêu đề trùng:', notes)
    for r in cover: print(r)
    if '--write' in sys.argv: write_all(docs, dropped); print('đã ghi')
