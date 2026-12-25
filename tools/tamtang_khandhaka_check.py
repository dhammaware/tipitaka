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
    ('mv-appendix-v5', 'nội dụng', 1, 'chữ gõ')]
VOLUMES = {    # tập -> (tiền tố, tên, câu về số trang, [chỗ sách không khớp nhau])
    4: ('mv', 'Đại Phẩm I', 'từ trang 3 đến 517', [
        'Trang tệp 311 (trang in 269): phần phụ chú có mục "Chừa ra khoảng cách giữa các ranh giới", trong câu không có dấu [*] trỏ tới. Mục này chỉ nằm ở `mv-appendix-v4`.',
        'PDF không in tiêu đề tụng phẩm, chỉ có câu kết. Bài chia theo câu kết, `closing_title_vi` ghi nguyên văn. Chương II: "Tụng phẩm thứ ba." đứng ngay sau câu kết chương nên vẫn thuộc `mv-2-3`.']),
    5: ('mv', 'Đại Phẩm II', 'từ trang 3 đến 377', [
        'Phần phụ chú in "TRANG 79" cho mục "Y của gia chủ", nhưng dấu [*] và lời câu ấy ở trang in 179 (trang tệp 219). Lời phụ chú được gắn vào đúng câu ở `mv-8-1`; phần phụ chú ở `mv-appendix-v5` giữ nguyên chữ in.',
        'Trang tệp 418 in lại y nguyên phần tóm lược chương X của trang 417, đầu trang tiếng Pāli, số trang 380. Đây là trang in lặp nên không nạp.',
        'Trang in 207 (trang tệp 247): hai chỗ trong câu cùng trỏ tới một chú thích số 1. Ở `mv-8-3` cả hai cùng mang số [1].',
        'Trang in 175 (trang tệp 215): hai đoạn liền nhau cùng in số 52, đoạn sau là số 53 ở BJT.',
        'Chương VII: "Dứt tụng phẩm ‘cầm lấy.’" là câu kết tụng phẩm duy nhất của chương, phần còn lại là `mv-7-2`.'])}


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
    starts = [u['start'] for u in load(os.path.join(D, 'pali', 'units-bjt.json'))['units'] if re.match(r'vp-%s-\d+$' % prefix, u['id'])]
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
        for u in d['units']:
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
