# Ghi người duyệt và ngày duyệt cho từng cặp Việt–Pāli của một bài; không bao giờ đụng lời dịch (`vi`).
# Dùng:
#   python3 tools/tamtang_review.py status  <bài.json>
#   python3 tools/tamtang_review.py approve <bài.json> --reviewer "<tên>" --units 5-10,29 [--date YYYY-MM-DD]
#   python3 tools/tamtang_review.py revoke  <bài.json> --units 29
#   python3 tools/tamtang_review.py check   <bài.json> [--pali <tệp Pāli bilara>]
# Quy tắc: khối có align.level = "none" (dòng trình bày như --ooOoo--) không có cặp để duyệt nên không bắt buộc.
# status chỉ lên "verified" khi mọi khối bắt buộc đã checked; thu hồi một khối thì verified xuống "aligned".
import argparse, datetime, json, sys

def load(p): return json.load(open(p, encoding='utf-8'))

def save(p, d):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1); f.write('\n')

def parse_units(spec, doc):
    have = {u['n'] for u in doc['units']}
    out = set()
    for part in spec.split(','):
        part = part.strip()
        if not part: continue
        a, _, b = part.partition('-')
        lo, hi = int(a), int(b or a)
        if lo > hi: sys.exit('Khoảng khối sai: ' + part)
        out.update(range(lo, hi + 1))
    miss = sorted(out - have)
    if miss: sys.exit('Không có khối: %s' % miss)
    return out

def required(doc): return [u for u in doc['units'] if u['align']['level'] != 'none']

def refresh_status(doc):
    # chỉ chạm status ở hai chiều: lên verified khi đủ, xuống aligned khi đang verified mà thiếu
    done = all(u['align']['checked'] for u in required(doc))
    if done: doc['status'] = 'verified'
    elif doc['status'] == 'verified': doc['status'] = 'aligned'

def vi_snapshot(doc): return [u['vi'] for u in doc['units']]

def problems(doc, pali=None):
    errs = []
    for u in doc['units']:
        a = u['align']
        if a['checked'] and not (a.get('reviewer') and a.get('checked_at')):
            errs.append('khối %d: checked = true nhưng thiếu reviewer hoặc checked_at' % u['n'])
        if not a['checked'] and (a.get('reviewer') or a.get('checked_at')):
            errs.append('khối %d: chưa checked mà còn reviewer hoặc checked_at' % u['n'])
        if a['level'] != 'none' and not u['pali_ids']:
            errs.append('khối %d: level %s nhưng pali_ids trống' % (u['n'], a['level']))
        if a['level'] == 'none' and (u['pali_ids'] or a['checked']):
            errs.append('khối %d: level none không được có pali_ids hoặc checked' % u['n'])
    if doc['status'] == 'verified' and not all(u['align']['checked'] for u in required(doc)):
        errs.append('status = verified nhưng còn khối chưa duyệt')
    if doc['status'] != 'verified' and required(doc) and all(u['align']['checked'] for u in required(doc)):
        errs.append('mọi khối đã duyệt nhưng status chưa là verified (chạy approve để cập nhật)')
    if pali:
        ids = set(pali)
        for u in doc['units']:
            for i in u['pali_ids']:
                if i not in ids: errs.append('khối %d: mã câu Pāli không có: %s' % (u['n'], i))
    return errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['status', 'approve', 'revoke', 'check'])
    ap.add_argument('file')
    ap.add_argument('--reviewer'); ap.add_argument('--units'); ap.add_argument('--date')
    ap.add_argument('--pali')
    a = ap.parse_args()
    doc = load(a.file)
    if a.cmd == 'status':
        req = required(doc); n = sum(1 for u in req if u['align']['checked'])
        print('status: %s | đã duyệt %d/%d khối bắt buộc | khối không cần duyệt: %d' % (doc['status'], n, len(req), len(doc['units']) - len(req)))
        left = [u['n'] for u in req if not u['align']['checked']]
        if left: print('chưa duyệt:', ','.join(map(str, left)))
        return
    if a.cmd == 'check':
        pl = load(a.pali) if a.pali else None
        if pl and 'segments' in pl: pl = pl['segments']  # tệp Pāli trong kho có lớp bọc; tệp bilara gốc thì không
        errs = problems(doc, pl)
        print('\n'.join(errs) if errs else 'không có lỗi')
        sys.exit(1 if errs else 0)
    if not a.units: sys.exit('Cần --units')
    sel = parse_units(a.units, doc); before = vi_snapshot(doc)
    if a.cmd == 'approve':
        if not (a.reviewer and a.reviewer.strip()): sys.exit('Cần --reviewer')
        date = a.date or datetime.date.today().isoformat()
        datetime.date.fromisoformat(date)  # sai dạng thì dừng
        for u in doc['units']:
            if u['n'] not in sel: continue
            if u['align']['level'] == 'none': sys.exit('Khối %d không có cặp để duyệt (level none)' % u['n'])
            if not u['pali_ids']: sys.exit('Khối %d chưa có pali_ids' % u['n'])
            u['align'].update(checked=True, reviewer=a.reviewer.strip(), checked_at=date)
    else:
        for u in doc['units']:
            if u['n'] in sel: u['align'].update(checked=False, reviewer=None, checked_at=None)
    refresh_status(doc)
    if vi_snapshot(doc) != before: sys.exit('Lỗi nội bộ: lời dịch bị đổi, không ghi')
    save(a.file, doc)
    print('đã cập nhật %d khối; status: %s' % (len(sel), doc['status']))

main()
