# Cổng P1: chạy bốn kiểm tra bắt buộc, dựng bốn bài mẫu, bảng đối chiếu Việt, so với Mahāsaṅgīti, đo dung lượng.
# Dùng: python3 -I tools/bjt_p1_report.py <đường dẫn index.js của @pnfo/pali-converter>
# Ghi: data/bjt/sample/*.bjt.json, data/concordance/vinaya-bjt-vi.json, data/bjt/REPORT-P1.md, data/bjt/REPORTS.md
import difflib
import gzip
import json
import os
import re
import subprocess
import sys
import tempfile
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit as T
import bjt_extract as X

ROOT = X.ROOT
BJT = os.path.join(ROOT, 'data', 'bjt')


def all_strings(files):
    # (nguồn, chuỗi gốc còn dấu) của mọi mục và chú thích trong các tệp.
    out = []
    for name in files:
        doc, _ = X.load_raw(name)
        for p in doc['pages']:
            for i, e in enumerate(p['pali']['entries']):
                out.append(('%s p%d/e%d' % (name, p['pageNum'], i), e['text']))
            for k, f in enumerate(p['pali'].get('footnotes', []), 1):
                out.append(('%s p%d/fn%d' % (name, p['pageNum'], k), f['text']))
    return out


def check_a(strings):
    seen = T.unmapped_chars([s for _, s in strings])
    return seen


def check_b(strings):
    bad = []
    for where, s in strings:
        if not T.roundtrip_ok(s):
            bad.append(where)
    return bad


def check_b2(strings):
    bad = []
    for where, s in strings:
        nm, _ = T.split_joiners(s)
        lat_marked = T.transliterate(nm, strict=False)
        a = T.strip_marks(lat_marked)[0]
        b = T.transliterate(T.strip_marks(nm)[0], strict=False)
        if a != b:
            bad.append(where)
    return bad


def check_c(samples):
    problems = []
    rows = []
    for tid, (obj, spec) in samples.items():
        doc, _ = X.load_raw(spec['file'])
        entries = list(X.iter_range(doc, spec['start'], spec['end']))
        pages = sorted({p['pageNum'] for p, _, _ in entries})
        n_fn = sum(len(p['pali'].get('footnotes', [])) for p in doc['pages'] if p['pageNum'] in pages)
        n_marks = sum(len(re.findall(r'\{[^}]*\}', e['text'])) for _, _, e in entries)
        n_refs = sum(len(b['note_refs']) for b in obj['blocks'])
        pos = [(b['source_pos']['page'], b['source_pos']['entry']) for b in obj['blocks']]
        src_pos = [(p['pageNum'], i) for p, i, _ in entries]
        ok = (len(obj['blocks']) == len(entries) and pos == src_pos and len(obj['footnotes']) == n_fn
              and n_refs == n_marks and all(r['ref'] for b in obj['blocks'] for r in b['note_refs']))
        rows.append((tid, len(entries), len(obj['blocks']), n_fn, len(obj['footnotes']), n_marks, n_refs, ok))
        if not ok:
            problems.append(tid)
    return rows, problems


def check_d(lib, strings):
    with tempfile.TemporaryDirectory() as td:
        inp = os.path.join(td, 'in.json')
        out = os.path.join(td, 'out.json')
        with open(inp, 'w', encoding='utf-8') as f:
            json.dump([T.split_joiners(s)[0] for _, s in strings], f, ensure_ascii=False)
        subprocess.run(['node', os.path.join(ROOT, 'tools', 'bjt_crosscheck.mjs'), lib, inp, out], check=True)
        theirs = json.load(open(out, encoding='utf-8'))
    diffs = []
    for (where, s), t in zip(strings, theirs):
        ours = T.transliterate(T.split_joiners(s)[0], strict=False)
        # Thư viện của họ hạ khoảng trắng trước dấu câu và viết hoa đầu câu; ta giữ nguyên khoảng trắng. So chữ, bỏ qua hai điều ấy.
        norm = lambda x: re.sub(r'\s+', '', unicodedata.normalize('NFC', x).lower())
        if norm(t) != norm(ours):
            diffs.append((where, ours, t))
    return diffs


# ---- So với Mahāsaṅgīti (Aniyata 2) ----
_PUNCT = re.compile(r'[\.,;:\?!"“”‘’\(\)\[\]…\-—–]')


def tokens(text):
    text = _PUNCT.sub(' ', text.lower())
    return [t for t in text.split() if not t.isdigit()]


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def classify(a, b):
    # a: các từ BJT, b: các từ Mahāsaṅgīti trong một chỗ khác nhau.
    ja, jb = ''.join(a), ''.join(b)
    if any(('niṭṭhit' in t or 'sikkhāpad' in t) for t in a + b):
        return 'tên bài và câu kết bài ghi khác nhau'
    if ja == jb:
        return 'tách hay nối từ'
    if a and a[-1] == 'pe' or 'pe' in a:
        return 'BJT rút gọn bằng -pe-, Mahāsaṅgīti viết đủ'
    if len(a) == len(b) and all(edit_distance(x, y) <= 3 for x, y in zip(a, b)):
        return 'cách viết khác của cùng một chữ'
    if not a or not b:
        return 'chữ chỉ một bên có (cạnh chỗ -pe- hoặc dấu ti)'
    if abs(len(ja) - len(jb)) <= 4 and edit_distance(ja, jb) <= 4:
        return 'cách viết khác (kèm tách nối)'
    return 'CHƯA PHÂN LOẠI'


def compare_ms(obj):
    ms = json.load(open(os.path.join(ROOT, 'data', 'tamtangpaliviet', 'pali', 'pli-tv-bu-vb-ay2.json'), encoding='utf-8'))
    ms_text = ' '.join(ms['segments'].values())
    bjt_text = ' '.join(b['latin'] for b in obj['blocks'])
    ta, tb = tokens(bjt_text), tokens(ms_text)
    sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            continue
        a, b = ta[i1:i2], tb[j1:j2]
        diffs.append({'bjt': ' '.join(a), 'ms': ' '.join(b), 'class': classify(a, b)})
    equal = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == 'equal')
    return diffs, len(ta), len(tb), equal


def concordance(samples):
    rows = []
    stats = []
    for tid, (obj, spec) in samples.items():
        if not spec['vi']:
            stats.append((tid, None, None, None))
            continue
        vi = json.load(open(os.path.join(ROOT, 'data', 'tamtangpaliviet', 'vinaya', spec['vi'] + '.json'), encoding='utf-8'))
        by_no = {}
        for u in vi['units']:
            if u.get('para_no') is not None:
                by_no.setdefault(u['para_no'], u)
        matched = 0
        n_bjt = 0
        for bi, b in enumerate(obj['blocks']):
            if b['para_no'] is None:
                continue
            n_bjt += 1
            u = by_no.get(b['para_no'])
            if u:
                matched += 1
                rows.append({'bjt_file': spec['file'], 'bjt_page': b['source_pos']['page'], 'bjt_entry': b['source_pos']['entry'],
                             'vi_id': spec['vi'], 'vi_unit_n': u['n'], 'how': 'para_no'})
        stats.append((tid, n_bjt, len([1 for u in vi['units'] if u.get('para_no') is not None]), matched))
    return rows, stats


# Chỗ đã báo Path Nirvana, ghi theo đúng vị trí: bất thường mới (sau khi đồng bộ) vẫn là "chưa báo".
ISSUE_185 = 'https://github.com/pathnirvana/tipitaka.lk/issues/185'
REPORTED = {w: ISSUE_185 for w in (
    'vp-prj-2-3 p204/9', 'vp-prj-2-3 p224/6', 'vp-prj-3-4 p394/0', 'vp-pct-2 p8/fn2', 'vp-pct-2 p36/fn1',
    'vp-pct-2-4 p136-3', 'vp-pct-2-4 p168-4', 'vp-pct-2-4 p208-1', 'vp-pct-2-4 p220-1', 'vp-pct-2-4 p240-1',
    'vp-pct-2-4 p278-2', 'vp-pct-2-4 p362-1')}
REASONS = {'vp-prj-3-4 p394/0': 'dấu ා đứng lạc ngay sau dấu ngoặc kép đóng, không có phụ âm đứng trước'}


def report_entry(where, what, commit):
    fname, loc = where.split(' ', 1)
    reason = REASONS.get(where, 'không thuộc chữ Pāli của bảng chuyển chữ')
    status = 'đã báo Path Nirvana (21/12/2026): %s' % REPORTED[where] if where in REPORTED else 'chưa báo Path Nirvana'
    return ('- **Ở đâu**: `%s.json`, %s\n  **Thấy gì**: %s\n  **Vì sao có thể là lỗi**: %s\n  **Đã làm**: giữ nguyên, chuyển máy móc, không sửa\n'
            '  **Trạng thái**: %s\n  **Commit nguồn**: `%s`\n' % (fname, loc, what, reason, status, commit))


def anomalies_report(all_anoms):
    seen = {}
    for where, what in all_anoms:
        seen.setdefault(what, []).append(where)
    return seen


def main():
    lib = sys.argv[1]
    man = json.load(open(os.path.join(BJT, 'source', 'MANIFEST.json'), encoding='utf-8'))
    commit = man['source_commit']
    files = sorted(man['files'])
    strings = all_strings(files)

    samples = {}
    anomalies = []
    os.makedirs(os.path.join(BJT, 'sample'), exist_ok=True)
    for tid, spec in X.SAMPLES.items():
        obj, an = X.build(tid, spec, commit)
        samples[tid] = (obj, spec)
        anomalies += an
        X.dump(obj, os.path.join(BJT, 'sample', tid + '.bjt.json'))

    # Quét cả ba tệp nguồn tìm chữ không thuộc Pāli (ngoài bốn bài mẫu).
    for where, sraw in strings:
        for m in re.finditer(r'[A-Za-z<>/]+', T.strip_marks(T.split_joiners(sraw)[0])[0]):
            anomalies.append((where, 'chữ ngoài Sinhala trong nguồn, giữ nguyên: ' + m.group(0)))
        for ch in 'ැේ':
            if ch in sraw:
                anomalies.append((where, 'dấu nguyên âm %s (U+%04X) chỉ có trong chú thích, không dùng trong Pāli; chuyển máy móc thành %s' % (ch, ord(ch), T.TABLE[ch])))
    seen_a = set()
    uniq = []
    for x in anomalies:
        if x not in seen_a:
            seen_a.add(x)
            uniq.append(x)
    anomalies = uniq
    a = check_a(strings)
    b = check_b(strings)
    b2 = check_b2(strings)
    c_rows, c_bad = check_c(samples)
    d = check_d(lib, strings)
    conc, conc_stats = concordance(samples)
    os.makedirs(os.path.join(ROOT, 'data', 'concordance'), exist_ok=True)
    with open(os.path.join(ROOT, 'data', 'concordance', 'vinaya-bjt-vi.json'), 'w', encoding='utf-8') as f:
        json.dump({'schema_version': 1, 'rows': conc}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    diffs, n_bjt, n_ms, n_eq = compare_ms(samples['bu-vb-ay2'][0])

    # Dung lượng từng bài mẫu.
    sizes = []
    for tid, (obj, spec) in samples.items():
        path = os.path.join(BJT, 'sample', tid + '.bjt.json')
        raw = open(path, 'rb').read()
        nat = ''.join(b['native'] for b in obj['blocks']).encode('utf-8')
        lat = ''.join(b['latin'] for b in obj['blocks']).encode('utf-8')
        sizes.append((tid, len(obj['blocks']), len(nat), len(lat), len(raw), len(gzip.compress(raw, 9))))

    with open(os.path.join(BJT, 'REPORT-P1.md'), 'w', encoding='utf-8') as f:
        w = f.write
        w('# Hồ sơ nghiệm thu cổng P1 (nạp thử BJT)\n\n')
        w('Tệp do `tools/bjt_p1_report.py` sinh ra; chạy lại cho kết quả giống hệt. Nguồn: `pathnirvana/tipitaka.lk`, commit `%s`.\n' % commit)
        w('Bảng chuyển chữ `%s`, sha256 `%s`. Ba tệp nguồn đã chép nguyên bản: %s (%d chuỗi: mục và chú thích).\n\n' % (T.TABLE_VERSION, T.table_sha256(), ', '.join(files), len(strings)))
        w('## Bốn kiểm tra bắt buộc\n\n')
        w('| Kiểm tra | Kết quả |\n|---|---|\n')
        w('| (a) mọi ký tự Sinhala đều có trong bảng | %s |\n' % ('ĐẠT, 0 ký tự lạ' if not a else 'KHÔNG ĐẠT: ' + ', '.join('U+%04X×%d' % (ord(k), v) for k, v in a.items())))
        w('| (b) chuyển ngược khớp từng byte, theo từng đoạn chữ Sinhala liền | %s |\n' % ('ĐẠT' if not b else '%d chuỗi lệch (nêu ở mục Bất thường nguồn)' % len(b)))
        w('| (b2) tách dấu `{…}` `**` ở bản La-tinh bằng bản Sinhala đã tách dấu | %s |\n' % ('ĐẠT, %d chuỗi' % len(strings) if not b2 else 'KHÔNG ĐẠT %d chuỗi' % len(b2)))
        w('| (c) số mục, thứ tự, chú thích, con trỏ chú thích giữ nguyên ở bốn bài mẫu | %s |\n' % ('ĐẠT' if not c_bad else 'KHÔNG ĐẠT: ' + ', '.join(c_bad)))
        w('| (d) đối chiếu với `@pnfo/pali-converter` (so chữ, bỏ qua chữ hoa và khoảng trắng) | %s |\n\n' % ('ĐẠT, khớp %d/%d chuỗi' % (len(strings), len(strings)) if not d else '%d/%d chuỗi khác, xem dưới' % (len(d), len(strings))))
        if b:
            w('Chuỗi (b) lệch: %s\n\n' % '; '.join(b))
        if d:
            w('### Khác biệt với thư viện tham chiếu (d)\n\n')
            for where, ours, theirs in d[:40]:
                w('- `%s`: của ta `%s` | của họ `%s`\n' % (where, ours[:80].replace('\n', ' '), theirs[:80].replace('\n', ' ')))
            w('\n')
        w('### (c) chi tiết\n\n| Bài | Mục nguồn | Khối | Chú thích nguồn | Chú thích | Con trỏ nguồn | Con trỏ | Đạt |\n|---|---|---|---|---|---|---|---|\n')
        for r in c_rows:
            w('| %s | %d | %d | %d | %d | %d | %d | %s |\n' % (r[0], r[1], r[2], r[3], r[4], r[5], r[6], 'có' if r[7] else 'KHÔNG'))
        w('\n## Dung lượng bốn bài mẫu\n\n| Bài | Khối | Chữ Sinhala (byte) | Chữ La-tinh (byte) | Tệp JSON | JSON nén gzip |\n|---|---|---|---|---|---|\n')
        for s in sizes:
            w('| %s | %d | %d | %d | %d | %d |\n' % s)
        w('\nTệp JSON gồm cả hai chữ, dấu, vị trí, chú thích; chữ Sinhala và La-tinh chỉ là hai trường. Trang HTML tĩnh ở cổng P3 chỉ mang một chữ.\n')
        w('\n## Aniyata 2 so với Mahāsaṅgīti (không chuẩn hoá, chỉ phân loại)\n\n')
        w('BJT %d từ, Mahāsaṅgīti %d từ, trùng %d từ (%.1f%% so với BJT, chỉ để tham khảo). %d chỗ khác nhau:\n\n' % (n_bjt, n_ms, n_eq, 100.0 * n_eq / n_bjt, len(diffs)))
        cnt = {}
        for d_ in diffs:
            cnt[d_['class']] = cnt.get(d_['class'], 0) + 1
        for k, v in sorted(cnt.items()):
            w('- %s: %d\n' % (k, v))
        w('\n| # | BJT | Mahāsaṅgīti | Loại |\n|---|---|---|---|\n')
        for i, d_ in enumerate(diffs, 1):
            w('| %d | %s | %s | %s |\n' % (i, d_['bjt'][:70] or '—', d_['ms'][:70] or '—', d_['class']))
        w('\n## Neo sang bản Việt (`data/concordance/vinaya-bjt-vi.json`)\n\n| Bài | Đoạn có số ở BJT | Đoạn có số ở bản Việt | Neo được |\n|---|---|---|---|\n')
        for tid, nb, nv, m in conc_stats:
            if nb is None:
                w('| %s | — | — | không có bài Việt tương ứng (bản Việt không có đơn vị kệ riêng) |\n' % tid)
            else:
                w('| %s | %d | %d | %d |\n' % (tid, nb, nv, m))
        w('\nNeo theo số đoạn (`para_no`); chỗ không có số thì chưa neo, không đoán.\n')

    # REPORTS.md: bất thường của nguồn, 5 trường.
    grouped = anomalies_report(anomalies)
    with open(os.path.join(BJT, 'REPORTS.md'), 'w', encoding='utf-8') as f:
        f.write('# Bất thường của nguồn BJT (chỉ ghi, không tự sửa)\n\n')
        f.write('Mẫu: ở đâu; thấy gì; vì sao có thể là lỗi; ta đã làm gì; trạng thái. Commit nguồn: `%s`.\n\n' % commit)
        for what, wheres in sorted(grouped.items()):
            for where in sorted(wheres):
                f.write(report_entry(where, what, commit))
        f.write('\nBất thường trên cả ba tệp nguồn, từ kiểm tra (b): %s\n' % ('; '.join(b) if b else 'không có'))
    print('a', a, 'b', len(b), 'b2', len(b2), 'c', c_bad, 'd', len(d), 'diffs', len(diffs), {k: v for k, v in cnt.items()})


if __name__ == '__main__':
    main()
