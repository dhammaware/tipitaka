# Đưa chữ của bản PDF vào dữ liệu nạp từ HTML (data/tamtangpaliviet/pdf-text.json). Bộ nạp Luật và Tiểu Bộ dùng chung.
# Ghi riêng ở translation.pdf_text, không lẫn với fixes: fixes là lỗi gõ đã sửa, còn đây là lời của dịch giả ở bản cuối cùng.
import json
import os
import re

import tamtang_space_fixes as sf

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet')
CHANGES_PATH = os.path.join(DATA, 'pdf-text.json')
# Kho công khai không có pdf-text.json: nạp mô-đun vẫn được để dựng trang, còn nạp lại bản dịch thì apply() dừng.
CHANGES = None
if os.path.exists(CHANGES_PATH):
    with open(CHANGES_PATH, encoding='utf-8') as f:
        CHANGES = json.load(f)['changes']


def renumber(units):
    for k, u in enumerate(units, 1):
        u['n'] = k


def remove(text_id, units, footnotes, c):
    """Bỏ trọn một khối mà PDF không có."""
    at = next((k for k, u in enumerate(units) if u['n'] == c['unit'] and u['vi'] == c['remove']), None)
    if at is None or units[at].get('footnotes'):
        raise SystemExit('khối cần bỏ theo PDF không khớp: %s %s' % (text_id, c['unit']))
    del units[at]
    renumber(units)
    return {'row': c['row'], 'unit': c['unit'], 'page': c['page'], 'removed': c['remove']}


def insert(text_id, units, footnotes, c):
    """Thêm các kệ mà HTML bỏ sót, sau kệ after_verse; kệ sau đó phải nối đúng số."""
    at = next(k for k, u in enumerate(units) if u.get('verse_no') == c['after_verse'])
    first, last = (int(re.match(r'(\d+)\. ', c['insert'][k]).group(1)) for k in (0, -1))
    if (first, len(c['insert']), units[at + 1].get('verse_no')) != (c['after_verse'] + 1, last - first + 1, last + 1):
        raise SystemExit('các kệ thêm theo PDF không nối số: ' + text_id)
    new = []
    for k, vi in enumerate(c['insert']):
        unit = {'n': 0, 'kind': units[at]['kind'], 'vi': vi, 'verse_no': first + k}
        refs = [int(n) for n in re.findall(r'\[(\d+)\]', vi)]
        if refs:
            unit['footnotes'] = refs
        unit.update(pali_ids=[], align={'method': 'none', 'level': 'none', 'checked': False}, section=0)
        new.append(unit)
    refs = [n for u in new for n in u.get('footnotes', [])]
    if refs != [f['n'] for f in c['footnotes']] or footnotes and min(refs, default=0) != footnotes[-1]['n'] + 1:
        raise SystemExit('chú thích của các kệ thêm theo PDF không khớp: ' + text_id)
    units[at + 1:at + 1] = new
    renumber(units)
    footnotes += [{'n': f['n'], 'vi': f['vi'], 'italic': f.get('italic', [])} for f in c['footnotes']]
    return {'row': c['row'], 'unit': at + 2, 'page': c['page'], 'inserted_verses': [first, last], 'inserted_footnotes': refs}


def apply(text_id, units, footnotes, changes=None):
    """Thay chữ tại chỗ; trả về danh sách trước và sau. Số lần tìm thấy phải đúng như đã ghi."""
    if changes is None:
        if CHANGES is None:
            raise SystemExit('thiếu pdf-text.json: không nạp lại bản dịch ở kho này')
        changes = CHANGES
    done = []
    for c in changes:
        if c['id'] != text_id:
            continue
        if 'remove' in c or 'insert' in c:
            done.append((remove if 'remove' in c else insert)(text_id, units, footnotes, c))
            continue
        note = int(c['unit'][2:]) if isinstance(c['unit'], str) else None
        target = next(x for x in (units if note is None else footnotes) if x['n'] == (c['unit'] if note is None else note))
        old = target['vi']
        if old.count(c['find']) != c.get('times', 1):
            raise SystemExit('chỗ theo PDF không khớp: %s %s %s' % (text_id, c['unit'], c['find']))
        at = old.index(c['find'])
        target['vi'] = old.replace(c['find'], c['replace'])
        for key in ('lines', 'italic'):
            if key in target:
                target[key] = [x.replace(c['find'], c['replace']) for x in target[key]]
        # Số chú thích lạc mất ngoặc vuông ở HTML: ghi thêm để trang nối được tới chú thích.
        added = [int(n) for n in re.findall(r'\[(\d+)\]', c['replace']) if '[%s]' % n not in c['find']]
        if added:
            if not all(any(f['n'] == n for f in footnotes) for n in added):
                raise SystemExit('không có chú thích %s ở %s' % (added, text_id))
            target['footnotes'] = target.get('footnotes', []) + added
        done.append({'row': c['row'], 'unit': c['unit'], 'page': c['page'], 'before': sf.context(old, at, at + len(c['find'])),
                     'after': sf.context(target['vi'], at, at + len(c['replace'])), 'find': c['find'], 'replace': c['replace'],
                     **({'times': c['times']} if 'times' in c else {})})
    return done
