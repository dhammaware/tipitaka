# Kiểm bảng chuyển chữ BJT và máy dựng khung: ca nhỏ có đáp số biết trước, bất biến vị trí, chuyển ngược, mẫu đã dựng.
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit as T
import bjt_extract as X

ok = True
def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)

check('namo', T.transliterate('නමො') == 'namo')
check('hal', T.transliterate('බුද්ධො') == 'buddho')
check('anusvara', T.transliterate('සාවත්ථියං') == 'sāvatthiyaṃ')
check('digraph', T.transliterate('ඛො') == 'kho' and T.transliterate('භගවා') == 'bhagavā')
check('dấu ASCII đi qua', T.transliterate('**ක**{1}') == '**ka**{1}')
check('ZWJ bỏ', T.transliterate('ක\u200dත') == T.transliterate('කත'))
try:
    T.transliterate('ශ')
    check('chữ Sinhala ngoài bảng phải báo lỗi', False)
except T.UnmappedChar:
    pass
s, marks = T.strip_marks('ක**ග**{12}ත')
check('tách dấu', s == 'කගත' and marks == [('**', 1), ('**', 2), ('{12}', 2)])
check('chuyển ngược', all(T.reverse(T.transliterate(w)) == w for w in ['බුද්ධො', 'සාවත්ථියං', 'ඛො', 'ආයස්මා']))
check('roundtrip_ok', T.roundtrip_ok('තෙන සමයෙන **බුද්ධො** {1}'))

# Bài mẫu đã dựng: bất biến vị trí và số liệu.
base = os.path.join(X.ROOT, 'data', 'bjt', 'sample')
total = 0
for fn in sorted(os.listdir(base)):
    d = json.load(open(os.path.join(base, fn), encoding='utf-8'))
    ids = {f['id'] for f in d['footnotes']}
    for b in d['blocks']:
        total += 1
        for r in b['note_refs']:
            check(fn + ' con trỏ có chú thích', r['ref'] in ids)
            check(fn + ' bất biến vị trí', T.transliterate(b['native'][:r['native_offset']]) == b['latin'][:r['latin_offset']])
        for e in b['bold']:
            check(fn + ' đoạn đậm', T.transliterate(b['native'][:e['native'][0]]) == b['latin'][:e['latin'][0]])
        check(fn + ' latin = chuyển chữ của native', T.transliterate(b['native']) == b['latin'])
    check(fn + ' mã chú thích dạng p<trang>-<thứ tự>', all(f['id'].startswith('p%d-' % f['page']) for f in d['footnotes']))
    check(fn + ' commit đủ 40 ký tự', len(d['source']['commit']) == 40)
check('có khối', total > 100)
d = json.load(open(os.path.join(base, 'bu-vb-ay2.bjt.json'), encoding='utf-8'))
check('Aniyata 2 có 34 khối', len(d['blocks']) == 34)
check('Aniyata 2 đoạn 1-5', [b['para_no'] for b in d['blocks'] if b['para_no']] == [1, 2, 3, 4, 5])
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
