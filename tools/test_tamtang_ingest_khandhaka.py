# Kiểm bước nạp Tạng Luật từ tập 4: đĩa khớp công cụ, mọi dòng của PDF vào dữ liệu đúng một lần và đúng thứ tự, không thiếu trang, mục lục khớp chương.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_khandhaka as g

NOTE = re.compile(r'\s*⟦[^⟧]*⟧')
SUPERSCRIPT = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')


def squeeze(s): return re.sub(r'[\s⟨⟩]+', '', s)


def plain_title(s): return re.sub(r'\s*\[\d+\]', '', s)


def printed(rows, number=re.compile(r'\d+$')):
    """Số trang in ở chân từng trang."""
    return {r['page']: int(r['t']) for r in rows if r['y'] > 785 and number.match(r['t'])}


applied = 0    # số chỗ sửa đã áp; phải đủ mọi chỗ trong tech-fixes-khandhaka.json
expected = {}    # tiền tố -> mã bài của mọi tập cùng tiền tố (tập 4 và 5 cùng là mv)
for vol, meta in g.VOLUMES.items():
    pdf, sha, rows = g.read_lines(vol)
    docs = g.run(vol); by_id = {d['id']: d for d in docs}
    ids = expected.setdefault(meta['prefix'], set())
    assert not ids & set(by_id), ('hai tập trùng mã bài', ids & set(by_id))
    ids |= set(by_id)
    for d in docs:
        with open(os.path.join(g.OUT, d['id'] + '.json'), encoding='utf-8') as f: assert f.read() == g.text_of(d), 'đĩa khác công cụ nạp: ' + d['id']
        t = d['translation']
        assert [(f['unit'], f['find'], f['replace']) for f in t['fixes']] == [(f['unit'], f['find'], f['replace']) for f in g.TECH if f['id'] == d['id']], ('chỗ sửa ngoài danh sách', d['id'])
        assert d['status'] == 'draft' and (t['source_format'], t['source_file_sha256']) == ('pdf', sha), d['id']
        assert [n for u in d['units'] for n in u.get('footnotes', [])] == [n['n'] for n in d['footnotes']], d['id']
        for u in d['units']:
            assert not re.search('[⟨⟩⟦⟧]', u['vi']) and list(dict.fromkeys(int(n) for n in re.findall(r'\[(\d+)\]', u['vi']))) == u.get('footnotes', []), (d['id'], u['n'])
            for s in u.get('italic', []): assert s in u['vi'], ('chữ nghiêng không có trong khối', d['id'], u['n'], s)

    # Trả các chỗ đã sửa về chữ của PDF rồi mới so từng ký tự với PDF
    for d in docs:
        for f in d['translation']['fixes']:
            u = next(x for x in d['units'] if x['n'] == f['unit'])
            assert u['vi'].count(f['replace']) == 1, ('chỗ sửa không duy nhất', d['id'], f['unit'])
            u['vi'] = u['vi'].replace(f['replace'], f['find']); applied += 1

    # Không thiếu trang: trang Việt cách nhau hai trang tệp, số trang in khớp số trang tệp.
    body = [r for r in rows if r['part'] == 'body']; pages = sorted({r['page'] for r in body})
    assert pages == list(range(pages[0], pages[-1] + 1, 2)), 'thiếu trang Việt'
    numbers = printed(body)
    assert all(p - n == meta['offset'] for p, n in numbers.items()) and set(pages) - set(numbers) <= {pages[0]}, ('số trang in không liền', set(pages) - set(numbers))

    # Chánh văn: nối hết các dòng của PDF phải ra đúng các bài nối lại, từng ký tự.
    middle = [r for r in body if 80 < r['y'] < 785]
    want = squeeze(''.join(NOTE.sub('', r['t']) for r in middle if r['size'] >= 12))
    front = by_id['%s-front-v%d' % (meta['prefix'], vol)]
    texts = [u['vi'] for u in front['units'] if u['pdf_page'] >= pages[0]] + [u['vi'] for d in docs if 'chapter_no' in d for u in d['units']]
    got = squeeze(''.join(re.sub(r'\[\d+\]', '', t) for t in texts))
    assert got == want, ('chánh văn khác PDF', next((want[max(0, k - 30):k + 30], got[max(0, k - 30):k + 30]) for k in range(len(want)) if want[k:k + 1] != got[k:k + 1]))
    # Chú thích cuối trang: đủ và đúng chữ.
    footers = [r for r in middle + [r for r in rows if r['part'] == 'intro' and r['y'] < 785] if r['size'] < 12 and not g.note_number(r)]
    small = squeeze(''.join(r['t'] for r in footers))
    notes = [n for d in docs for n in d['footnotes']]
    feet = ''.join(squeeze(n['vi']) for n in notes if n['source'] == 'footnote'); both = [n for n in notes if n['source'] == 'footnote+appendix']
    assert len(small) - len(feet) == sum(len(squeeze(r['t'])) for n in both for r in footers if r['page'] == n['pdf_page']), 'chú thích cuối trang không đủ'
    # Phần phụ chú: trọn các dòng; lời gắn vào chú thích phải có nguyên trong phần ấy.
    back = squeeze(''.join(re.sub('[⟦⟧]', '', r['t']) for r in rows if r['part'] == 'appendix' and 80 < r['y'] < 785))
    annex = squeeze(''.join(u['vi'] for u in by_id['%s-appendix-v%d' % (meta['prefix'], vol)]['units'])).translate(SUPERSCRIPT)
    assert annex == back, 'phần phụ chú khác PDF'
    for n in notes:
        if n['source'] == 'appendix': assert squeeze(n['vi']).translate(SUPERSCRIPT) in back, ('lời phụ chú khác PDF', n['pdf_page'])
    # Đầu sách: trọn chữ của lời giới thiệu và chữ viết tắt; mục lục chỉ bỏ số trang.
    for part in ('intro', 'abbreviations', 'contents'):
        lines = [r for r in rows if r['part'] == part and r['y'] < 785 and r['size'] > 13]; inside = {r['page'] for r in lines}
        a = sorted(squeeze(''.join(re.sub(r'(^|\s)(\d+ - ?)?\d{2,3}$', '', g.plain(r['t'])) if part == 'contents' else NOTE.sub('', r['t']) for r in lines)))
        assert a == sorted(squeeze(''.join(re.sub(r'\[\d+\]', '', u['vi']) for u in front['units'] if u['pdf_page'] in inside))), ('đầu sách khác PDF', part)

    # Tập Yếu: số trang ở mục lục (trang Pāli, đứng ngay trước trang Việt) khớp trang mở đầu từng bài, mỗi bài mở bằng tiêu đề và số các cấp chạy liền.
    if 'first_book' in meta:
        lessons = [d for d in docs if 'chapter_no' in d]
        listed = {int(m[1]) for r in rows if r['part'] == 'contents' and r['y'] < 785 for m in [re.match(r'(\d+)( - ?\d+)?$', r['t'])] if m}
        starts = {d['units'][0]['pdf_page'] - meta['offset'] - 1 for d in lessons}
        inside = {p for d in lessons if d['id'] in g.LISTED_INSIDE for p in range(d['translation']['pdf_pages'][0] - meta['offset'] - 1, d['translation']['pdf_pages'][1] - meta['offset'], 2)}
        assert starts - listed == meta['unlisted'] and listed - starts - inside == meta.get('listed_only', set()), ('trang ở mục lục khác bài đã nạp', starts - listed, listed - starts - inside)
        places = [tuple(d.get(k) for k in ('chapter_no', 'part_no', 'section_no', 'vagga_no')) for d in lessons]
        for d in lessons: assert plain_title(d['units'][0]['vi']) in (d['chapter_vi'], d.get('part_title_vi'), d.get('section_title_vi'), d.get('vagga_title_vi')), d['id']
        for a, b in zip(places, places[1:]):
            k = next(i for i in range(4) if a[i] != b[i])
            assert (b[k] == (a[k] or 0) + 1) and all(x in (None, 0, 1) for x in b[k + 1:]), ('số cấp không liền', a, b)
        print('ĐẠT tập %d: %d tệp, %d khối, %d trang Việt liền nhau, chữ trùng PDF từng ký tự, %d bài khớp số trang ở mục lục' % (vol, len(docs), sum(len(d['units']) for d in docs), len(pages), len(lessons)))
        continue

    # Mục lục và các chương đã nạp khớp nhau; mỗi bài kết đúng chỗ.
    toc = [u['vi'].split(' - ')[-1].rstrip(': ') for u in front['units'] if u['pdf_page'] < pages[0] and re.match(r'[IVX]+\. ', u['vi'])]
    loaded, done = {}, []
    sections = []    # số mục theo từng chương ở mục lục
    for u in front['units']:
        if u['pdf_page'] >= pages[0]: break
        if re.match(r'[IVX]+\. ', u['vi']): sections.append([])
        elif sections and re.match(r'\d+\. ', u['vi']): sections[-1].append(int(u['vi'].split('.')[0]))
    for d in docs:
        if 'chapter_no' in d: loaded.setdefault(d['chapter_vi'], []).append(d)
    assert toc == [re.sub(r'^[IVX]+\. ', '', c).rstrip(':') for c in loaded], ('chương ở mục lục khác bài đã nạp', toc)
    for chapter, ds in loaded.items():
        assert [d.get('part_no', 1) for d in ds] == list(range(1, len(ds) + 1)), chapter
        for d in ds:
            last = [u for u in d['units'] if u['vi'] != 'ĐẠI PHẨM ĐƯỢC ĐẦY ĐỦ.'][-1]    # lời kết cả bộ đứng sau dấu kết chương X
            assert last['vi'] in (['--ooOoo--'] if d is ds[-1] else sorted(g.STARS) if 'part_title_vi' in d else ['*****']) and d['units'][0]['kind'] == ('heading' if d is ds[0] else 'center' if 'part_title_vi' in d or g.RECITATION.match(d['units'][0]['vi']) else 'body'), d['id']
        # Tiểu Phẩm: mỗi bài một mục, tiêu đề mở đầu bài, số mục liền và khớp mục lục (mục lục tập 7 không in số mục).
        if any('part_title_vi' in d for d in ds):
            for d in ds: assert ' '.join(u['vi'] for u in d['units'] if u['kind'] == 'center').startswith(d['part_title_vi']), d['id']
            assert [int(d['part_title_vi'].split('.')[0]) for d in ds] == list(range(1, len(ds) + 1)) and sections[len(done)] in ([], list(range(1, len(ds) + 1))), ('số mục khác mục lục', chapter)
        else:
            for d in ds[:-1]: assert d['closing_title_vi'] == d['units'][-2]['vi'], d['id']
        done.append(chapter)
    print('ĐẠT tập %d: %d tệp, %d khối, %d trang Việt liền nhau, chữ trùng PDF từng ký tự, mục lục %d chương khớp' % (vol, len(docs), sum(len(d['units']) for d in docs), len(pages), len(toc)))

for prefix, ids in expected.items():
    on_disk = {f[:-5] for f in os.listdir(g.OUT) if f.startswith(prefix + '-')}
    assert on_disk == ids, ('tệp thừa hoặc thiếu trên đĩa', on_disk ^ ids)
assert applied == len(g.TECH), 'có chỗ sửa chưa áp'
