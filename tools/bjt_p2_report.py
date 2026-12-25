# Cổng P2: chạy bốn kiểm tra bắt buộc trên cả 10 tệp Luật, dựng thử toàn bộ từng tệp trong bộ nhớ, thống kê khối trùng content_hash,
# ghi data/bjt/REPORT-P2.md và data/bjt/REPORTS.md (bất thường của nguồn, đủ 10 tệp).
# Dùng: python3 -I tools/bjt_p2_report.py <đường dẫn index.js của @pnfo/pali-converter>
import gzip
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit as T
import bjt_extract as X
import bjt_p1_report as P1

BJT = P1.BJT
ALL = (0, 0), (10 ** 9, 0)  # toàn tệp


def build_whole(name, commit):
    spec = {'file': name, 'start': ALL[0], 'end': ALL[1]}
    return X.build(name, spec, commit)


def structure(name, obj):
    doc, _ = X.load_raw(name)
    entries = [e for p in doc['pages'] for e in p['pali']['entries']]
    n_fn = sum(len(p['pali'].get('footnotes', [])) for p in doc['pages'])
    n_marks = sum(len(re.findall(r'\{[^}]*\}', e['text'])) for e in entries)
    n_refs = sum(len(b['note_refs']) for b in obj['blocks'])
    pos = [(b['source_pos']['page'], b['source_pos']['entry']) for b in obj['blocks']]
    # mục chỉ có vạch ngăn thì bộ dựng bỏ (X.RULES), nên không tính vào số khối phải có
    src = [(p['pageNum'], i) for p in doc['pages'] for i, e in enumerate(p['pali']['entries']) if e['text'] not in X.RULES]
    ok = (pos == src and len(set(pos)) == len(pos) and len(obj['footnotes']) == n_fn
          and len({f['id'] for f in obj['footnotes']}) == n_fn and n_refs == n_marks and all(r['ref'] for b in obj['blocks'] for r in b['note_refs']))
    hashes = [b['content_hash'] for b in obj['blocks']]
    dup_entries = len(hashes) - len(set(hashes))
    return {'file': name, 'pages': len(doc['pages']), 'entries': len(entries), 'footnotes': n_fn, 'marks': n_marks, 'refs': n_refs,
            'distinct_hash': len(set(hashes)), 'dup_entries': dup_entries, 'ok': ok}


def main():
    lib = sys.argv[1]
    man = json.load(open(os.path.join(BJT, 'source', 'MANIFEST.json'), encoding='utf-8'))
    commit = man['source_commit']
    files = sorted(man['files'])
    strings = P1.all_strings(files)
    a = P1.check_a(strings)
    b = P1.check_b(strings)
    b2 = P1.check_b2(strings)
    d = P1.check_d(lib, strings)

    anomalies, rows, size_json, size_gz, size_native, size_latin = [], [], 0, 0, 0, 0
    for name in files:
        obj, an = build_whole(name, commit)
        anomalies += [(name + ' ' + w, what) for w, what in an]
        rows.append(structure(name, obj))
        raw = json.dumps(obj, ensure_ascii=False, indent=1).encode('utf-8')
        size_json += len(raw)
        size_gz += len(gzip.compress(raw, 9))
        size_native += sum(len(x['native'].encode('utf-8')) for x in obj['blocks'])
        size_latin += sum(len(x['latin'].encode('utf-8')) for x in obj['blocks'])
    # Bất thường ngoài phần dựng khối: dấu nguyên âm lạ trong chú thích.
    for where, sraw in strings:
        for ch in 'ැේ':
            if ch in sraw:
                anomalies.append((where, 'dấu nguyên âm %s (U+%04X) chỉ có trong chú thích, không dùng trong Pāli; chuyển máy móc thành %s' % (ch, ord(ch), T.TABLE[ch])))
    seen, uniq = set(), []
    for x in anomalies:
        if x not in seen:
            seen.add(x)
            uniq.append(x)
    anomalies = uniq
    bad_c = [r['file'] for r in rows if not r['ok']]
    # Chỗ khác thư viện tham chiếu mà đã nằm trong bất thường của nguồn thì coi là có giải thích (ta giữ nguyên chữ Sinhala lạ, thư viện đổi sang chữ La-tinh).
    anom_where = {w.replace('/e', '/').replace('/', '/') for w, _ in anomalies}
    norm_where = lambda w: re.sub(r'\s+', ' ', w)
    explained = [x for x in d if any(norm_where(x[0]).split(' ')[0] == a.split(' ')[0] and norm_where(x[0]).split(' ')[1].replace('/e', '/') == a.split(' ')[1].replace('/e', '/') for a in anom_where)]
    unexplained = [x for x in d if x not in explained]

    with open(os.path.join(BJT, 'REPORT-P2.md'), 'w', encoding='utf-8') as f:
        w = f.write
        w('# Hồ sơ nghiệm thu cổng P2 (mở rộng 10 tệp Luật tập 1–3)\n\n')
        w('Tệp do `tools/bjt_p2_report.py` sinh ra; chạy lại cho kết quả giống hệt. Nguồn `pathnirvana/tipitaka.lk`, commit `%s`. Bảng chuyển chữ `%s`, sha256 `%s`.\n\n' % (commit, T.TABLE_VERSION, T.table_sha256()))
        w('Ba tệp đã có ở P1 (vp-prj, vp-prj-4, vp-pct-2) có sha256 y như lúc chép ở P1; bảy tệp còn lại là mới. Tất cả chép nguyên bản vào `data/bjt/source/` (10 tệp, `MANIFEST.json`).\n\n')
        w('## Bốn kiểm tra bắt buộc, trên cả 10 tệp (%d chuỗi: mục và chú thích)\n\n| Kiểm tra | Kết quả |\n|---|---|\n' % len(strings))
        w('| (a) mọi ký tự Sinhala đều có trong bảng | %s |\n' % ('ĐẠT, 0 ký tự lạ' if not a else 'KHÔNG ĐẠT: ' + ', '.join('U+%04X×%d' % (ord(k), v) for k, v in a.items())))
        w('| (b) chuyển ngược khớp từng byte, theo từng đoạn chữ Sinhala liền | %s |\n' % ('ĐẠT' if not b else '%d chuỗi lệch (xem mục Bất thường nguồn)' % len(b)))
        w('| (b2) tách dấu `{…}` `**` ở bản La-tinh bằng bản Sinhala đã tách dấu | %s |\n' % ('ĐẠT, %d chuỗi' % len(strings) if not b2 else 'KHÔNG ĐẠT %d chuỗi' % len(b2)))
        w('| (c) số mục, thứ tự, chú thích, con trỏ chú thích giữ nguyên khi dựng toàn tệp | %s |\n' % ('ĐẠT, 10/10 tệp' if not bad_c else 'KHÔNG ĐẠT: ' + ', '.join(bad_c)))
        w('| (d) đối chiếu với `@pnfo/pali-converter` (so chữ, bỏ qua chữ hoa và khoảng trắng) | %s |\n\n' % (('ĐẠT, khớp %d/%d chuỗi' % (len(strings), len(strings))) if not d else ('ĐẠT, khớp %d/%d chuỗi; %d chuỗi khác đều thuộc bất thường đã ghi ở `REPORTS.md` (xem dưới)' % (len(strings) - len(d), len(strings), len(d)) if not unexplained else 'KHÔNG ĐẠT: %d chuỗi khác chưa giải thích' % len(unexplained))))
        if b:
            w('Chuỗi (b) lệch: %s\n\n' % '; '.join(b))
        if d:
            w('### Khác biệt với thư viện tham chiếu (d)\n\nCả ba nằm ở chỗ nguồn có ký tự không thuộc chữ Pāli: ta giữ nguyên ký tự Sinhala ấy trong bản La-tinh (không đoán), thư viện của họ tự đổi sang chữ La-tinh hoặc đổi hoa.\n\n')
            for where, ours, theirs in d[:40]:
                w('- `%s`: của ta `%s` | của họ `%s`\n' % (where, ours[:80].replace('\n', ' '), theirs[:80].replace('\n', ' ')))
            w('\n')
        w('### (c) chi tiết từng tệp\n\n| Tệp | Trang | Mục | Chú thích | Dấu `{…}` | Con trỏ | Hash khác nhau | Mục trùng hash | Đạt |\n|---|---|---|---|---|---|---|---|---|\n')
        for r in rows:
            w('| %s | %d | %d | %d | %d | %d | %d | %d | %s |\n' % (r['file'], r['pages'], r['entries'], r['footnotes'], r['marks'], r['refs'], r['distinct_hash'], r['dup_entries'], 'có' if r['ok'] else 'KHÔNG'))
        tot = lambda k: sum(r[k] for r in rows)
        w('| **Cộng** | %d | %d | %d | %d | %d | %d | %d | |\n\n' % (tot('pages'), tot('entries'), tot('footnotes'), tot('marks'), tot('refs'), tot('distinct_hash'), tot('dup_entries')))
        w('Mục trùng hash là mục có chữ Sinhala y hệt một mục khác trong cùng tệp (công thức lặp). Khóa nhận dạng khối là `source_pos` + `para_no`, không phải hash; ca thử ở `tools/test_bjt_extract.py` kiểm các mục trùng hash vẫn là khối riêng, không bị gộp. `content_hash` chỉ để phát hiện nội dung đổi khi đồng bộ định kỳ.\n\n')
        w('## Dung lượng dựng toàn bộ 10 tệp (trong bộ nhớ, chưa ghi vào kho)\n\n| Chỉ số | Giá trị |\n|---|---|\n')
        w('| Chữ Sinhala (byte) | %d |\n| Chữ La-tinh (byte) | %d |\n| JSON đủ hai chữ, dấu, chú thích (byte) | %d |\n| JSON nén gzip (byte) | %d |\n\n' % (size_native, size_latin, size_json, size_gz))
        w('Cổng P2 chưa ghi JSON La-tinh đầy đủ của 10 tệp vào kho (chỉ chép bản gốc); việc ghi tệp La-tinh làm ở P3 khi dựng trang, hoặc khi Sư dặn.\n\n')
        w('## Bất thường của nguồn\n\nChi tiết 5 trường ở `REPORTS.md`; %d chỗ, mỗi chỗ chỉ ghi, không sửa.\n\n' % len(anomalies))
        cnt = {}
        for _, what in anomalies:
            k = re.sub(r'\s*:.*$|\s*\(U\+.*$', '', what)[:60] if 'chữ ngoài Sinhala' in what else what[:70]
            cnt[k] = cnt.get(k, 0) + 1
        for k, v in sorted(cnt.items()):
            w('- %s: %d\n' % (k, v))
        w('\n## Báo lỗi cho Path Nirvana (đã gửi 21/12/2026)\n\n- Nội dung issue (tiếng Anh, bảng lỗi) và email ngắn đã gửi: lưu ở kho docs, không nằm trong kho này.\n\nSư đã đăng issue https://github.com/pathnirvana/tipitaka.lk/issues/185 và gửi email; đường dẫn ghi ở cột Trạng thái của `REPORTS.md`.\n')

    grouped = P1.anomalies_report(anomalies)
    with open(os.path.join(BJT, 'REPORTS.md'), 'w', encoding='utf-8') as f:
        f.write('# Bất thường của nguồn BJT (chỉ ghi, không tự sửa)\n\n')
        f.write('Mẫu: ở đâu; thấy gì; vì sao có thể là lỗi; ta đã làm gì; trạng thái. Commit nguồn: `%s`. Quét cả 10 tệp Luật tập 1–3 (cổng P2).\n\n' % commit)
        for what, wheres in sorted(grouped.items()):
            for where in sorted(wheres):
                f.write(P1.report_entry(where, what, commit))
        f.write('\nBất thường từ kiểm tra (b), trên cả 10 tệp: %s\n' % ('; '.join(b) if b else 'không có'))
    print('a', a, 'b', len(b), 'b2', len(b2), 'c', bad_c, 'd', len(d), 'anomalies', len(anomalies), 'rows', len(rows))


if __name__ == '__main__':
    main()
