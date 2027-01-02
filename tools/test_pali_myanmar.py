# Kiểm bộ chuyển La-tinh sang Myanmar: ca mẫu đã đối chiếu với bản VRI, chuyển ngược, ca biên, dấu câu ở lớp hiển thị.
import json
import os
import sys
import unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_myanmar as M

ok = True


def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)


with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'testdata', 'pali-myanmar-cases.json'), encoding='utf-8') as f:
    cases = json.load(f)
check('ca mẫu ứng với bảng hiện tại', cases['table'] == M.TABLE_VERSION and len(cases['words']) > 300)
for lat, mya in cases['words']:
    check('mẫu ' + lat, M.to_myanmar(lat) == mya)
    check('chuyển ngược ' + lat, M.reverse(mya) == lat)

# Mọi phụ âm với mọi nguyên âm, mọi cặp phụ âm: chuyển ngược phải về đúng.
for c in M.CONSONANTS:
    for v in M.SIGNS:
        check('chuyển ngược ' + c + v, M.reverse(M.to_myanmar(c + v)) == c + v)
for v in M.INDEPENDENT:
    check('nguyên âm đứng đầu ' + v, M.reverse(M.to_myanmar(v)) == v)

# Đoạn mẫu Trường Bộ 1, đoạn 3 (Mahāsaṅgīti), trùng bản VRI.
check('đoạn mẫu', M.to_myanmar('Atha kho sambahulānaṁ bhikkhūnaṁ rattiyā paccūsasamayaṁ paccuṭṭhitānaṁ maṇḍalamāḷe')
      == 'အထ ခေါ သမ္ဗဟုလာနံ ဘိက္ခူနံ ရတ္တိယာ ပစ္စူသသမယံ ပစ္စုဋ္ဌိတာနံ မဏ္ဍလမာဠေ')
# Ca biên
check('kinzi', M.to_myanmar('saṅghaṃ') == 'သင်္ဃံ')
check('ññ và ss', M.to_myanmar('aññamaññassa') == 'အညမညဿ')
check('ñh', M.to_myanmar('ayañhi') == 'အယဉှိ')
check('aa cao và thấp', M.to_myanmar('vādā') == 'ဝါဒါ' and M.to_myanmar('kho') == 'ခေါ')
check('ဒ, ဒ္ဒ, ဒွ dùng aa cao', M.to_myanmar('dānaṃ saddā dvārā') == 'ဒါနံ သဒ္ဒါ ဒွါရာ')
check('cụm khác có d giữ aa thấp', M.to_myanmar('vandā indriyā') == 'ဝန္ဒာ ဣန္ဒြိယာ')
check('hai nguyên âm liền', M.to_myanmar('naupanissaye') == 'နဥပနိဿယေ' and M.to_myanmar('naindriye') == 'နဣန္ဒြိယေ')
check('phụ âm cuối trước dấu ngoặc', M.to_myanmar('dukkhan”ti') == 'ဒုက္ခန်”တိ')
check('ṁ và ṃ như nhau', M.to_myanmar('evaṁ') == M.to_myanmar('evaṃ'))
check('chữ tổ hợp dạng tách dấu', M.to_myanmar(unicodedata.normalize('NFD', 'ñāṇaṃ')) == M.to_myanmar('ñāṇaṃ'))
check('thẻ đi qua nguyên vẹn', M.to_myanmar('<b>buddho</b>') == '<b>ဗုဒ္ဓေါ</b>')
check('chữ ngoài bảng Pāli để nguyên', M.to_myanmar('of buddho') == 'of ဗုဒ္ဓေါ' and M.foreign_words('of buddho') == ['of'])
check('số và dấu đi qua', M.to_myanmar('12. …pe…') == '12. …ပေ…')

# Dấu câu: chỉ ở lớp hiển thị.
check('to_myanmar không đổi dấu câu', M.to_myanmar('evaṃ, me.') == 'ဧဝံ, မေ.')
check('phẩy và chấm', M.render('Evaṃ, me sutaṃ.') == 'ဧဝံ၊ မေ သုတံ။')
check('chấm trước dấu ngoặc', M.display_punctuation('(ka.) ka.”') == '(ka။) ka။”')
check('số đoạn, số tham chiếu giữ nguyên', M.display_punctuation('1. ka 1059, 1077') == '1. ka 1059, 1077')
check('dấu khác giữ nguyên', M.display_punctuation('ka; ka? … — .. ka') == 'ka; ka? … — .. ka')
check('không đụng trong thẻ', M.display_punctuation('<a href="x.y,z">ka.</a>') == '<a href="x.y,z">ka။</a>')
print('ĐẠT (%d ca mẫu)' % len(cases['words']) if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
