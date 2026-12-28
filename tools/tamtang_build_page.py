# Dựng trang đọc song ngữ Pāli (BJT) – Việt.
# Chạy: python3 tools/tamtang_build_page.py data/tamtangpaliviet/vinaya/bu-vb-ay2.json
#       python3 tools/tamtang_build_page.py volumes     dựng mọi bài tập 4 đến 9 có trong PUBLISH.txt (tệp xếp ở data/bjt/align/, khuôn của bjt_align_volumes.py)
# Mọi trang chỉ có một bản Pāli là BJT (Sư chốt 23/12/2026). Chữ Mahāsaṅgīti của Aniyata 2 còn trong data/ để đối chiếu, không lên trang.
# Cổng xuất bản: bài phải có trong data/bjt/PUBLISH.txt và tệp xếp đã duyệt. Riêng tập 4 đến 9, tệp xếp còn chờ duyệt vẫn dựng được
# (Sư cho 26/12/2026), nhưng trang ghi rõ "chờ duyệt" ở đầu bài và ở từng hàng còn cờ.
# Không bao giờ ghi trường reviewer ra trang.
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page
import tamtang_volume_outline as outline
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape
PROPER = ('Verañjā',)    # tên riêng trong tên bài: nguồn viết hoa cả dòng, hạ xuống chữ thường thì phải giữ hoa chữ đầu

def italicise(vi, parts):
    # Bọc chữ nghiêng theo đúng thứ tự xuất hiện trong lời dịch; không đổi chữ nào.
    out, cur = [], 0
    for s in parts or []:
        i = vi.find(s, cur)
        if i < 0: raise SystemExit('Không tìm thấy chữ nghiêng trong lời dịch: ' + s[:40])
        out.append(E(vi[cur:i])); out.append('<i>' + E(s) + '</i>'); cur = i + len(s)
    out.append(E(vi[cur:]))
    return ''.join(out)

def build(path):
    import tamtang_build_vi_pages as V      # nhập ở đây vì tệp ấy cũng nhập tệp này
    d = json.load(open(path, encoding='utf-8')); t = d['translation']
    # Chỉ danh sách trắng data/bjt/PUBLISH.txt quyết định; có tệp align thôi thì chưa được hiện
    if d['id'] not in bjt_page.published(ROOT):
        raise SystemExit('Bài không có trong PUBLISH.txt, không dựng trang: ' + d['id'])
    cells, bjt_note = bjt_page.load(ROOT, d['id'], len(d['units']))
    pending = bjt_page.pending_notes(ROOT, d['id'])      # None: đã duyệt
    rows = []
    for u in d['units']:
        inner = cells.get(u['n'], '')
        vi = V.link_markers(italicise(u['vi'], u.get('italic')), u.get('footnotes') or [])
        cls = {'heading': 'rw hd', 'center': 'rw ct'}.get(u['kind'], 'rw')
        pc = ('<div class="pl" lang="pi">%s</div>' % inner) if inner else '<div class="pl e" aria-hidden="true"></div>'
        note = '<p class="pend ui">%s</p>' % E(pending[u['n']]) if pending and u['n'] in pending else ''
        rows.append('<div class="%s" id="k%d">%s%s<div class="vn" lang="vi">%s</div></div>' % (cls, u['n'], note, pc, vi))
    title = re.sub(r'^[\d. ]+', '', d['title_vi']).capitalize() or d['title_vi'].strip()    # chương Sekhiya: nguồn chỉ đặt tên bằng số (8. 1. 1.)
    for name in PROPER: title = title.replace(name.lower(), name)
    kick, page_title = '', title
    if outline.is_volume_text(d['id']):
        kick, title, page_title = outline.heading(d)
        if kick: kick = '<p class="kick ui">%s</p>' % E(kick)
    tip = E(bjt_page.TIP if pending is None else bjt_page.TIP_PENDING)
    state = '' if pending is None else ' · phần xếp Pāli còn chờ duyệt'
    src = V.source_line()
    src += '<p>%s</p>' % bjt_note
    main = ('<main id="main"><article class="read bi">%s<h1>%s</h1>'
            '<p class="src ui">Bản đọc thử · Pāli (BJT) – Việt%s <button class="ibtn" type="button" aria-expanded="false" aria-controls="i-cols" aria-label="Về hai cột">i</button></p>'
            '<div class="itip" id="i-cols" hidden>%s</div>%s'
            '<div class="cols" role="group" aria-label="Pāli và Việt"><div class="ch ui" aria-hidden="true"><span>Pāli</span><span>Việt</span></div>\n%s\n</div>'
            '%s%s<aside class="note srcn">%s</aside>%s</article></main>') % (
            kick, E(title), state, tip, V.pali_link(d['id']), V.unique_refs('\n'.join(rows)), V.chapter_extras(d['id']), V.render_footnotes(d), src, V.render_pager(*V.neighbours(d['id'])))
    page = V.template().replace('{{TITLE}}', E(page_title)).replace('{{MAIN}}', main)
    outp = os.path.join(ROOT, 'site/vi/vinaya/%s.html' % d['id'])
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    open(outp, 'w', encoding='utf-8').write(page)
    print('đã dựng', os.path.relpath(outp, ROOT), len(page), 'byte;', len(rows), 'hàng')

HEAD = open(os.path.join(ROOT, 'site/vi/privacy.html'), encoding='utf-8').read()

if __name__ == '__main__':
    if sys.argv[1:] == ['volumes']:
        for text_id in sorted(i for i in bjt_page.published(ROOT) if bjt_page.is_volume_text(i)):
            build(os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/%s.json' % text_id))
    else:
        build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/bu-vb-ay2.json'))
