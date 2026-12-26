# Sổ lỗi nguồn SOURCE-ERRORS.md: bảng dựng từ danh sách dưới đây; kiểm mỗi trích đoạn còn khớp dữ liệu.
# Quy tắc: lời dịch giữ nguyên. Từ 21/12/2026 (thư ngài Indacanda, Sư dặn): lỗi kỹ thuật sửa ở lớp nạp (tech-fixes.json, ghi ở translation.fixes); chỗ còn lại chỉ đánh dấu và ghi sổ.
# ở chỗ chữ thường + dấu câu + chữ hoa dính liền (ghi ở SPACE-FIXES.md, cột "đã thêm dấu cách").
# Dùng: python3 tools/tamtang_source_errors.py check   |   python3 tools/tamtang_source_errors.py write
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_space_fixes as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data/tamtangpaliviet')
K_DC = 'dính chữ (thiếu dấu cách, không theo mẫu đã cho phép)'
K_GO = 'chữ nghi gõ sai'
K_LAP = 'chữ lặp liền nhau, nghi thừa'
K_SP = 'dấu cách thừa trước dấu câu'
K_NGOAC = 'thiếu dấu ngoặc kép'
GIU = 'giữ nguyên, chờ ngài'
# (mã bài, khối hoặc "fixed"/"title", chuỗi cần tìm, loại, ghi chú, ngày ghi)
ITEMS = [
 ('bu-vb-7-2', 3, '’’’', K_GO, 'dấu đóng ngoặc, có thể là ’”', '22/12/2026'),
 # Hai chỗ thấy khi xếp hàng BJT chương Sekhiya, chưa có trong báo cáo gửi ngài 21/12/2026.
 ('bu-vb-8-2-10', 2, 'với sự với sự', K_LAP, 'có thể là "với sự"', '22/12/2026'),
 ('bu-vb-8-7-9', 5, 'cá hai', K_GO, 'có thể là "cả hai"', '22/12/2026'),
 # Thấy khi xếp hàng BJT chương 1, Pārājika 1 và 2; Sư dặn ghi sổ, giữ nguyên chữ trên trang (23/12/2026).
 ('bu-vb-1', 22, 'Như lai', K_GO, 'có thể là "Như Lai" (các chỗ khác viết hoa; cùng dạng ở bu-vb-2-4 khối 11, bu-vb-6-1-8 khối 11)', '23/12/2026'),
 ('bu-vb-2-1', 31, 'Phạm hành', K_GO, 'có thể là "Phạm hạnh" (116 chỗ khác)', '23/12/2026'),
 ('bu-vb-2-1', 177, 'Này tỳ khưu, không phạm tội', K_NGOAC, 'có thể thiếu dấu mở “ trước "Này tỳ khưu"', '23/12/2026'),
 ('bu-vb-2-1', 182, 'ở bên ngoài\\. ―', K_NGOAC, 'có thể thiếu dấu đóng ” sau "ở bên ngoài."', '23/12/2026'),
 ('bu-vb-2-1', 196, 'ưng thuận\\? -', K_NGOAC, 'có thể thiếu dấu đóng ” ở hai chỗ: sau "đã ưng thuận?" và sau "đã không ưng thuận."', '23/12/2026'),
 ('bu-vb-2-1', 197, 'ưng thuận\\? -', K_NGOAC, 'có thể thiếu dấu đóng ” ở hai chỗ: sau "đã ưng thuận?" và sau "đã không ưng thuận."', '23/12/2026'),
 ('bu-vb-2-1', 201, 'việc đôi lứa\\. -', K_NGOAC, 'có thể thiếu dấu đóng ” ở ba chỗ: sau "việc đôi lứa.", sau "không được phép." và sau "sẽ không phạm tội."', '23/12/2026'),
 ('bu-vb-2-1', 203, 'không được phép\\. -', K_NGOAC, 'có thể thiếu dấu đóng ” sau "không được phép."', '23/12/2026'),
 ('bu-vb-2-2', 10, 'phạm tội dukkaṭa\\.$', K_NGOAC, 'có thể thiếu dấu đóng ” ở cuối lời đức Phật', '23/12/2026'),
 ('bu-vb-2-2', 131, 'không phải là Sa-môn\\. Vị', K_NGOAC, 'có thể thiếu dấu đóng ” sau "Sa-môn."', '23/12/2026'),
 ('bu-vb-2-2', 132, 'không phải là Sa-môn\\. Vị', K_NGOAC, 'có thể thiếu dấu đóng ” sau "Sa-môn."', '23/12/2026'),
 ('bu-vb-2-2', 152, 'ngươi có tâm gì\\? -', K_NGOAC, 'có thể thiếu dấu đóng ” sau "tâm gì?"', '23/12/2026'),
 ('bu-vb-2-2', 192, 'không phải là Sa-môn\\. Vị', K_NGOAC, 'có thể thiếu dấu đóng ” ở ba chỗ: sau "Sa-môn.", sau "tâm gì?" và sau "tạm thời."', '23/12/2026'),
 ('bu-vb-2-2', 197, 'địa điểm khác\\? Các', K_NGOAC, 'có thể thiếu dấu đóng ” sau "địa điểm khác?"', '23/12/2026'),
 # Mười mục Sư duyệt ở lô trước (Sư gửi lại 23/12/2026); mục "Phạm hành" đã có ở trên, ba mục về số đoạn ở PARA_NO.
 ('bu-vb-1', 40, 'abbhūtadhammaṃ', K_GO, 'có thể là "abbhutadhammaṃ" (khối 35 ghi như vậy)', '23/12/2026'),
 ('bu-vb-2-1', 28, 'Udinna Kalandaputta', K_GO, 'có thể là "Sudinna Kalandaputta", hai lần trong khối', '23/12/2026'),
 ('bu-vb-2-1', 168, 'Bā-la-môn', K_GO, 'có thể là "Bà-la-môn", ba lần trong khối', '23/12/2026'),
 ('bu-vb-2-2', 140, 'Gijjhakūṭā', K_GO, 'có thể là "Gijjhakūṭa"', '23/12/2026'),
 ('bu-vb-2-2', 142, '”1 ', K_GO, 'số 1 lẻ sau dấu ngoặc, có thể là số chú thích còn sót', '23/12/2026'),
 ('bu-vb-2-2', 202, r'\(146\)', 'số chuyện nghi ghi nhầm', 'đứng giữa (147) và (149), có thể là "(148)"; BJT cũng ghi (146)', '23/12/2026'),
 # Thấy khi xếp hàng BJT Pārājika 3 (23/12/2026), chờ Sư xem.
 ('bu-vb-2-3', 153, 'Này các tỳ khưu', K_GO, 'có thể là "Này tỳ khưu" (chuyện chỉ có một vị; BJT ghi bhikkhu)', '23/12/2026'),
 ('bu-vb-2-3', 118, 'nắm lấy vụng về', 'câu nghi chép lặp', 'giống câu vô ý của khối 117; Pāli khối này là vị ở trên cố ý thả khung gỗ, nhắm đến cái chết (maraṇādhippāyo … gopānasiṃ muñci)', '23/12/2026'),
 # Thấy khi xếp hàng BJT Pārājika 4 (23/12/2026), chờ Sư xem.
 ('bu-vb-2-4', 4, r'khất thực\.$', K_NGOAC, 'có thể thiếu dấu đóng ” ở cuối', '23/12/2026'),
 ('bu-vb-2-4', 5, r'khất thực\.$', K_NGOAC, 'có thể thiếu dấu đóng ” ở cuối', '23/12/2026'),
 ('bu-vb-2-4', 11, 'Như lai', K_GO, 'có thể là "Như Lai"', '23/12/2026'),
 ('bu-vb-2-4', 13, r'ở thế gian\?', K_GO, 'câu kể, có thể là "ở thế gian."', '23/12/2026'),
 ('bu-vb-2-4', 17, 'gường', K_GO, 'có thể là "giường" (69 chỗ khác)', '23/12/2026'),
 ('bu-vb-2-4', 226, '”1 ', K_GO, 'số 1 lẻ sau dấu ngoặc, có thể là số chú thích còn sót', '23/12/2026'),
 ('bu-vb-2-4', 248, 'Mahā-moggallāna', K_GO, 'có thể là "Mahāmoggallāna" (24 chỗ khác)', '23/12/2026'),
 ('bu-vb-2-4', 261, r'Rājagaha này\. \(48\)', K_NGOAC, 'có thể thiếu dấu đóng ” sau "Rājagaha này."', '23/12/2026'),
 ('bu-vb-2-4', 47, 'các pháp này có ở tôi', 'nghi sót chữ "không"', 'Pāli phủ định cả ba vế cuối (natthi ca me … na mayi … na cāhaṃ), có thể là "không có ở tôi … không được thuần thục … không thuần thục"', '23/12/2026'),
 ('bu-vb-2-4', 143, 'Tôi đã chứng ngộ nhị thiền và sơ thiền', 'nghi ghi nhầm tầng thiền', 'có thể là "tam thiền và nhị thiền" (Pāli: tatiyañca jhānaṃ dutiyañca jhānaṃ sacchikataṃ mayā)', '23/12/2026'),
 # Thấy khi xếp hàng BJT Saṅghādisesa 1 đến 3 (23/12/2026), chờ Sư xem.
 ('bu-vb-3-2', 71, r'thân thể \(vị ấy\)', 'nghi sót chữ "của"', 'có thể là "(của vị ấy)" như các khối khác', '23/12/2026'),
 ('bu-vb-3-2', 105, 'và biết được sự xúc chạm', 'nghi sót chữ "không"', 'BJT ghi na ca phassaṃ paṭivijānāti, có thể là "(nhưng) không biết được sự xúc chạm" như khối 108', '23/12/2026'),
 ('bu-vb-3-2', 106, 'và biết được sự xúc chạm', 'nghi sót chữ "không"', 'BJT ghi na ca phassaṃ paṭivijānāti, có thể là "(nhưng) không biết được sự xúc chạm" như khối 108', '23/12/2026'),
 ('bu-vb-3-2', 107, 'và biết được sự xúc chạm', 'nghi sót chữ "không"', 'BJT ghi na ca phassaṃ paṭivijānāti, có thể là "(nhưng) không biết được sự xúc chạm" như khối 108', '23/12/2026'),
 ('bu-vb-3-2', 116, 'Phải chăng ta đã phạm tội', K_NGOAC, 'có thể thiếu dấu mở “ trước "Phải chăng"', '23/12/2026'),
 ('bu-vb-3-3', 26, 'người nữ ấy của thì', K_GO, 'có thể thừa chữ "của"', '23/12/2026'),
 # Thấy khi xếp hàng BJT Saṅghādisesa 4 và 5 (23/12/2026), chờ Sư xem.
 ('bu-vb-3-5', 2, 'tiến hành các vụ cưới hỏi.”', K_NGOAC, 'có thể thừa dấu đóng ” (câu kể, không có dấu mở)', '23/12/2026'),
 ('bu-vb-3-5', 3, 'bảo người ta gả cho” Khi ấy', 'thiếu dấu chấm', 'có thể là "gả cho.” Khi ấy"', '23/12/2026'),
 ('bu-vb-3-5', 95, '28 Người nam', 'thiếu dấu chấm sau số đoạn', 'có thể là "28. Người nam"', '23/12/2026'),
 ('bu-vb-3-5', 179, 'hai nhân tố\\. v\\.v', 'dấu câu nghi gõ sai', 'có thể là "hai nhân tố, v.v..." như khối 165', '23/12/2026'),
 # Thấy khi xếp hàng BJT Saṅghādisesa 6 và 7 (23/12/2026), chờ Sư xem.
 ('bu-vb-3-6', 4, 'ra sức khất thực\\? Khi ấy', K_NGOAC, 'có thể là "khất thực?” Khi ấy"', '23/12/2026'),
 ('bu-vb-3-6', 12, 'xinh xắn ấy nữa\\. Này các tỳ khưu, khi ấy', K_NGOAC, 'có thể thiếu dấu đóng ” sau "ấy nữa."', '23/12/2026'),
 ('bu-vb-3-6', 21, 'Vị tỳ khưu tự xin', K_NGOAC, 'có thể thiếu dấu mở “ ở đầu điều học', '23/12/2026'),
 ('bu-vb-3-6', 29, 'khu đất làm cốc liêu\\. Nên được thỉnh cầu lần thứ nhì', K_NGOAC, 'có thể thiếu dấu đóng ” sau "làm cốc liêu."', '23/12/2026'),
 ('bu-vb-3-6', 30, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 ('bu-vb-3-6', 63, 'phạm hai tội dukkaṭa với tội saṅghādisesa', 'nghi đổi chỗ số tội', 'BJT ghi dvinnaṃ saṅghādisesena dukkaṭassa, có thể là "tội dukkaṭa với hai tội saṅghādisesa"', '23/12/2026'),
 ('bu-vb-3-6', 64, 'phạm hai tội dukkaṭa với tội saṅghādisesa', 'nghi đổi chỗ số tội', 'BJT ghi dvinnaṃ saṅghādisesena dukkaṭassa, có thể là "tội dukkaṭa với hai tội saṅghādisesa"', '23/12/2026'),
 ('bu-vb-3-6', 74, 'có lối đi quanh thì phạm hai tội dukkaṭa với tội saṅghādisesa', 'nghi đổi chỗ số tội', 'BJT ghi dvinnaṃ saṅghādisesena dukkaṭassa, có thể là "tội dukkaṭa với hai tội saṅghādisesa", hai chỗ trong khối', '23/12/2026'),
 ('bu-vb-3-6', 80, 'có lối đi quanh thì phạm hai tội dukkaṭa với hai tội saṅghādisesa', 'nghi thừa chữ "hai"', 'BJT ghi dvinnaṃ saṅghādisesena dukkaṭassa, có thể là "tội dukkaṭa với hai tội saṅghādisesa", hai chỗ trong khối', '23/12/2026'),
 ('bu-vb-3-6', 99, 'có lối đi quanh thì phạm tội dukkaṭa', 'nghi sót chữ "các vị xây dựng"', 'BJT ghi kārakānaṃ dukkaṭassa, hai chỗ trong khối', '23/12/2026'),
 ('bu-vb-3-6', 104, 'có lối đi quanh \\.\\.\\. thì phạm hai tội dukkaṭa với tội saṅghādisesa', 'nghi đổi chỗ số tội', 'BJT ghi dvinnaṃ saṅghādisesena dukkaṭassa, có thể là "tội dukkaṭa với hai tội saṅghādisesa", hai chỗ trong khối', '23/12/2026'),
 ('bu-vb-3-7', 11, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 ('bu-vb-3-7', 15, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 # Điều 3. 8. đến 3. 13. (lô sanghadisesa-8-13).
 ('bu-vb-3-8', 9, 'Daba Mallaputta', K_GO, 'có thể là "Dabba Mallaputta"', '23/12/2026'),
 ('bu-vb-3-8', 12, 'vị gia chủ có bữa ăn ngon\\.”$', K_NGOAC, 'có thể thừa dấu đóng ” ở cuối', '23/12/2026'),
 ('bu-vb-3-8', 14, '\xad- “Thưa các ngài', 'ký tự lạ', 'có ký tự gạch nối ẩn (U+00AD) trước "- “Thưa các ngài"', '23/12/2026'),
 ('bu-vb-3-8', 14, 'Chắn hẳn', K_GO, 'có thể là "Chắc hẳn"', '23/12/2026'),
 ('bu-vb-3-9', 44, '\\(Nguyên cáo\\) trên', 'nghi sót chữ "dựa"', 'có thể là "(Nguyên cáo) dựa trên" (các khối bên ghi như vậy)', '23/12/2026'),
 ('bu-vb-3-9', 45, 'dựa rên', K_GO, 'có thể là "dựa trên"', '23/12/2026'),
 ('bu-vb-3-10', 27, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 ('bu-vb-3-11', 11, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 ('bu-vb-3-12', 10, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 ('bu-vb-3-13', 5, 'hãy thưa như vầy: “Bạch ngài', K_NGOAC, 'lời nhắn mở “ lần thứ hai mà cuối khối chỉ có một dấu đóng, có thể là ‘ và ’” (khối 7 viết khác)', '23/12/2026'),
 ('bu-vb-3-13', 8, 'có đúng không vậy\\? - “Bạch', K_NGOAC, 'có thể thiếu dấu đóng ” sau "không vậy?"', '23/12/2026'),
 ('bu-vb-3-13', 10, 'xin vâng\\. Sāriputta', K_NGOAC, 'có thể là "xin vâng.” Sāriputta", và thừa dấu đóng ” ở cuối khối', '23/12/2026'),
 ('bu-vb-3-13', 35, 'Bạch các ngài', K_NGOAC, 'có thể thiếu dấu mở “ trước "Bạch các ngài" (dấu đóng ở cuối lời tác bạch)', '23/12/2026'),
 # Sư nêu khi duyệt lô 4 và 5 (23/12/2026).
 ('bu-vb-3-5', 170, 'người vợ được mua bằng của cải \\.\\.\\. vợ sống chung do tự nguyện', 'hai bản khác nhau', 'BJT bắt đầu từ chandavāsinī (vợ sống chung do tự nguyện); bản Việt có thêm "vợ được mua bằng của cải" ở đầu, hạng này khối 169 đã nói', '23/12/2026'),
 # Các chỗ chữ trước đó không còn chờ: ba chỗ "tội tội" đã sửa 21/12/2026 (tech-fixes.json, hiện qua translation.fixes); chỗ chưa sửa còn lại là hai tiêu đề, đặt riêng trong rows().
]
FIX_LABEL = {'missing_space': 'thiếu dấu cách', 'joined_words': 'dính chữ (thiếu dấu cách)', 'extra_space': 'dấu cách thừa trước dấu câu',
             'repeated_word': 'chữ lặp liền nhau', 'typo': 'chữ gõ sai', 'paragraph_no': 'số đoạn lệch', 'wrong_name': 'nhầm tên', 'quotation_mark': 'dấu ngoặc lệch', 'copy_error': 'câu chép nhầm', 'space_after_bracket': 'dấu cách thừa sau dấu ngoặc mở',
             'space_after_hyphen': 'dấu cách thừa sau dấu nối', 'capital': 'viết hoa không đồng nhất', 'verse_no': 'số kệ lệch',
             'space_before_quote': 'dấu cách thừa trước dấu ngoặc đóng', 'punctuation': 'thiếu dấu chấm', 'wrong_punctuation': 'dấu câu gõ nhầm'}
FIX_ACTION = {'missing_space': 'thêm dấu cách', 'joined_words': 'tách chữ', 'extra_space': 'bỏ dấu cách', 'repeated_word': 'bỏ một chữ', 'typo': 'sửa chữ', 'paragraph_no': 'sửa số', 'wrong_name': 'sửa tên', 'quotation_mark': 'sửa dấu ngoặc', 'copy_error': 'sửa câu',
              'space_after_bracket': 'bỏ dấu cách', 'space_after_hyphen': 'bỏ dấu cách', 'capital': 'sửa chữ hoa', 'verse_no': 'sửa số',
              'space_before_quote': 'bỏ dấu cách', 'punctuation': 'thêm dấu chấm', 'wrong_punctuation': 'đổi dấu câu'}
FIXED_NOTE = {'bu-vb-ay2': 'tệp mẫu', }

# Chỗ đã theo chữ của bản PDF (pdf-text.json, Sư duyệt 24/12/2026): dòng và số thứ tự trong sổ giữ nguyên, chỉ đổi cột Xử lý.
def pdf_done(i, n, row):
    x = next(x for x in doc(i)['translation']['pdf_text'] if (x['unit'], x['row']) == (n, row))
    return x['before'].replace('\u00ad', '[U+00AD]'), 'đã theo PDF 24/12/2026 (PDF-DIFF.md, lưu ở kho docs, %s) → "%s"' % (row, x['after']), (x['find'].replace('\u00ad', '[U+00AD]'), x['replace'])
BY_PDF = {('bu-vb-2-2', 142, '”1 '): 'B4', ('bu-vb-2-4', 226, '”1 '): 'B4', ('bu-vb-2-4', 248, 'Mahā-moggallāna'): 'B3', ('bu-vb-3-8', 14, '\xad- “Thưa các ngài'): 'B5'}

def doc(i): return json.load(open(os.path.join(D, 'khuddaka' if i.startswith('kn-') else 'vinaya', i + '.json'), encoding='utf-8'))
def src_of(d):
    t = d['translation']; return '%s%s' % (t['source_url'].split('/VHoc/')[1], ('#' + t['source_anchor']) if t.get('source_anchor') else '')

def fix_mark(x):
    """(chữ cũ, chữ mới) để tô đậm trong báo cáo: dùng find/replace nếu có, không thì so hai chuỗi, nới mỗi bên một ký tự."""
    if x.get('find'): return (x['find'], x['replace'])
    b, a = x['before'], x['after']
    p = 0
    while p < min(len(a), len(b)) and a[p] == b[p]: p += 1
    q = 0
    while q < min(len(a), len(b)) - p and a[-1 - q] == b[-1 - q]: q += 1
    p = max(p - 1, 0); q = max(q - 1, 0)
    return (b[p:len(b) - q], a[p:len(a) - q])

# Dấu nối ẩn (U+00AD) trong lời dịch: mắt không thấy. Giữ nguyên, trong sổ hiện bằng [U+00AD].
HIDDEN = [('bi-vb-4-5-10', 12), ('bu-vb-3-8', 14), ('bu-vb-6-6-8', 3), ('bu-vb-7-3', 15)]

# (mã bài, khối, số của khối trước, khối này, khối sau; loại; ghi chú)
PARA_NO = [
    ('bu-vb-2-1', 23, (17, None, 19), 'thiếu số đoạn', 'có thể thiếu "18." (khối trước là 17., khối sau là 19.)'),
    ('bu-vb-2-1', 73, (None, None, 3), 'thiếu số đoạn', 'có thể thiếu "2." (khối sau là 3.; BJT ghi 2)'),
    ('bu-vb-2-2', 60, (4, 4, 6), 'số đoạn lặp', 'có thể là "5." (khối trước cũng ghi 4., khối sau là 6.; BJT ghi 5)'),
    ('bu-vb-3-13', 40, (None, 13, None), 'số đoạn lệch', 'bản Việt nhảy từ 13. sang 15. (khối 42), BJT nhảy từ 12. sang 14.; có thể là "14." hoặc hai bản đánh số khác nhau'),
]

def rows():
    out = []
    # chỗ đã thêm dấu cách (từ translation.fixes)
    import glob
    for f in sorted(glob.glob(os.path.join(D, 'vinaya', '*.json')) + glob.glob(os.path.join(D, 'khuddaka', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        if d['translation'].get('source_format') == 'pdf': continue    # Tạng Luật từ tập 4 có danh sách riêng: tech-fixes-khandhaka.json
        for x in d['translation'].get('fixes', []):
            lab = FIX_LABEL[x['kind']] + (' (chú thích %d)' % x['footnote'] if 'footnote' in x else '')
            out.append((src_of(d), d['id'], x['unit'], lab, x['before'], 'đã sửa: %s → "%s"' % (FIX_ACTION[x['kind']], x['after']), x['date'], fix_mark(x)))
    for i, n, needle, kind, note, day in ITEMS:
        d = doc(i)
        if (i, n, needle) in BY_PDF:
            ctx, action, mark = pdf_done(i, n, BY_PDF[i, n, needle])
            out.append((src_of(d), i, n, kind, ctx, action, day, mark)); continue
        u = next(u['vi'] for u in d['units'] if u['n'] == n)
        m = re.search(needle, u)
        if not m: raise SystemExit('Không thấy "%s" ở %s khối %d' % (needle, i, n))
        ctx = sf.context(u, m.start(), m.end())
        out.append((src_of(d), i, n, kind, ctx, GIU + ('; ' + note if note else ''), day, (m.group(0), m.group(0).split(' ')[0])))
    for i, n in HIDDEN:
        d = doc(i)
        if (i, n) == ('bu-vb-3-8', 14):
            ctx, action, _ = pdf_done(i, n, 'B5')
            out.append((src_of(d), i, n, 'dấu nối ẩn (U+00AD), mắt không thấy', ctx, action, '22/12/2026', None)); continue
        u = next(u['vi'] for u in d['units'] if u['n'] == n)
        if u.count('\u00ad') != 1: raise SystemExit('Không thấy đúng một dấu nối ẩn ở %s khối %d' % (i, n))
        k = u.index('\u00ad'); alone = not u.strip('\u00ad ')
        out.append((src_of(d), i, n, 'dấu nối ẩn (U+00AD), mắt không thấy', u[max(0, k - 40):k + 25].replace('\u00ad', '[U+00AD]').strip(),
            GIU + ('; cả khối chỉ có dấu này' if alone else ''), '22/12/2026', None))
    # thiếu số đoạn: các đoạn đánh số 6 rồi 8
    d = doc('bu-vb-7-3'); nums = [u.get('para_no') for u in d['units'] if u.get('para_no')]
    if 6 not in nums or 7 in nums or 8 not in nums: raise SystemExit('Số đoạn của bu-vb-7-3 đã đổi')
    out.append((src_of(d), 'bu-vb-7-3', 15, 'thiếu số đoạn', 'các đoạn đánh số "6." (khối 14) rồi "8." (khối 17), khối 15 không có số',
        GIU + '; có thể khối 15 là "7." (BJT ghi 7)', '22/12/2026', None))
    # số đoạn thiếu hoặc lặp ở Pārājika 1 và 2: khối đang xét kèm số của khối ngay trước và ngay sau
    for i, n, want, kind, note in PARA_NO:
        nos = {u['n']: u.get('para_no') for u in doc(i)['units']}
        if (nos[n - 1], nos[n], nos[n + 1]) != want: raise SystemExit('Số đoạn quanh %s khối %d đã đổi' % (i, n))
        u = next(u['vi'] for u in doc(i)['units'] if u['n'] == n)
        out.append((src_of(doc(i)), i, n, kind, ' '.join(u.split()[:12]) + ' …', GIU + '; ' + note, '23/12/2026', None))
    # lỗi trong chú thích của dịch giả (chú thích 23, gắn ở khối 49)
    d = doc('bu-vb-2-1'); note = next(f['vi'] for f in d['footnotes'] if f['n'] == 23)
    if note.count('Parāraṇā') != 1: raise SystemExit('Chú thích 23 của bu-vb-2-1 đã đổi')
    k = note.index('Parāraṇā')
    out.append((src_of(d), 'bu-vb-2-1', 49, K_GO + ' (chú thích 23)', sf.context(note, k, k + len('Parāraṇā')),
        GIU + '; có thể là "Pavāraṇā"; cùng câu có "asaṃvàso", có thể là "asaṃvāso"', '23/12/2026', None))
    # số thứ tự tiêu đề trùng
    d = doc('bu-vb-6-4-4-b'); out.append((src_of(d), 'bu-vb-6-4-4-b', 1, 'số thứ tự tiêu đề trùng',
        'hai tiêu đề cùng mang số "6. 4. 4." ("…VỀ NGƯỜI MẸ CỦA KĀṆĀ" và "…THỨ NHẤT VỀ NGĂN (VẬT THỰC)"); tiêu đề kế tiếp là "6. 4. 6."',
        GIU + '; có thể số đúng là 6. 4. 5.; kho đặt mã bài thứ hai là bu-vb-6-4-4-b', '20/12/2026', None))
    # tiêu đề nghi ghi nhầm loại (Sư và TK1 ghi 21/12/2026)
    d = doc('bu-vb-2-4'); u = next(u['vi'] for u in d['units'] if u['n'] == 1)
    if '2. 4. CHƯƠNG PĀRĀJIKA THỨ TƯ' not in u: raise SystemExit('Không thấy tiêu đề bu-vb-2-4')
    out.append((src_of(d), 'bu-vb-2-4', 1, 'tiêu đề nghi ghi nhầm loại (ghi "CHƯƠNG", các điều trước ghi "ĐIỀU")',
        '2. 4. CHƯƠNG PĀRĀJIKA THỨ TƯ', GIU + '; có thể là "2. 4. ĐIỀU PĀRĀJIKA THỨ TƯ"', '21/12/2026', ('CHƯƠNG', 'ĐIỀU')))
    return out

HEAD = """# Sổ lỗi nguồn (gom để báo cáo ngài Indacanda một lần cuối)

Sư dặn 20/12/2026: ghi chép các lỗi gặp ở nguồn `tamtangpaliviet.net`, để cuối đợt tổng hợp báo cáo ngài một lần. **Kho này không sửa lời dịch.** Từ 21/12/2026 ngài Indacanda cho phép sửa lỗi kỹ thuật và Sư dặn sửa luôn các lỗi đã ghi (xem `LICENSE-NOTE.md` điều 7): chỗ đã sửa ghi "đã sửa" ở cột Xử lý (danh sách ở `tech-fixes.json`; tệp HTML gốc giữ nguyên), chỗ chưa sửa ghi "giữ nguyên, chờ ngài". Báo cáo gửi ngài ở `BAO-CAO-INDACANDA-2026-12-21.md` (lưu ở kho docs). Ngoại lệ duy nhất: chỗ chữ thường, dấu câu, chữ hoa dính liền ("tai.Kín") được thêm đúng một dấu cách (xem `SPACE-FIXES.md`).

Mỗi dòng có tệp nguồn (và neo), mã bài kèm số khối trong tệp JSON của bài, loại lỗi và trích đoạn đủ để tìm lại. Dòng "đã thêm dấu cách" cho chữ trước khi thêm; các dòng còn lại trích đúng chữ trong nguồn. Mục lục và danh sách chữ viết tắt lặp lại ở mỗi tập nên có thể có cùng một lỗi ở ba nơi.

Cách quét (20/12/2026): dính chữ dạng chữ thường + dấu câu + chữ hoa; chữ Việt không đúng cấu tạo âm tiết; chữ lặp liền nhau; dấu cách thừa trước dấu câu. Chưa quét: thiếu dấu thanh, sai chữ nhưng vẫn đúng cấu tạo, lỗi trong chữ Pāli. Chữ lặp hợp lệ (năm năm, mau mau, lâu lâu, hãy đi đi, chim đa đa…) không ghi.

"""
def table():
    r = rows(); r.sort(key=lambda x: (x[0], x[2] if isinstance(x[2], int) else 0))
    L = ['| Số | Tệp nguồn (neo) | Mã bài · khối | Loại | Trích đoạn | Xử lý | Ghi ngày |', '|---|---|---|---|---|---|---|']
    for k, x in enumerate(r, 1):
        L.append('| %d | `%s` | `%s` · %d | %s | "%s" | %s | %s |' % ((k, x[0], x[1], x[2], x[3], x[4].replace('|', '\\|'), x[5], x[6])))
    return '\n'.join(L) + '\n', len(r)

if __name__ == '__main__':
    t, n = table()
    if sys.argv[1:] == ['check']:
        cur = open(os.path.join(D, 'SOURCE-ERRORS.md'), encoding='utf-8').read()
        if t not in cur: raise SystemExit('SOURCE-ERRORS.md không khớp dữ liệu: chạy write')
        print('ĐẠT: %d dòng khớp dữ liệu' % n); sys.exit(0)
    if sys.argv[1:] == ['write']:
        open(os.path.join(D, 'SOURCE-ERRORS.md'), 'w', encoding='utf-8').write(HEAD + t + '\nKhông ghi vào sổ: chữ viết tắt kiểu "Vin.A. iii, 5" (đúng quy ước); chữ "biệt biệt giải thoát" trong danh sách từ tương đương (đúng, hai chữ "biệt", Sư xác nhận 21/12/2026).\n')
    print('%d dòng' % n)
