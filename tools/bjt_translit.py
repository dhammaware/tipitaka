# Chuyển chữ máy móc 1-1 từ chữ Sinhala sang La-tinh cho văn bản BJT (bảng bjt-translit-v1).
# Quy tắc (kế hoạch nạp BJT lưu ở kho docs): một bảng ánh xạ ký tự, không sửa, không viết hoa,
# không đoán cách đọc. Bảng chỉ gồm chữ có thật trong nguồn; chữ lạ thì dừng chứ không bỏ qua.
import hashlib
import json
import re

TABLE_VERSION = 'bjt-translit-v1'

# Phụ âm (có a ngầm định khi không có dấu hal hay dấu nguyên âm).
CONSONANTS = {
    'ක': 'k', 'ඛ': 'kh', 'ග': 'g', 'ඝ': 'gh', 'ඞ': 'ṅ', 'ච': 'c', 'ඡ': 'ch', 'ජ': 'j', 'ඣ': 'jh', 'ඤ': 'ñ',
    'ට': 'ṭ', 'ඨ': 'ṭh', 'ඩ': 'ḍ', 'ඪ': 'ḍh', 'ණ': 'ṇ', 'ත': 't', 'ථ': 'th', 'ද': 'd', 'ධ': 'dh', 'න': 'n',
    'ප': 'p', 'ඵ': 'ph', 'බ': 'b', 'භ': 'bh', 'ම': 'm', 'ය': 'y', 'ර': 'r', 'ල': 'l', 'ව': 'v', 'ස': 's',
    'හ': 'h', 'ළ': 'ḷ',
}
# Nguyên âm độc lập.
INDEPENDENT = {'අ': 'a', 'ආ': 'ā', 'ඉ': 'i', 'ඊ': 'ī', 'උ': 'u', 'ඌ': 'ū', 'එ': 'e', 'ඔ': 'o'}
# Dấu nguyên âm đi kèm phụ âm. ැ và ේ chỉ có trong hai chú thích của nguồn (không dùng trong Pāli):
# vẫn chuyển máy móc, nhưng chữ ra (æ, ē) bị đánh dấu là chữ lạ để ghi vào REPORTS.md.
SIGNS = {'ා': 'ā', 'ි': 'i', 'ී': 'ī', 'ු': 'u', 'ූ': 'ū', 'ෙ': 'e', 'ො': 'o', 'ැ': 'æ', 'ේ': 'ē'}
ANUSVARA = {'ං': 'ṃ'}
VIRAMA = '්'
JOINERS = '\u200c\u200d'
NON_PALI_OUTPUT = ('æ', 'ē')

TABLE = {}
TABLE.update(CONSONANTS)
TABLE.update(INDEPENDENT)
TABLE.update(SIGNS)
TABLE.update(ANUSVARA)
TABLE[VIRAMA] = ''  # dấu hal: bỏ a ngầm định, không ra chữ riêng


def table_sha256():
    # Mã băm của bảng (chuỗi JSON có thứ tự), để biết kết quả ứng với bảng nào.
    blob = json.dumps(sorted(TABLE.items()), ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(blob).hexdigest()


def is_sinhala(ch):
    return 0x0D80 <= ord(ch) <= 0x0DFF


class UnmappedChar(ValueError):
    pass


def split_joiners(s):
    # Tách ký tự nối không rộng (U+200C, U+200D) khỏi chuỗi; trả về chuỗi sạch và vị trí cũ của chúng.
    clean = []
    joiners = []
    for ch in s:
        if ch in JOINERS:
            joiners.append({'native_offset': len(clean), 'char': 'U+%04X' % ord(ch)})
        else:
            clean.append(ch)
    return ''.join(clean), joiners


def transliterate(s, strict=True):
    # Chuyển một chuỗi sang La-tinh. Ký tự ngoài chữ Sinhala (ASCII, dấu câu, {…}, **) đi qua nguyên vẹn.
    s, _ = split_joiners(s)
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in CONSONANTS:
            base = CONSONANTS[c]
            i += 1
            if i < n and s[i] == VIRAMA:
                out.append(base)
                i += 1
            elif i < n and s[i] in SIGNS:
                out.append(base + SIGNS[s[i]])
                i += 1
            else:
                out.append(base + 'a')
        elif c in INDEPENDENT:
            out.append(INDEPENDENT[c])
            i += 1
        elif c in ANUSVARA:
            out.append(ANUSVARA[c])
            i += 1
        elif c in TABLE:
            # Ký tự có trong bảng nhưng lạc, không có phụ âm đi trước (dấu nguyên âm, dấu hal): giữ nguyên chữ Sinhala, không đoán.
            # Chỗ này là bất thường của nguồn; orphan_signs() liệt kê để ghi vào REPORTS.md.
            out.append(c)
            i += 1
        elif is_sinhala(c):
            if strict:
                raise UnmappedChar('ký tự Sinhala ngoài bảng: U+%04X' % ord(c))
            out.append(c)
            i += 1
        else:
            out.append(c)
            i += 1
    return ''.join(out)


_REV_CONS = sorted(((v, k) for k, v in CONSONANTS.items()), key=lambda kv: -len(kv[0]))
_REV_SIGN = {v: k for k, v in SIGNS.items()}
_REV_IND = {v: k for k, v in INDEPENDENT.items()}
_VOWELS = ('ā', 'ī', 'ū', 'æ', 'ē', 'a', 'i', 'u', 'e', 'o')


def reverse(latin):
    # Chuyển ngược một đoạn La-tinh do transliterate() tạo từ MỘT đoạn chữ Sinhala liền (không có ASCII xen vào).
    out = []
    i = 0
    n = len(latin)
    while i < n:
        hit = None
        for tok, sin in _REV_CONS:
            if latin.startswith(tok, i):
                hit = (tok, sin)
                break
        if hit:
            tok, sin = hit
            i += len(tok)
            out.append(sin)
            if i < n and latin[i] in _VOWELS:
                v = latin[i]
                i += 1
                if v != 'a':
                    out.append(_REV_SIGN[v])
            else:
                out.append(VIRAMA)
        elif latin[i] in _VOWELS:
            out.append(_REV_IND[latin[i]])
            i += 1
        elif latin[i] == 'ṃ':
            out.append('ං')
            i += 1
        else:
            out.append(latin[i])
            i += 1
    return ''.join(out)


_RUN = re.compile('[\u0D80-\u0DFF\u200c\u200d]+')


def roundtrip_ok(native):
    # Kiểm chuyển ngược từng byte, theo từng đoạn chữ Sinhala liền; đoạn ASCII xen vào giữ nguyên.
    # Ký tự nối không rộng được bỏ trước khi so (vị trí của chúng ghi riêng ở joiners).
    clean, _ = split_joiners(native)
    pos = 0
    for m in re.finditer('[\u0D80-\u0DFF]+', clean):
        if reverse(transliterate(m.group(0))) != m.group(0):
            return False
        pos = m.end()
    return True


# Dấu {…} (con trỏ chú thích), ** (chữ đậm) và $$ (dấu trình bày quanh tên tụng phẩm) trong nguồn.
_MARK = re.compile(r'\{[^}]*\}|\*\*|\$\$')


def strip_marks(s):
    # Tách dấu khỏi chuỗi; trả về chuỗi sạch và danh sách (dấu, vị trí trên chuỗi sạch). Vị trí tính theo điểm mã Unicode.
    out = []
    marks = []
    last = 0
    pos = 0
    for m in _MARK.finditer(s):
        out.append(s[last:m.start()])
        pos += m.start() - last
        marks.append((m.group(0), pos))
        last = m.end()
    out.append(s[last:])
    return ''.join(out), marks


def orphan_signs(s):
    # Vị trí các dấu nguyên âm hoặc dấu hal không có phụ âm đứng ngay trước (nguồn đặt lạc); bản La-tinh giữ nguyên chữ ấy.
    clean, _ = split_joiners(s)
    return [(i, ch) for i, ch in enumerate(clean)
            if (ch in SIGNS or ch == VIRAMA) and (i == 0 or clean[i - 1] not in CONSONANTS)]


def unmapped_chars(texts):
    # Ký tự Sinhala trong các chuỗi mà bảng không có (kiểm tra (a)).
    seen = {}
    for t in texts:
        for ch in t:
            if is_sinhala(ch) and ch not in TABLE:
                seen[ch] = seen.get(ch, 0) + 1
    return seen
