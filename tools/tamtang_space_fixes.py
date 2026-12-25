# Danh sách chỗ thiếu dấu cách đã sửa kỹ thuật (quy tắc Sư dặn 20/12/2026).
# Dùng: python3 tools/tamtang_space_fixes.py check <bài.json>   (kiểm; có chỗ chưa ghi thì lỗi)
#       python3 tools/tamtang_space_fixes.py report <bài.json>  (in bảng markdown để báo ngài Indacanda)
# Quy tắc: chỉ thêm đúng MỘT dấu cách vào chỗ dính chữ rõ ràng; tệp HTML gốc trong source/ giữ nguyên;
# mọi chỗ sửa ghi ở translation.fixes của bài và ở Nhật ký nạp của LICENSE-NOTE.md.
import html, json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# chữ thường + dấu câu + chữ HOA liền nhau (không phải chữ viết tắt như "v.v.")
CAND = re.compile(r'[a-zà-ỹ][.;:!?][A-ZÀ-Ỹ]')

def is_abbrev(text, m):
    # chữ viết tắt như "Vin.A. iii" hoặc "Sđd.": không phải lỗi dính chữ
    a = text[:m.start() + 1]
    if m.group(0)[1] == '.' and re.search(r'(?:^|[\s(\[])[A-ZĐ][a-zà-ỹđ]{0,3}$', a): return True
    return m.end() < len(text) and text[m.end()] == '.'

def cands(text):
    return [m for m in CAND.finditer(text) if not is_abbrev(text, m)]

def context(text, start, end, cap=260):
    """Ngữ cảnh đủ cụm để người đọc biết chỗ nào: cả câu chứa chỗ [start, end) (từ sau dấu chấm câu trước đến hết câu ấy),
    cắt theo ranh giới chữ; khối ngắn thì lấy cả khối; câu quá dài thì lấy khoảng hai bên theo chữ."""
    a = max(text.rfind('. ', 0, start), text.rfind('? ', 0, start), text.rfind('! ', 0, start), text.rfind('; ', 0, start))
    a = 0 if a < 0 else a + 2
    ends = [i for i in (text.find('. ', end), text.find('? ', end), text.find('! ', end), text.find('; ', end)) if i >= 0]
    b = (min(ends) + 1) if ends else len(text)
    if b - a > cap:
        a = text.rfind(' ', 0, max(start - 90, 0)) + 1 if start > 90 else 0
        b = text.find(' ', min(end + 90, len(text))); b = len(text) if b < 0 else b
    return text[a:b].strip()

def src_text(path):
    s = open(path, encoding='utf-8').read()
    return html.unescape(' '.join(re.sub(r'<[^>]+>', '', s).split()))

def check(doc):
    errs = []; fixes = [f for f in doc['translation'].get('fixes', []) if f.get('kind', 'missing_space') == 'missing_space']  # chỉ kiểm chỗ thêm dấu cách
    units = {u['n']: u for u in doc['units']}
    srcp = os.path.join(ROOT, 'data/tamtangpaliviet/source', os.path.basename(doc['translation']['source_url']).replace('.htm', '.htm'))
    src = src_text(srcp) if os.path.exists(srcp) else None
    for f in fixes:
        u = units.get(f['unit'])
        if not u: errs.append('khối %s không có' % f['unit']); continue
        if f['after'] not in u['vi']: errs.append('khối %d: chưa thấy "%s" trong lời dịch' % (f['unit'], f['after']))
        if f['before'] in u['vi']: errs.append('khối %d: còn "%s"' % (f['unit'], f['before']))
        if re.sub(r'\s+', ' ', f['after']).replace('. ', '.', 1) != f['before'] and f['after'].replace(' ', '') != f['before'].replace(' ', ''):
            errs.append('khối %d: chỗ sửa không chỉ là thêm dấu cách' % f['unit'])
        if src is not None and f['before'] not in src: errs.append('khối %d: nguồn HTML không có "%s"' % (f['unit'], f['before']))
    known = {f['after'] for f in fixes}
    for u in doc['units']:
        for m in cands(u['vi']):
            ctx = u['vi'][max(0, m.start() - 8):m.end() + 6]
            if not any(a in u['vi'] for a in known if a.replace(' ', '') in ctx.replace(' ', '')):
                errs.append('khối %d: nghi thiếu dấu cách chưa ghi: "%s"' % (u['n'], ctx))
    return errs

def report(doc):
    t = doc['translation']; out = ['| Bài | Khối | Nguồn | Trước | Sau | Ngày sửa |', '|---|---|---|---|---|---|']
    for f in [f for f in t.get('fixes', []) if f.get('kind', 'missing_space') == 'missing_space']:
        out.append('| %s | %d | %s#%s | `%s` | `%s` | %s |' % (doc['id'], f['unit'], t['source_url'], t.get('source_anchor', ''), f['before'], f['after'], f['date']))
    return '\n'.join(out)

if __name__ == '__main__':
    cmd, path = sys.argv[1], sys.argv[2]
    doc = json.load(open(path, encoding='utf-8'))
    if cmd == 'report': print(report(doc))
    else:
        e = check(doc); print('\n'.join(e) if e else 'không có lỗi'); sys.exit(1 if e else 0)
