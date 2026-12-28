# Dựng sổ đối chiếu Tạng Luật bản Việt từ tập 4 (KHANDHAKA-CHECK.md, lưu ở kho docs): cấu trúc, số đoạn so với BJT, chỗ nghi còn trong PDF.
# Chỉ ghi sổ, không sửa dữ liệu. Dùng: python3 -I tools/tamtang_khandhaka_check.py write | check
import difflib, glob, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
VI, BJT = os.path.join(D, 'tamtangpaliviet'), os.path.join(D, 'pali', 'bjt')
# Sổ này dùng để báo người dịch nên không nằm trong kho: lưu ở kho docs. Dựng và kiểm ở thư mục cục bộ này (mặc định reports-local/, đã bỏ qua trong git).
REPORT_DIR = os.environ.get('TIPITAKA_REPORT_DIR') or os.path.join(os.path.dirname(D), 'reports-local')
OUT = os.path.join(REPORT_DIR, 'KHANDHAKA-CHECK.md')
SUSPECTS = [   # (mã bài, chữ trong PDF, số lần, loại); chỉ ghi chỗ còn trong PDF, vì PDF là bản chính
    ('mv-front-v4', 'akaranīyāni', 1, 'chữ Pāli ở mục lục'), ('mv-front-v4', 'Upsathappamukhasammuti', 1, 'chữ Pāli ở mục lục'),
    ('mv-front-v4', 'pātimokkhudeso', 1, 'chữ Pāli ở mục lục'), ('mv-front-v4', 'Vatthuṭhapanaṃ', 1, 'chữ Pāli ở mục lục'),
    ('mv-1-1', 'nên nên', 2, 'chữ lặp'), ('mv-1-1', 'các các', 1, 'chữ lặp'), ('mv-1-1', 'vào vào', 1, 'chữ lặp'),
    ('mv-1-2', '1.Những', 1, 'dính số đoạn'), ('mv-1-3', 'lửa lửa', 1, 'chữ lặp'), ('mv-1-3', 'bháy rực', 1, 'chữ gõ'),
    ('mv-1-7', 'trongkhi', 1, 'dính chữ'), ('mv-1-7', 'mhóm', 1, 'chữ gõ'), ('mv-1-7', 'đưc', 1, 'chữ gõ'),
    ('mv-2-3', 'Pāti-mokkha', 2, 'gạch nối giữa chữ'), ('mv-3-2', 'trở lại.,[3] này', 1, 'dấu câu'), ('mv-4-1', 'bốn vị,thỉnh', 1, 'dính chữ'),
    ('mv-5', 'vào vào', 1, 'chữ lặp'), ('mv-5', 'tai tai', 1, 'chữ lặp'), ('mv-5', 'đại dức', 1, 'chữ gõ'), ('mv-5', 'rằng :', 1, 'dấu cách thừa'),
    ('mv-appendix-v4', 'dasabhi cupeto', 1, 'chữ Pāli rời'),
    # Tập 5
    ('mv-front-v5', 'giải phẩu', 1, 'chữ gõ'), ('mv-front-v5', 'đống thời', 1, 'chữ gõ'), ('mv-front-v5', 'đại điện', 1, 'chữ gõ'),
    ('mv-front-v5', 'phát triến', 1, 'chữ gõ'), ('mv-front-v5', 'Āpattiyā appaṭinissagge', 1, 'chữ Pāli ở mục lục'),
    ('mv-front-v5', 'adassane kkhepanīya', 1, 'chữ Pāli ở mục lục'), ('mv-front-v5', 'appaṭinissagge kkhepanīya', 1, 'chữ Pāli ở mục lục'),
    ('mv-front-v5', 'vivāda-kathā', 2, 'gạch nối giữa chữ'),
    ('mv-6-1', 'ở thế gian ở thế gian', 1, 'chữ lặp'), ('mv-6-1', 'vacaṃ', 1, 'chữ Pāli'), ('mv-6-1', 'lãnh?”Các', 1, 'dính chữ'),
    ('mv-6-1', '54 Vào', 1, 'thiếu dấu chấm sau số đoạn'), ('mv-6-1', 'rồi ?', 1, 'dấu cách thừa'),
    ('mv-6-2', 'tỳ-khưu', 1, 'gạch nối giữa chữ'), ('mv-6-3', 'Andhakavindaṃ', 1, 'chữ Pāli'), ('mv-6-3', 'đứcThế', 1, 'dính chữ'),
    ('mv-6-3', 'Ānanada', 1, 'chữ gõ'), ('mv-6-5', 'Bimbisāsa', 1, 'chữ gõ'), ('mv-6-5', 'Meṇḍakanàng', 1, 'dính chữ'),
    ('mv-6-5', 'ngồì', 1, 'chữ gõ'), ('mv-6-5', 'ngưòi', 1, 'chữ gõ'), ('mv-7-1', 'với với', 1, 'chữ lặp'), ('mv-7-1', 'chờ đời', 1, 'chữ gõ'),
    ('mv-7-2', 'ra khỏi ranh,', 1, 'thiếu chữ'), ('mv-8-1', 'Komāra-bhacca', 1, 'gạch nối giữa chữ'), ('mv-8-2', 'Bāraṇasī', 1, 'chữ Pāli'),
    ('mv-8-3', 'bệnh bệnh', 1, 'chữ lặp'), ('mv-8-3', 'cho đên', 1, 'chữ gõ'), ('mv-9-1', 'không ?', 1, 'dấu cách thừa'),
    ('mv-9-2', '19 - ', 1, 'thiếu dấu chấm sau số đoạn'), ('mv-9-3', 'pārivāsa', 2, 'chữ Pāli'), ('mv-10-1', 'điều nầy', 1, 'chữ gõ'),
    ('mv-10-2', 'rằng: :', 1, 'dấu câu'), ('mv-10-2', 'Mahā-cunda', 1, 'gạch nối giữa chữ'), ('mv-10-2', 'Anātha-piṇḍika', 1, 'gạch nối giữa chữ'),
    ('mv-appendix-v5', 'nội dụng', 1, 'chữ gõ'),
    # Tập 6
    ('cv-front-v6', 'đại điện', 1, 'chữ gõ'), ('cv-front-v6', 'phát triến', 1, 'chữ gõ'), ('cv-front-v6', 'Ā kaṅkhamāna', 6, 'chữ Pāli rời ở mục lục'),
    ('cv-front-v6', 'ukkhepanīya-kammaṃ', 1, 'gạch nối giữa chữ'), ('cv-front-v6', 'PĀRIVĀSIKAKKKHANDHAKAṂ', 1, 'chữ Pāli ở mục lục'),
    ('cv-front-v6', 'Abbhanāraha', 1, 'chữ Pāli ở mục lục'), ('cv-front-v6', 'Pakkapaṭicchanna', 1, 'chữ Pāli ở mục lục'),
    ('cv-1-3', 'bị bị', 1, 'chữ lặp'), ('cv-3-1', 'Dứt hình phạt parivāsa của nhóm ba tội', 1, 'câu kết khác tiêu đề'),
    ('cv-3-2', 'tháng.―', 3, 'dấu câu'), ('cv-3-2', 'hay là nên thỉnh', 1, 'thiếu chữ'), ('cv-3-6', 'nghi ngờ,vị', 1, 'dính chữ'),
    ('cv-3-9', 'saṅghā-disesa', 1, 'gạch nối giữa chữ'), ('cv-3-11', 'hphạt', 2, 'chữ gõ'),
    ('cv-3-11', 'không được trong sạch thứ nhì', 1, 'câu kết khác tiêu đề'), ('cv-4-2', 'Daba Mallaputta', 1, 'chữ Pāli'),
    ('cv-4-2', 'Malla-putta', 1, 'gạch nối giữa chữ'), ('cv-4-5', 'đúngPháp', 1, 'dính chữ'), ('cv-4-6', 'kếtvới', 1, 'dính chữ'),
    ('cv-4-9', 'đưa đưa', 1, 'chữ lặp'), ('cv-appendix-v6', 'Luậṭ', 1, 'chữ gõ'), ('cv-appendix-v6', 'Rhydavis', 1, 'tên riêng'),
    # Tập 7
    ('cv-front-v7', 'đống thời', 1, 'chữ gõ'), ('cv-front-v7', 'đại điện', 1, 'chữ gõ'), ('cv-front-v7', 'phát triến', 1, 'chữ gõ'),
    ('cv-front-v7', 'TIỂU SỰ :', 1, 'dấu cách thừa'), ('cv-front-v7', 'Upajjahāyavattaṃ', 1, 'chữ Pāli ở mục lục'),
    ('cv-5-1', 'Pháp thoại thoại', 2, 'chữ lặp'), ('cv-5-2', 'giương soi', 1, 'chữ gõ'), ('cv-5-2', 'đã đã', 1, 'chữ lặp'),
    ('cv-6-1', '-Này', 3, 'thiếu dấu cách, thiếu dấu mở ngoặc kép'), ('cv-6-2', 'Anātha-piṇḍika', 1, 'gạch nối giữa chữ'), ('cv-6-2', 'Upanananda', 1, 'chữ Pāli'),
    ('cv-7-1', 'Manānāma', 1, 'chữ Pāli'), ('cv-7-1', 'đức Thế Tôn đức Thế Tôn', 1, 'chữ lặp'), ('cv-7-1', 'Ajātasattuđã', 1, 'dính chữ'),
    ('cv-7-2', 'Ajātasatthu', 1, 'chữ Pāli'), ('cv-7-3', 'Vesali', 1, 'chữ Pāli'), ('cv-7-3', 'về về', 2, 'chữ lặp'), ('cv-8-14', 'mànatta', 1, 'chữ Pāli'),
    ('cv-10-1', 'Uppalavanṇṇā', 1, 'chữ Pāli'), ('cv-10-2', 'đã đã', 1, 'chữ lặp'), ('cv-10-2', 'này này', 1, 'chữ lặp'), ('cv-10-2', 'trong trong', 1, 'chữ lặp'),
    ('cv-11', 'ngheo theo', 1, 'chữ gõ'), ('cv-12-2', 'Sabbakāmi ', 2, 'chữ Pāli'),
    # Tập 8
    ('pv-front-v8', 'đống thời', 1, 'chữ gõ'), ('pv-front-v8', 'phát triến', 1, 'chữ gõ'),
    ('pv-front-v8', '3. VIPATTIVĀRO - PHÂN TÍCH GIỚI TỲ KHƯU NI', 1, 'tên phần ở mục lục khác chánh văn'),
    ('pv-1-1-1', 'Buddha-rakkhita', 1, 'gạch nối giữa chữ'), ('pv-1-1-1', 'thêm,.', 1, 'dấu câu'), ('pv-1-1-3', 'với với', 4, 'chữ lặp'),
    ('pv-1-1-3', 'tambapaṇṇī', 1, 'chữ Pāli'), ('pv-1-2-2', 'thullaccaya;.', 1, 'dấu câu'), ('pv-2-1-2', 'tỳ khưu ni tỳ khưu ni', 1, 'chữ lặp'),
    ('pv-3-2', '(Gây )', 1, 'dấu cách thừa'), ('pv-4-0', 'saṅghā-disesa', 2, 'gạch nối giữa chữ'),
    # Tập 9
    ('pv-6-3', 'sạchh', 2, 'chữ gõ'), ('pv-7-2', 'TRẢ LỞI', 1, 'chữ gõ'), ('pv-9-3', 'điều aniya là', 1, 'chữ Pāli'), ('pv-9-3', 'nhiệm vự', 1, 'chữ gõ'),
    ('pv-10-3', 'Được được', 3, 'chữ lặp'), ('pv-10-8', '(sam-āpatti)', 1, 'gạch nối giữa chữ'), ('pv-13-1', 'kính trọng.’”', 1, 'thiếu dấu mở ngoặc kép'),
    ('pv-15-0', 'v.v...).', 1, 'thiếu dấu mở ngoặc đơn'), ('pv-15-2', 'chô ngụ', 2, 'chữ gõ'), ('pv-16-1', '1 PHẨM', 1, 'thiếu dấu chấm sau số phẩm'),
    ('pv-16-5', 'có năm yếu tố.’', 1, 'dấu đóng ngoặc thừa'), ('pv-17', 'người người', 1, 'chữ lặp'), ('pv-18', '51 .', 1, 'dấu cách thừa'),
    ('pv-19', 'này tỳ khưu, ‘ vị ấy', 1, 'dấu đóng ngoặc in thành dấu mở'), ('pv-19', 'cười, ?', 1, 'dấu câu'),
    ('pv-20-5', 'tiền bối ờ nơi', 1, 'chữ gõ'), ('pv-20-5', 'Jambu-dīpa', 1, 'gạch nối giữa chữ'),
    ('pv-appendix-v9', 'ba-la-đề đề-xá-ni', 1, 'thiếu gạch nối'), ('pv-appendix-v9', 'Khandakapucchā', 1, 'chữ Pāli'), ('pv-appendix-v9', 'pubbātīnaṃ', 1, 'chữ Pāli'),
    ('pv-6-2', 'và và', 1, 'chữ lặp ở chú thích cuối trang'), ('pv-appendix-v9', 'khằng định', 1, 'chữ gõ'), ('pv-appendix-v9', 'saṇgho', 1, 'chữ Pāli'),
    ('pv-appendix-v9', 'vị ấy” (VinA. vii, 1342)', 1, 'dấu ngoặc kép không khớp dấu mở'), ('pv-appendix-v9', 'lưỡng căn?’ (', 1, 'dấu ngoặc đơn không khớp dấu mở'),
    ('pv-appendix-v9', 'nói dối (VinA. vii, 1342-1343)', 1, 'thiếu dấu đóng ngoặc'), ('pv-appendix-v9', 'ngoại đạo: Mahāvagga', 1, 'thiếu dấu mở ngoặc đơn')]
VOLUMES = {    # tập -> (tiền tố, tên, câu về số trang, [chỗ sách không khớp nhau])
    4: ('mv', 'Đại Phẩm I', 'từ trang 3 đến 517', [
        'Trang tệp 311 (trang in 269): phần phụ chú có mục "Chừa ra khoảng cách giữa các ranh giới", trong câu không có dấu [*] trỏ tới. Mục này chỉ nằm ở `mv-appendix-v4`.',
        'PDF không in tiêu đề tụng phẩm, chỉ có câu kết. Bài chia theo câu kết, `closing_title_vi` ghi nguyên văn. Chương II: "Tụng phẩm thứ ba." đứng ngay sau câu kết chương nên vẫn thuộc `mv-2-3`.']),
    5: ('mv', 'Đại Phẩm II', 'từ trang 3 đến 377', [
        'Phần phụ chú in "TRANG 79" cho mục "Y của gia chủ", nhưng dấu [*] và lời câu ấy ở trang in 179 (trang tệp 219). Lời phụ chú được gắn vào đúng câu ở `mv-8-1`; phần phụ chú ở `mv-appendix-v5` giữ nguyên chữ in.',
        'Trang tệp 418 in lại y nguyên phần tóm lược chương X của trang 417, đầu trang tiếng Pāli, số trang 380. Đây là trang in lặp nên không nạp.',
        'Trang in 207 (trang tệp 247): hai chỗ trong câu cùng trỏ tới một chú thích số 1. Ở `mv-8-3` cả hai cùng mang số [1].',
        'Trang in 175 (trang tệp 215): hai đoạn liền nhau cùng in số 52, đoạn sau là số 53 ở BJT.',
        'Chương VII: "Dứt tụng phẩm ‘cầm lấy.’" là câu kết tụng phẩm duy nhất của chương, phần còn lại là `mv-7-2`.']),
    6: ('cv', 'Tiểu Phẩm I', 'từ trang 3 đến 435', [
        'Tập này không có câu kết tụng phẩm. Bài chia theo mục có đánh số của sách (chương I có 7 mục, II có 5, III có 11, IV có 9), khớp mục lục và cách chia của BJT; `part_title_vi` ghi nguyên văn tiêu đề mục.',
        'Bài `cv-3-1`: tiêu đề in "HÌNH PHẠT MĀNATTA CỦA NHÓM BA TỘI", câu kết in "Dứt hình phạt parivāsa của nhóm ba tội." BJT: "tikāpattimānattaṃ niṭṭhitaṃ".',
        'Bài `cv-3-11`: tiêu đề in "CHÍN TRƯỜNG HỢP ĐƯỢC TRONG SẠCH THỨ NHÌ", câu kết in "Dứt chín trường hợp không được trong sạch thứ nhì". BJT: "dutiyamūlāyapaṭikassanavisuddhinavakaṃ niṭṭhitaṃ", tức là được trong sạch.',
        'Chương IV, mục 9: mục lục ghi "Cách làm lắng dịu sự tranh tụng", tiêu đề ở chánh văn in "CÁCH GIẢI QUYẾT SỰ TRANH TỤNG".',
        'Trang tệp 478 là trang trắng có in số 437, trang 479 (phần phụ chú) cũng in số 437. Không có chữ nào bị bỏ. Trong chánh văn không có trang in lặp, không có mục phụ chú nào in nhầm số trang.',
        'Chỗ lược "―nt―" và "―(như trên)―" cùng dùng xen nhau trong tập; giữ nguyên như in.']),
    7: ('cv', 'Tiểu Phẩm II', 'từ trang 3 đến 599', [
        'Chương VI, VII, IX, X, XII chia theo câu kết tụng phẩm; chương VIII chia theo 14 mục có đánh số; chương XI là một bài. Chương V chỉ in câu kết "Tụng phẩm thứ nhì." và tiêu đề "TỤNG PHẨM THỨ BA", không có câu kết của tụng phẩm thứ nhất, nên `cv-5-1` gồm cả hai tụng phẩm đầu.',
        'Chương V in tiêu đề "1. CÁC TIỂU SỰ:" mà không có mục 2.',
        'Chương IX, trang tệp 499 (`cv-9-2`, khối 17) và chương XII, trang tệp 607 (`cv-12-1`, khối 7): lời vẫn đủ, chỉ thiếu số đoạn 17 và 3 so với BJT.',
        'Chương XII ở BJT đánh số lại từ 1 cho mười sự việc; bản Việt dùng số La Mã nhỏ (ii., iii.) hoặc không đánh số.']),
    8: ('pv', 'Tập Yếu I', 'từ trang 3 đến 395', [
        'Tập Yếu không chia chương I, II… như Đại Phẩm và Tiểu Phẩm, mà chia bộ, phần, chương, phẩm có đánh số. Mã bài ghi đủ các cấp: `pv-1-1-5-3` là bộ 1 (Đại Phân Tích), phần 1, chương 5, phẩm 3. Cột "Chương" ở bảng trên là bộ.',
        'Phần Phân Tích Cách Dàn Xếp đánh số tiếp (6 đến 21) từ Sự Trùng Lặp Liên Tục nên cùng bộ 4; Phần Câu Hỏi Bao Nhiêu không in số, đứng trước phần 1, là `pv-4-0`.',
        'Mục lục in trang 80 cho chương Pāṭidesanīya (Đại Phân Tích), chánh văn bắt đầu ở trang 88. Các bài khác khớp mục lục.',
        'Mục lục in "3. VIPATTIVĀRO - PHÂN TÍCH GIỚI TỲ KHƯU NI" (trang 270), chánh văn in "3. PHẦN SỰ HƯ HỎNG:". Mục lục in "Quy Định Ở Đâu", chánh văn in "Quy Định Tại Đâu".',
        'Bài kệ về các vị trưởng lão kế thừa Tạng Luật (`pv-1-1-1`, `pv-2-1-1`): bản Việt đánh số La Mã i. đến xiv., BJT đánh số 1 đến 14.',
        '`pv-4-21` có một chỗ gộp số ("2 - 3."), BJT đánh riêng 2 và 3.']),
    9: ('pv', 'Tập Yếu II', 'từ trang 3 đến 319', [
        'Tập này không đánh số bộ; mã bài đánh số tiếp tập 8, từ bộ 5 (Các Câu Hỏi về Bộ Hợp Phần) đến bộ 20 (Năm Phẩm), cùng số với cách chia của BJT. Lời của bộ đứng trước tiêu đề phần đầu tiên là phần 0 (`pv-9-0`, `pv-10-0`, `pv-14-0`, `pv-15-0`).',
        'Mục lục in trang 162 cho phần "Sự Thẩm Vấn của Vị Xét Xử" (`pv-14-1`), chánh văn bắt đầu ở trang 164. Mục lục ghi riêng "Tóm Lược Nhóm Năm Phẩm" (trang 316), dữ liệu để ở cuối `pv-20-5`.',
        'Trang in 307 (trang tệp 347, `pv-20-1`): trong câu in các dấu "[m] … [m] … [o]", phần phụ chú có [m], [n], [o]. Lời phụ chú gắn theo thứ tự nên dấu [m] sau nhận mục [n].',
        'Dấu phụ chú ở tập này in [a], [b]… vì một trang có nhiều dấu; ba chỗ vẫn in [*].'])}


def load(path):
    with open(path, encoding='utf-8') as f: return json.load(f)


def natural(path): return [int(x) for x in re.findall(r'-(\d+)', os.path.basename(path))]


def chapters(prefix, volume):
    out = {}
    for f in sorted(glob.glob(os.path.join(VI, 'vinaya', prefix + '-[0-9]*.json')), key=natural):
        d = load(f)
        if d['translation']['volume'] == volume: out.setdefault(d['chapter_no'], []).append(d)
    return out


def pali_numbers(prefix, chapter):
    """[(trang BJT, số đoạn)] của một chương; ranh giới chương lấy ở units-bjt.json."""
    first = {}    # chương -> chỗ bắt đầu của bài đầu tiên (Tiểu Phẩm: vp-cv-1-1, vp-cv-3-1-1)
    for u in load(os.path.join(D, 'pali', 'units-bjt.json'))['units']:
        m = re.match(r'vp-%s-(\d+)(-|$)' % prefix, u['id'])
        if m: first.setdefault(int(m[1]), u['start'])
    starts = [first[n] for n in sorted(first)]
    (name, page, entry), after = starts[chapter - 1], starts[chapter] if chapter < len(starts) else None
    out = []
    for p in load(os.path.join(BJT, name + '.json'))['pages']:
        for k, e in enumerate(p['entries']):
            at = (p['pageNum'], k)
            if at < (page, entry) or after and after[0] == name and at >= tuple(after[1:]): continue
            m = re.match(r'(\d+)\.\s*\S', e['text'])
            if m and e['type'] not in ('heading', 'centered'): out.append((p['pageNum'], int(m[1])))
    return out


def number_gaps(prefix, volume):
    rows, totals = [], []
    for no, docs in chapters(prefix, volume).items():
        vi = [(d['id'], u['n'], u['para_no']) for d in docs for u in d['units'] if u.get('para_no')]
        pali = pali_numbers(prefix, no)
        totals.append((no, docs, len(vi), len(pali)))
        for tag, a, b, x, y in difflib.SequenceMatcher(None, [n for _, n in pali], [v[2] for v in vi], False).get_opcodes():
            if tag == 'equal': continue
            near = vi[min(x, len(vi) - 1)]
            rows.append((no, ', '.join('%d (tr. %d)' % (n, p) for p, n in pali[a:b]) or '—', ', '.join(str(v[2]) for v in vi[x:y]) or '—', '`%s` · %d' % near[:2]))
    return rows, totals


def suspects(volume):
    for text_id, needle, count, kind in SUSPECTS:
        d = load(os.path.join(VI, 'vinaya', text_id + '.json')); found = 0
        if d['translation']['volume'] != volume: continue
        for u in d['units'] + [n for n in d['footnotes'] if n['source'] == 'footnote']:    # lời phụ chú đã có ở bài appendix
            for m in re.finditer(re.escape(needle), u['vi']):
                found += 1; a, b = max(0, m.start() - 30), m.end() + 25
                yield text_id, u['n'], u['pdf_page'], kind, needle, ('…' if a else '') + u['vi'][a:b].replace('|', '\\|') + ('…' if b < len(u['vi']) else '')
        if found != count: raise SystemExit('"%s" ở %s: thấy %d chỗ, sổ ghi %d' % (needle, text_id, found, count))


def section(volume):
    prefix, name, printed, notes = VOLUMES[volume]
    gaps, totals = number_gaps(prefix, volume)
    first = next(iter(totals))[1][0]['translation']
    L = ['## Tập %d (%s)' % (volume, name), '', 'PDF `%s`, SHA-256 `%s`.' % (first['source_url'].split('/')[-1], first['source_file_sha256']), '',
         '| Chương | Số bài | Trang PDF | Khối | Số đoạn bản Việt | Số đoạn BJT |', '|---|---|---|---|---|---|']
    L += ['| %s | %d | %d–%d | %d | %d | %d |' % (docs[0]['chapter_vi'], len(docs), docs[0]['translation']['pdf_pages'][0], docs[-1]['translation']['pdf_pages'][1],
          sum(len(d['units']) for d in docs), v, p) for no, docs, v, p in totals]
    L += ['', 'Trang Việt là các trang lẻ, số trang in chạy liền %s, không thiếu trang nào. Mỗi dòng của PDF có mặt đúng một lần trong dữ liệu (`tools/test_tamtang_ingest_khandhaka.py`).' % printed, '',
          '### Số đoạn lệch giữa bản Việt và BJT', '',
          'So dãy số đoạn từng chương, rồi đọc các khối quanh chỗ lệch: lời vẫn đủ, chỉ khác cách đánh số hoặc cách ngắt đoạn.', '',
          '| Chương | Số ở BJT | Số ở bản Việt | Gần khối |', '|---|---|---|---|']
    L += ['| %d | %s | %s | %s |' % r for r in gaps]
    L += ['', '### Chỗ nghi còn trong PDF', '', '| Mã bài · khối | Trang tệp PDF | Loại | Chữ ở PDF | Trích đoạn |', '|---|---|---|---|---|']
    L += ['| `%s` · %d | %d | %s | "%s" | %s |' % r for r in suspects(volume)]
    return L + ['', '### Chỗ sách không khớp nhau', ''] + ['- ' + n for n in notes] + ['']


def report():
    L = ['# Sổ đối chiếu Tạng Luật bản Việt, từ tập 4', '',
         'Dựng bằng `tools/tamtang_khandhaka_check.py`; không sửa tay. **Chữ trong dữ liệu lấy thẳng từ PDF, bản chính của ngài Indacanda, không sửa chữ hay dấu nào.** Bản HTML là bản dịch trước, chỉ giữ để tra cứu. Sổ này dùng nội bộ; chỗ nghi dưới đây còn trong PDF nên là ứng viên cho danh sách báo ngài, chờ Sư xem.', '']
    for volume in VOLUMES: L += section(volume)
    return '\n'.join(L)


if __name__ == '__main__':
    text = report()
    if sys.argv[1:] == ['write']:
        os.makedirs(REPORT_DIR, exist_ok=True)
        with open(OUT, 'w', encoding='utf-8') as f: f.write(text)
    elif sys.argv[1:] == ['check']:
        if not os.path.exists(OUT):
            print('BỎ QUA: chưa có %s (sổ lưu ở kho docs); chép về rồi đặt TIPITAKA_REPORT_DIR để kiểm' % os.path.basename(OUT))
            raise SystemExit(0)
        with open(OUT, encoding='utf-8') as f:
            if f.read() != text: raise SystemExit('KHANDHAKA-CHECK.md không khớp dữ liệu: chạy write')
        print('ĐẠT: sổ đối chiếu khớp dữ liệu')
    else: raise SystemExit('Dùng: write | check')
