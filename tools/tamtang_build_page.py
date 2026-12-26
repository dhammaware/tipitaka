# Dựng trang đọc song ngữ Pāli (BJT) – Việt.
# Chạy: python3 tools/tamtang_build_page.py data/tamtangpaliviet/vinaya/bu-vb-ay2.json
# Mọi trang chỉ có một bản Pāli là BJT (Sư chốt 23/12/2026). Chữ Mahāsaṅgīti của Aniyata 2 còn trong data/ để đối chiếu, không lên trang.
# Cổng xuất bản: bài phải có trong data/bjt/PUBLISH.txt và tệp xếp đã duyệt.
# Không bao giờ ghi trường reviewer ra trang.
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page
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
    rows = []
    for u in d['units']:
        inner = cells.get(u['n'], '')
        vi = V.link_markers(italicise(u['vi'], u.get('italic')), u.get('footnotes') or [])
        cls = {'heading': 'rw hd', 'center': 'rw ct'}.get(u['kind'], 'rw')
        pc = ('<div class="pl" lang="pi">%s</div>' % inner) if inner else '<div class="pl e" aria-hidden="true"></div>'
        rows.append('<div class="%s" id="k%d">%s<div class="vn" lang="vi">%s</div></div>' % (cls, u['n'], pc, vi))
    title = re.sub(r'^[\d. ]+', '', d['title_vi']).capitalize() or d['title_vi'].strip()    # chương Sekhiya: nguồn chỉ đặt tên bằng số (8. 1. 1.)
    for name in PROPER: title = title.replace(name.lower(), name)
    tip = E(bjt_page.TIP)
    src = V.source_line()
    src += '<p>%s</p>' % bjt_note
    main = ('<main id="main"><article class="read bi"><h1>%s</h1>'
            '<p class="src ui">Bản đọc thử · Pāli (BJT) – Việt <button class="ibtn" type="button" aria-expanded="false" aria-controls="i-cols" aria-label="Về hai cột">i</button></p>'
            '<div class="itip" id="i-cols" hidden>%s</div>%s'
            '<div class="cols" role="group" aria-label="Pāli và Việt"><div class="ch ui" aria-hidden="true"><span>Pāli</span><span>Việt</span></div>\n%s\n</div>'
            '%s%s<aside class="note srcn">%s</aside>%s</article></main>') % (
            E(title), tip, V.pali_link(d['id']), V.unique_refs('\n'.join(rows)), V.chapter_extras(d['id']), V.render_footnotes(d), src, V.render_pager(*V.neighbours(d['id'])))
    page = V.template().replace('{{TITLE}}', E(title)).replace('{{MAIN}}', main)
    outp = os.path.join(ROOT, 'site/vi/vinaya/%s.html' % d['id'])
    os.makedirs(os.path.dirname(outp), exist_ok=True)
    open(outp, 'w', encoding='utf-8').write(page)
    print('đã dựng', os.path.relpath(outp, ROOT), len(page), 'byte;', len(rows), 'hàng')

HEAD = open(os.path.join(ROOT, 'site/vi/privacy.html'), encoding='utf-8').read()

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/bu-vb-ay2.json'))
