# Chuyển chữ Pāli La-tinh sang chữ Myanmar, máy móc 1 đổi 1 (bảng pali-myanmar-v1), và chuyển ngược để kiểm.
# Bản La-tinh luôn là bản gốc lưu trong kho; chữ Myanmar chỉ là lớp hiển thị, dựng ra từ La-tinh.
# Chữ hoa La-tinh mất khi chuyển, nên không dùng bản Myanmar làm nguồn.
# Quy ước viết (kinzi, chữ chồng, hai kiểu aa) theo bản chữ Myanmar của VRI; đối chiếu bằng tools/pali_myanmar_check.py.
import hashlib
import json
import re
import unicodedata

TABLE_VERSION = 'pali-myanmar-v1'

CONSONANTS = {
    'k': 'က', 'kh': 'ခ', 'g': 'ဂ', 'gh': 'ဃ', 'ṅ': 'င', 'c': 'စ', 'ch': 'ဆ', 'j': 'ဇ', 'jh': 'ဈ', 'ñ': 'ဉ',
    'ṭ': 'ဋ', 'ṭh': 'ဌ', 'ḍ': 'ဍ', 'ḍh': 'ဎ', 'ṇ': 'ဏ', 't': 'တ', 'th': 'ထ', 'd': 'ဒ', 'dh': 'ဓ', 'n': 'န',
    'p': 'ပ', 'ph': 'ဖ', 'b': 'ဗ', 'bh': 'ဘ', 'm': 'မ', 'y': 'ယ', 'r': 'ရ', 'l': 'လ', 'v': 'ဝ', 's': 'သ', 'h': 'ဟ', 'ḷ': 'ဠ',
}
INDEPENDENT = {'a': 'အ', 'ā': 'အာ', 'i': 'ဣ', 'ī': 'ဤ', 'u': 'ဥ', 'ū': 'ဦ', 'e': 'ဧ', 'o': 'ဩ'}
SIGNS = {'a': '', 'ā': '\u102C', 'i': '\u102D', 'ī': '\u102E', 'u': '\u102F', 'ū': '\u1030', 'e': '\u1031', 'o': '\u1031\u102C'}
# y, r, v, h đứng sau phụ âm khác thì viết bằng dấu kèm, không chồng chữ.
MEDIALS = {'y': '\u103B', 'r': '\u103C', 'v': '\u103D', 'h': '\u103E'}
ANUSVARA = '\u1036'
STACKER = '\u1039'
ASAT = '\u103A'
KINZI = '\u1004\u103A\u1039'
NNYA = '\u100A'       # ññ
GREAT_SA = '\u103F'   # ss
AA, TALL_AA = '\u102C', '\u102B'
# Cụm phụ âm đi với dấu aa cao. Học từ bản VRI: trong mọi cụm có mang dấu aa, đúng 11 cụm đầu dùng kiểu cao, không cụm nào lẫn hai kiểu.
# Ba cụm DA_CLUSTERS thì khác bản số VRI (bản ấy viết ဒာ): theo lối viết Myanmar thông thường là ဒါ, ဒ္ဒါ, ဒွါ.
DA_CLUSTERS = ('ဒ', 'ဒ္ဒ', 'ဒွ')
TALL_CLUSTERS = ('က္ခ', 'ခ', 'ဂ', 'ဂ္ဂ', 'င်္ခ', 'င်္ဂ', 'ဒ္ဓ', 'ပ', 'ပ္ပ', 'မ္ပ', 'ဝ') + DA_CLUSTERS

_LETTER = 'a-zāīūṅñṭḍṇḷṃṁ'
_WORD = re.compile('[%s]+' % _LETTER, re.I)
_TAG = re.compile(r'(<[^<>]*>)')
_TOKEN = re.compile('kh|gh|ch|jh|ṭh|ḍh|th|dh|ph|bh|[kgṅcjñṭḍṇtdnpbmyrlvshḷ]|[aāiīuūeo]|ṃ')


def table_sha256():
    blob = json.dumps([sorted(CONSONANTS.items()), sorted(INDEPENDENT.items()), sorted(SIGNS.items()), sorted(MEDIALS.items()),
                       list(TALL_CLUSTERS), KINZI, NNYA, GREAT_SA, ANUSVARA, ASAT], ensure_ascii=False).encode('utf-8')
    return hashlib.sha256(blob).hexdigest()


def _normal(word):
    return unicodedata.normalize('NFC', word).lower().replace('ṁ', 'ṃ')


def _cluster(cons, vowel):
    # cons: các phụ âm liền nhau; vowel: nguyên âm theo sau, hoặc None khi chữ kết thúc bằng phụ âm.
    if cons[0] == 'ṅ' and len(cons) > 1 and cons[1] not in MEDIALS:
        out, rest = KINZI + CONSONANTS[cons[1]], cons[2:]
    elif cons[:2] == ['ñ', 'ñ']:
        out, rest = NNYA, cons[2:]
    elif cons[:2] == ['s', 's']:
        out, rest = GREAT_SA, cons[2:]
    else:
        out, rest = CONSONANTS[cons[0]], cons[1:]
    for c in rest:
        out += MEDIALS[c] if c in MEDIALS else STACKER + CONSONANTS[c]
    if vowel is None:
        return out + ASAT
    sign = SIGNS[vowel]
    return out + (sign.replace(AA, TALL_AA) if out in TALL_CLUSTERS else sign)


def convert_word(word):
    # Một chữ Pāli La-tinh. Trả về None khi có chữ cái ngoài bảng Pāli (chữ Anh lẫn trong nguồn): không đoán.
    w = _normal(word)
    toks = _TOKEN.findall(w)
    if ''.join(toks) != w:
        return None
    out = []
    i = 0
    while i < len(toks):
        t = toks[i]
        if t in CONSONANTS:
            j = i
            while j < len(toks) and toks[j] in CONSONANTS:
                j += 1
            vowel = toks[j] if j < len(toks) and toks[j] in SIGNS else None
            out.append(_cluster(toks[i:j], vowel))
            i = j + (vowel is not None)
        else:
            out.append(ANUSVARA if t == 'ṃ' else INDEPENDENT[t])
            i += 1
    return ''.join(out)


def to_myanmar(text):
    # Chuyển cả đoạn. Thẻ <b>…</b>, số, dấu câu và chữ ngoài bảng Pāli đi qua nguyên vẹn.
    def word(m):
        got = convert_word(m.group(0))
        return m.group(0) if got is None else got
    text = unicodedata.normalize('NFC', text)
    return ''.join(p if p.startswith('<') else _WORD.sub(word, p) for p in _TAG.split(text))


def foreign_words(text):
    # Các chữ to_myanmar để nguyên La-tinh, để ghi vào báo cáo nạp.
    text = unicodedata.normalize('NFC', text)
    return [w for p in _TAG.split(text) if not p.startswith('<') for w in _WORD.findall(p) if convert_word(w) is None]


def display_punctuation(text):
    # Dấu câu Myanmar, CHỈ ở lớp hiển thị (Sư chốt 24/12/2026): phẩy thành ၊, chấm thành ။. Các dấu khác giữ nguyên.
    # Dấu đứng ngay sau chữ số ("1.", "1059, 1077") và chuỗi ".." giữ nguyên, vì đó là số đoạn, số tham chiếu, không phải dấu ngắt câu.
    def part(p):
        p = re.sub(r'(?<!\d),', '၊', p)
        return re.sub(r'(?<![\d.])\.(?!\.)', '။', p)
    return ''.join(p if p.startswith('<') else part(p) for p in _TAG.split(text))


def render(text):
    # Chuỗi đưa lên trang khi người đọc bật chữ Myanmar.
    return display_punctuation(to_myanmar(text))


_REV_CONS = {v: k for k, v in CONSONANTS.items()}
_REV_CONS.update({NNYA: 'ññ', GREAT_SA: 'ss'})
_REV_MEDIAL = {v: k for k, v in MEDIALS.items()}
_REV_IND = {v: k for k, v in INDEPENDENT.items() if k != 'ā'}
_REV_SIGN = [('\u1031' + AA, 'o'), ('\u1031' + TALL_AA, 'o'), (AA, 'ā'), (TALL_AA, 'ā'), ('\u102D', 'i'), ('\u102E', 'ī'),
             ('\u102F', 'u'), ('\u1030', 'ū'), ('\u1031', 'e')]


def reverse(text):
    # Chuyển ngược sang La-tinh chữ thường (chỉ để kiểm).
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if text.startswith(KINZI, i):
            out.append('ṅ')
            i += len(KINZI)
        elif ch in _REV_CONS:
            out.append(_REV_CONS[ch])
            i += 1
            while i < n and text[i] in _REV_MEDIAL:
                out.append(_REV_MEDIAL[text[i]])
                i += 1
            if i < n and text[i] in (STACKER, ASAT):
                i += 1
                continue
            for sign, lat in _REV_SIGN:
                if text.startswith(sign, i):
                    out.append(lat)
                    i += len(sign)
                    break
            else:
                out.append('a')
        elif ch == 'အ' and i + 1 < n and text[i + 1] in (AA, TALL_AA):
            out.append('ā')
            i += 2
        else:
            out.append(_REV_IND.get(ch, 'ṃ' if ch == ANUSVARA else ch))
            i += 1
    return ''.join(out)
