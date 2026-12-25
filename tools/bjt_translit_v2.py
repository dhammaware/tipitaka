# Bảng chuyển chữ Sinhala sang La-tinh bản 2 (bjt-translit-v2): bảng v1 cộng các chữ chỉ gặp trong chú thích của nguồn
# (từ Sanskrit và vài câu tiếng Sinhala). Thân kinh không có chữ nào trong phần thêm này.
# Bảng v1 (bjt_translit.py) giữ nguyên, nên các bài đã nạp không phải dựng lại. Chuỗi nào v1 nhận thì v2 cho kết quả giống hệt.
# Cách viết phần thêm theo ISO 15919 / IAST; vẫn chuyển máy móc từng chữ, không sửa, không đoán.
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit as V1

TABLE_VERSION = 'bjt-translit-v2'
UnmappedChar = V1.UnmappedChar

EXTRA_CONSONANTS = {
    'ශ': 'ś', 'ෂ': 'ṣ', 'ඥ': 'jñ',
    'ඟ': 'n\u0306g', 'ඬ': 'n\u0306ḍ', 'ඳ': 'n\u0306d',  # phụ âm mũi hoá của tiếng Sinhala
}
EXTRA_INDEPENDENT = {'ඇ': 'æ', 'ඒ': 'ē', 'ඕ': 'ō'}
EXTRA_SIGNS = {'ෘ': 'ṛ', 'ෛ': 'ai', 'ෞ': 'au', 'ෝ': 'ō', 'ෟ': 'l\u0325'}
VISARGA = {'ඃ': 'ḥ'}

EXTRA = {}
EXTRA.update(EXTRA_CONSONANTS)
EXTRA.update(EXTRA_INDEPENDENT)
EXTRA.update(EXTRA_SIGNS)
EXTRA.update(VISARGA)

CONSONANTS = dict(V1.CONSONANTS, **EXTRA_CONSONANTS)
SIGNS = dict(V1.SIGNS, **EXTRA_SIGNS)
STANDALONE = dict(V1.INDEPENDENT, **EXTRA_INDEPENDENT)
STANDALONE.update(V1.ANUSVARA)
STANDALONE.update(VISARGA)
TABLE = dict(V1.TABLE, **EXTRA)


def table_sha256():
    blob = json.dumps(sorted(TABLE.items()), ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(blob).hexdigest()


def transliterate(s, strict=True):
    s, _ = V1.split_joiners(s)
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        i += 1
        if c in CONSONANTS:
            nxt = s[i] if i < n else ''
            if nxt == V1.VIRAMA:
                out.append(CONSONANTS[c])
                i += 1
            elif nxt in SIGNS:
                out.append(CONSONANTS[c] + SIGNS[nxt])
                i += 1
            else:
                out.append(CONSONANTS[c] + 'a')
        elif c in STANDALONE:
            out.append(STANDALONE[c])
        elif c in TABLE or not V1.is_sinhala(c):
            out.append(c)  # dấu lạc không có phụ âm đi trước (giữ nguyên, như v1), hoặc ký tự ngoài chữ Sinhala
        elif strict:
            raise UnmappedChar('ký tự Sinhala ngoài bảng v2: U+%04X' % ord(c))
        else:
            out.append(c)
    return ''.join(out)


def orphan_signs(s):
    # Dấu nguyên âm hoặc dấu hal không có phụ âm đứng ngay trước (nguồn đặt lạc).
    clean, _ = V1.split_joiners(s)
    return [(i, ch) for i, ch in enumerate(clean)
            if (ch in SIGNS or ch == V1.VIRAMA) and (i == 0 or clean[i - 1] not in CONSONANTS)]


def needs_native(s):
    # Chữ La-tinh không dựng ngược lại được đúng từng ký tự: trang phải nhúng thẳng chữ gốc thay vì dựng từ La-tinh.
    if any(ch in EXTRA for ch in s) or V1.split_joiners(s)[1] or V1.orphan_signs(s):
        return True
    return not V1.roundtrip_ok(s)


def canon_files(text_dir):
    # Chỉ chánh tạng: bỏ Chú giải (atta-) và sách khác (anya-).
    return [p for p in sorted(glob.glob(os.path.join(text_dir, '*.json')))
            if os.path.basename(p).split('-')[0] not in ('atta', 'anya')]


def audit(text_dir):
    # Chạy bảng trên bản sao kho nguồn ở máy (không chép vào kho này); dùng khi đổi commit nguồn.
    st = {'files': 0}
    for side in ('entries', 'footnotes'):
        st[side] = {'total': 0, 'outside_v1': 0, 'outside_v2': 0, 'needs_native': 0, 'orphan_signs': 0, 'v1_v2_differ': 0}
    for path in canon_files(text_dir):
        st['files'] += 1
        with open(path, encoding='utf-8') as f:
            doc = json.load(f)
        for page in doc['pages']:
            for side in ('entries', 'footnotes'):
                c = st[side]
                for e in page['pali'].get(side, []):
                    s = e.get('text') or ''
                    c['total'] += 1
                    c['orphan_signs'] += len(orphan_signs(s))
                    c['needs_native'] += needs_native(s)
                    sin = {ch for ch in s if V1.is_sinhala(ch)}
                    if sin - set(TABLE):
                        c['outside_v2'] += 1
                    if sin - set(V1.TABLE):
                        c['outside_v1'] += 1
                    elif transliterate(s) != V1.transliterate(s):
                        c['v1_v2_differ'] += 1
    return st


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != 'audit':
        sys.exit('Dùng: python3 -I tools/bjt_translit_v2.py audit <thư mục public/static/text của kho nguồn>')
    print(json.dumps(audit(sys.argv[2]), ensure_ascii=False, indent=1))
