# Đối chiếu từng chỗ đã sửa với bản PDF song ngữ của Tỳ khưu Indacanda (ttpv_01_Pr, ttpv_02_Pc_I, ttpv_03_Pc_II).
# Dùng: python3 -I tools/tamtang_pdf_crosscheck.py write <thư mục có 3 tệp .pdf>   (ghi data/tamtangpaliviet/pdf-crosscheck.json)
#       python3 -I tools/tamtang_pdf_crosscheck.py check                           (kiểm tệp .json khớp danh sách chỗ sửa)
# Tệp PDF không nằm trong kho (tải từ https://www.tamtangpaliviet.net/TTPV/). Kết quả mỗi chỗ:
#   pdf_co (PDF cũng có chữ lỗi), pdf_dung (PDF đã đúng, lỗi chỉ ở bản HTML), khong_ro (cả hai hoặc không thấy; cần xem tay).
import glob, json, os, re, subprocess, sys, unicodedata

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'tamtangpaliviet')
OUT = os.path.join(D, 'pdf-crosscheck.json')
PDFS = ['ttpv_01_Pr', 'ttpv_02_Pc_I', 'ttpv_03_Pc_II']
CTX = 14


def norm(s):
    s = unicodedata.normalize('NFC', s).replace('“', '"').replace('”', '"').replace('‘', "'").replace('’', "'")
    return re.sub(r'\s+', ' ', s)


def pdf_text(folder):
    out = {}
    for n in PDFS:
        raw = subprocess.run(['pdftotext', os.path.join(folder, n + '.pdf'), '-'], capture_output=True, text=True, check=True).stdout
        out[n] = norm(raw.replace('-\n', '-'))
    return out


def items():
    res = []
    for f in sorted(glob.glob(os.path.join(D, 'vinaya', '*.json'))):
        d = json.load(open(f, encoding='utf-8'))
        for x in d['translation'].get('fixes', []):
            u = next(u['vi'] for u in d['units'] if u['n'] == x['unit'])
            if x['kind'] == 'missing_space':
                bad, good = x['before'], x['after']
            else:
                # Lấy đúng chỗ sửa bằng cách so before với after; chỉ tìm chữ thay thế thì dễ trúng chỗ khác trong cùng khối (lỗi ngày 21/12/2026).
                b, a = x['before'], x['after']; k = 0
                while k < min(len(b), len(a)) and b[k] == a[k]: k += 1
                e = 0
                while e < min(len(b), len(a)) - k and b[-1 - e] == a[-1 - e]: e += 1
                bad, good = b[max(0, k - CTX):len(b) - e + CTX], a[max(0, k - CTX):len(a) - e + CTX]
            res.append({'id': d['id'], 'unit': x['unit'], 'bad': norm(bad), 'good': norm(good)})
    return res


def classify(texts, it):
    b = sum(t.count(it['bad']) for t in texts.values()); g = sum(t.count(it['good']) for t in texts.values())
    # Ngữ cảnh 14 chữ mỗi bên đủ riêng để chuỗi lỗi khớp nghĩa là PDF cũng ghi y như vậy; chuỗi đúng thì dễ khớp ở chỗ khác nên chỉ dùng khi chuỗi lỗi vắng.
    st = 'pdf_co' if b else 'pdf_dung' if g else 'khong_ro'
    return {'id': it['id'], 'unit': it['unit'], 'status': st, 'bad_in_pdf': b, 'good_in_pdf': g}


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['write'] and len(a) == 2:
        texts = pdf_text(a[1])
        r = [classify(texts, it) for it in items()]
        old = json.load(open(OUT, encoding='utf-8')) if os.path.exists(OUT) else {}
        man = old.get('manual', {})
        json.dump({'note': 'Đối chiếu máy với 3 tệp PDF của ngài Indacanda (21/12/2026). "manual": Sư/TK1 xem tay, thắng kết quả máy.', 'results': r, 'manual': man}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(OUT, 'a').write('\n'); print(len(r), 'chỗ;', {s: sum(1 for x in r if x['status'] == s) for s in ('pdf_co', 'pdf_dung', 'khong_ro')})
    elif a == ['check']:
        j = json.load(open(OUT, encoding='utf-8')); have = {(x['id'], x['unit']) for x in j['results']}
        need = {(it['id'], it['unit']) for it in items()}
        if have != need: raise SystemExit('pdf-crosscheck.json không khớp danh sách chỗ sửa: chạy write')
        print('ĐẠT: %d chỗ đối chiếu PDF' % len(have))
    else:
        raise SystemExit(__doc__)
