# Dựng trang đọc chỉ có cột Việt cho các bài Tạng Luật chưa ghép Pāli, cùng trang mục lục /vi/vinaya/ và cây thư mục.
# Tập 4 đến 9: các bài có Pāli do tamtang_build_page.py dựng; tệp này dựng phần đầu sách và phần phụ chú (tên, tầng mục ở tamtang_volume_outline.py).
# Giữ nguyên lời dịch và chú thích; không thêm số đoạn hay ký hiệu vào phần dịch (số trong trang là của chính nguồn).
# Chạy: python3 tools/tamtang_build_vi_pages.py
import functools, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tamtang_ingest_vinaya as ing
import tamtang_build_page as B
import bjt_page
import search_index
import vinaya_links
import tamtang_volume_outline as outline
ROOT = B.ROOT; E = html.escape
V = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya'); OUT = os.path.join(ROOT, 'site/vi/vinaya')
# bài có trang song ngữ riêng (tamtang_build_page.py dựng): bài đã verified và mọi bài trong danh sách trắng BJT
PALI_PAGE = {'bu-vb-ay2'} | bjt_page.published(ROOT)
FRONT = {'bu-vb-front-v1': 'Tập 1: mục lục, lời giới thiệu, chữ viết tắt', 'bu-vb-front-v2': 'Tập 2: mục lục, lời giới thiệu, chữ viết tắt',
         'bi-vb-front': 'Tập 3: mục lục, lời giới thiệu, chữ viết tắt', **outline.VIETNAMESE_ONLY}

@functools.lru_cache(maxsize=None)
def order():
    # Thứ tự bài ghi sẵn ở vinaya-order.json, vì kho công khai không có bản gốc để đọc lại. Người gọi không sửa danh sách trả về.
    with open(os.path.join(ing.ROOT, 'vinaya-order.json'), encoding='utf-8') as f: return json.load(f)['ids']

def load(i): return json.load(open(os.path.join(V, i + '.json'), encoding='utf-8'))

def italic_soft(t, parts):
    out, cur = [], 0
    for s in parts or []:
        i = t.find(s, cur)
        if i < 0: continue
        out.append(E(t[cur:i])); out.append('<i>' + E(s) + '</i>'); cur = i + len(s)
    out.append(E(t[cur:])); return ''.join(out)

def link_markers(h, ns):
    for n in ns:
        h = h.replace('[%d]' % n, '<a class="fr" id="fr%d" href="#fn%d">[%d]</a>' % (n, n, n), 1)
    return h

def unique_refs(h):
    # một chú thích được nhắc hai lần trong trang (bu-vb-2-2, bu-vb-2-4): chỉ chỗ đầu giữ id, để id không trùng
    seen = set()
    def keep(m):
        first = m.group(1) not in seen; seen.add(m.group(1))
        return m.group(0) if first else '<a class="fr" href='
    return re.sub(r'<a class="fr" id="(fr\d+)" href=', keep, h)

def render_footnotes(d):
    # chú thích của dịch giả ở cuối bài; trang chỉ có tiếng Việt và trang song ngữ dùng chung
    if not d.get('footnotes'): return ''
    ps = ['<p class="fn" id="fn%d"><a href="#fr%d">[%d]</a> <span lang="vi">%s</span></p>' % (f['n'], f['n'], f['n'], italic_soft(f['vi'], f.get('italic'))) for f in d['footnotes']]
    return '<section class="fns" aria-label="Chú thích">%s</section>' % ''.join(ps)

def render_pager(prev, nxt):
    return '<nav class="pager ui" aria-label="Chuyển bài">%s<a class="btn" href="index.html">Mục lục</a>%s</nav>' % (
        ('<a class="btn" href="%s.html">‹ Trước</a>' % prev) if prev else '<span></span>',
        ('<a class="btn" href="%s.html">Sau ›</a>' % nxt) if nxt else '<span></span>')

def neighbours(i):
    # bài trước và bài sau theo thứ tự của nguồn
    ids = order(); k = ids.index(i)
    return ids[k - 1] if k else None, ids[k + 1] if k + 1 < len(ids) else None

def group_heading(d):
    # bài đầu phẩm có hai tiêu đề liền nhau, tên phẩm rồi tên điều học, và số của tên điều học nối tiếp số của phẩm
    # (5. 2. rồi 5. 2. 1.): trả về (tên phẩm, tên điều học); bài khác trả về None
    if outline.is_volume_text(d['id']): return None      # tập 4 trở đi có tầng mục riêng
    hs = lead_headings(d)
    if len(hs) < 2: return None
    a, b = (re.findall(r'\d+', re.match(r'[\d. ]*', x).group(0)) for x in (hs[0], hs[1]))
    return (hs[0], hs[1]) if a and len(b) == len(a) + 1 and b[:len(a)] == a else None

def label(d):
    f = d['units'][0]
    if d['id'] in FRONT: return FRONT[d['id']]
    if outline.is_volume_text(d['id']): return outline.outline(d)[1]
    g = group_heading(d)
    if g: return g[1]
    return f['vi'] if f['kind'] == 'heading' else d['title_vi']

PAGE = None
def template():
    h = B.HEAD
    h = h.replace('../assets/', '../../assets/').replace('../vi/index.html', '../index.html')
    # tệp mã và kiểu không mang số bản ?v=: site/_headers bắt trình duyệt hỏi lại ETag mỗi lần mở (tools/test_asset_cache.py giữ quy tắc này)
    h, a = re.subn(r'<script src="../../assets/tk\.js"></script>', '<script src="../../assets/tk.js"></script>\n<script src="../../assets/tree.js"></script>', h)
    if a != 1 or h.count('../../assets/tk.css"') != 1: raise SystemExit('Mẫu trang đã đổi, không đặt được CSS và JS')
    h = h.replace('<title>Bảo mật & Bản quyền · Tipiṭaka</title>', '<title>{{TITLE}} · Tạng Luật · Tipiṭaka</title>')
    # đường dẫn đầu trang: › Tạng Luật, đứng ngay sau chữ Tipiṭaka của logo nên không ghi lại chữ ấy (mẫu gốc ghi tên trang Chính sách)
    h = re.sub(r'<span class="crumb hide-s">.*?</span>\n', '<span class="crumb hide-s"><span aria-hidden="true">› </span><a href="index.html">Tạng Luật</a></span>\n', h, count=1, flags=re.S)
    # nút mở cây thư mục (chỉ hiện khi tree.js chạy, trên màn hẹp)
    h = h.replace('<span class="sp"></span>', '<span class="sp"></span>', 1)
    h = h.replace('<a class="btn" href="../index.html" aria-label="Trang chủ"', '<button class="btn" id="tree-btn" type="button" hidden aria-expanded="false" aria-controls="tree" aria-label="Mở cây thư mục" title="Cây thư mục"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg></button>\n<a class="btn" href="../index.html" aria-label="Trang chủ"', 1)
    h = re.sub(r'<span class="langs".*?</span>\n', '', h, flags=re.S)
    i = h.index('<main'); j = h.index('</main>') + len('</main>')
    h = h[:i] + '<div class="shell" data-tree="../../assets/tree.json"><nav class="tree" id="tree" aria-label="Cây thư mục Tam tạng"></nav>{{MAIN}}</div>' + h[j:]
    return h.replace('href="privacy.html"', 'href="../privacy.html"')

# mô tả từng chương lấy nguyên văn từ Lời giới thiệu trong phần đầu tập: mã trang chương -> (mã trang đầu tập, số khối trong tệp JSON, số tập)
DESC = {'bu-vb-1': ('bu-vb-front-v1', 290, 1), 'bu-vb-2': ('bu-vb-front-v1', 291, 1), 'bu-vb-3': ('bu-vb-front-v1', 292, 1),
        'bu-vb-4': ('bu-vb-front-v1', 293, 1), 'bu-vb-5': ('bu-vb-front-v1', 294, 1), 'bu-vb-6': ('bu-vb-front-v1', 296, 1),
        'bu-vb-7': ('bu-vb-front-v1', 297, 1), 'bu-vb-8': ('bu-vb-front-v1', 298, 1), 'bu-vb-9': ('bu-vb-front-v1', 299, 1),
        'bi-vb-1-1': ('bi-vb-front', 154, 3), 'bi-vb-2': ('bi-vb-front', 155, 3), 'bi-vb-3': ('bi-vb-front', 156, 3),
        'bi-vb-4': ('bi-vb-front', 157, 3), 'bi-vb-5': ('bi-vb-front', 158, 3), 'bi-vb-6': ('bi-vb-front', 159, 3), 'bi-vb-7': ('bi-vb-front', 160, 3)}

def render_desc(cid, docs):
    # khối mô tả chương: chữ trích liền mạch từ Lời giới thiệu (bỏ dấu gạch đầu dòng), kèm liên kết tới đúng khối ấy
    if cid not in DESC: return ''
    fid, n, vol = DESC[cid]
    u = next(x for x in docs[fid]['units'] if x['n'] == n)
    txt = u['vi'].lstrip('- ').strip()
    if cid == 'bu-vb-1': txt = txt.split('. ')[0] + '.'    # chỉ câu nói về chương Verañjā
    if txt.endswith('.') and cid != 'bu-vb-1': txt = txt[:-1]
    body = B.italicise(txt, u.get('italic'))
    return ('<aside class="chd ui"><p class="chd-t">Lời giới thiệu của tập nói về chương này</p>'
            '<p class="chd-x" lang="vi">%s</p><p class="chd-s"><a href="%s.html#k%d">Lời giới thiệu, tập %d</a></p></aside>') % (body, fid, n, vol)

# lời giới thiệu từng chương ở hộp nổi của mục lục: phần đầu của mã bài -> (mã trang đầu tập, số khối). Tập 1 đến 3 dùng lại DESC,
# riêng chương Verañjā có hẳn một đoạn dài hơn. Phân Tích Cách Dàn Xếp (pv-4-6) và Điều Lợi Ích (pv-8) được nguồn tả chung trong đoạn của chương đứng trước.
LEAD = {**{k: v[:2] for k, v in DESC.items()}, 'bu-vb-1': ('bu-vb-front-v1', 311),
        **{'mv-%d' % c: ('mv-front-v4', c + 9) for c in range(1, 6)}, **{'mv-%d' % c: ('mv-front-v5', c + 2) for c in range(6, 11)},
        **{'cv-%d' % c: ('cv-front-v6', c + 9) for c in range(1, 5)}, **{'cv-%d' % c: ('cv-front-v7', c + 4) for c in range(5, 13)},
        **{'pv-%d' % c: ('pv-front-v8', c + 5) for c in range(1, 5)},
        **{'pv-%d' % c: ('pv-front-v9', c - 1 if c < 8 else c - 2) for c in range(5, 21)}}

# hai chỗ ấy có thêm một dòng ở đầu hộp nổi để người đọc biết là lời dẫn chung
SHARED_LEAD = {'pv-4-6', 'pv-8'}

def lead_of(first):
    # lời giới thiệu của chương có bài đầu là first: (mã khối, chữ nguyên văn chỉ bỏ dấu đầu dòng hay số thứ tự của danh sách), không có thì None
    key = first if first in LEAD else '-'.join(first.split('-')[:2])
    if key not in LEAD: return None
    fid, n = LEAD[key]
    u = next(x for x in load(fid)['units'] if x['n'] == n)
    return '%s-%d' % (fid, n), B.italicise(re.sub(r'^(?:- |● |\d+\. )', '', u['vi']).strip(), u.get('italic'))

LONG_CHAPTER = 15   # chương có trên 15 bài thì gập lại

def lead_headings(d):
    # các tiêu đề liền nhau ở đầu bài (bài đầu mỗi phẩm có hai tiêu đề: tên phẩm rồi tên bài)
    out = []
    for u in d['units']:
        if u['kind'] != 'heading': break
        out.append(u['vi'])
    return out

def build_kids(tree, docs):
    # trang mở đầu chương -> danh sách mục con trực tiếp: (mã bài, tên bài, tên phẩm hoặc None); mọi chữ lấy nguyên văn từ nguồn
    kids = {}
    def walk(ns):
        for n in ns:
            if n.get('i') and n.get('c'):
                items = []
                for c in n['c']:
                    hs = lead_headings(docs[c['i']]); name = c['t']; grp = None
                    if len(hs) >= 2 and re.search(r'PHẨM', hs[0], re.I): grp, name = hs[0], hs[-1]   # bài đầu của phẩm
                    m = re.match(r'^(\d+)\. (\d+)\.', c['t'])
                    items.append((c['i'], name, grp, m.groups() if m else None))
                kids[n['i']] = items
            if n.get('c'): walk(n['c'])
    walk(tree); return kids

def toc_phams(docs, front):
    # tên phẩm ghi trong mục lục của tập (ví dụ chương Sekhiya, nguồn chỉ đánh số bài): {(8, 1): '8. 1. Phẩm Tròn Đều'}
    out = {}
    for u in docs[front]['units']:
        m = re.match(r'^(\d+)\. (\d+)\. ?-? ?(Phẩm .+)$', u['vi'].strip())
        if m: out[(m.group(1), m.group(2))] = '%s. %s. %s' % (m.group(1), m.group(2), m.group(3))
    return out

def render_kids(items, phams):
    # chương ngắn: danh sách viền mảnh mở sẵn; chương dài: gập trong một mục bấm mở, chia theo phẩm
    def li(i, t): return '<li><a href="%s.html">%s</a></li>' % (i, E(t))
    n = len(items)
    if n <= LONG_CHAPTER:
        return '<nav class="chl ui" aria-label="Trong chương này"><p class="chl-h">Trong chương này</p><ul class="list vlist">%s</ul></nav>' % ''.join(li(i, t) for i, t, g, k in items)
    groups = []; cur = None
    for i, t, g, k in items:
        key = k
        if key is not None and (cur is None or cur[0] != key):
            cur = [key, g or phams.get(key), []]; groups.append(cur)
        elif cur is None:
            cur = [None, None, []]; groups.append(cur)
        if g and not cur[1]: cur[1] = g
        cur[2].append((i, t))
    body = ''
    for key, head, its in groups:
        bare = all(not re.search(r'[A-Za-zÀ-ỹ]{2,}', t) for _, t in its)
        ul = '<ul class="list vlist%s">%s</ul>' % (' chnum' if bare else '', ''.join(li(i, t) for i, t in its))
        body += ('<h3 class="chl-g">%s</h3>' % E(head) if head else '') + ul
    return ('<nav class="chl chlong ui" aria-label="Trong chương này"><details><summary>Danh sách %d bài trong chương này</summary>%s</details></nav>' % (n, body))

def chapter_extras(i):
    # mô tả chương và danh sách bài của trang mở đầu chương, cho trang có Pāli; bài thường trả về chuỗi rỗng
    ids = [x for x in order() if not outline.is_volume_text(x)]      # tập 4 trở đi không có trang mở đầu chương
    if not any(x.startswith(i + '-') for x in ids): return ''
    docs = {x: load(x) for x in ids}; titles = {x: label(docs[x]) for x in ids}; vols = {x: docs[x]['translation']['volume'] for x in ids}
    groups = {x: group_heading(docs[x])[0] for x in ids if group_heading(docs[x])}
    kids = build_kids(build_tree(ids, titles, vols, groups), docs).get(i)
    return render_desc(i, docs) + render_kids(kids, toc_phams(docs, 'bu-vb-front-v2')) if kids else ''

def pali_link(i):
    """Lối sang chữ Pāli BJT của đúng bài này ở /pali/bjt/vinaya/ (vinaya_links.py); bài chưa có bên Pāli thì không bày."""
    hit = vinaya_links.pali_for_vi(i)
    if not hit: return ''
    page, anchor = hit
    return ('<div class="xlink ui"><span>Chữ Pāli</span><ul><li><a href="../../pali/bjt/vinaya/%s.html#%s" lang="vi">Ấn bản Buddha Jayanti (BJT)</a></li></ul></div>' % (page, anchor))

def build_page(d, prev, nxt, titles, kids=None, phams=None, docs=None):
    t = d['translation']; rows = []; units = d['units']
    h1 = label(d); skip = 0
    if units[0]['kind'] == 'heading' and d['id'] not in FRONT: skip = 1     # tiêu đề đầu bài làm h1, không lặp lại
    g = group_heading(d); kick = ''
    if g: skip = 2; kick = '<p class="kick ui">%s</p>' % E(g[0])     # tên phẩm đứng nhỏ trên tên điều học
    for u in units[skip:]:
        k = u['kind']; cls = {'heading': 'rw hd', 'center': 'rw ct'}.get(k, 'rw')
        body = link_markers(B.italicise(u['vi'], u.get('italic')), u.get('footnotes', []))
        rows.append('<div class="%s" id="k%d"><div class="vn" lang="vi">%s</div></div>' % (cls, u['n'], body))
    kidlist = render_kids(kids[d['id']], phams or {}) if kids and kids.get(d['id']) else ''   # danh sách các bài thuộc chương, đặt dưới câu mở đầu
    desc = render_desc(d['id'], docs) if docs else ''
    if kidlist: kidlist = desc + kidlist                  # chương có danh sách bài: mô tả đứng dưới câu mở đầu, trên danh sách
    else: rows.insert(0, desc) if desc else None          # chương không có danh sách: mô tả đứng đầu trang
    fns = render_footnotes(d)
    tip = ('Trang này chỉ có bản dịch tiếng Việt của Tỳ khưu Indacanda. Phần chữ Pāli đối chiếu sẽ thêm sau, '
           'khi từng đoạn đã được người đọc xem kỹ.')
    if d['id'] in outline.VIETNAMESE_ONLY: tip = 'Phần này của sách hiện có tiếng Việt.'
    src = source_line()
    pn = render_pager(prev, nxt)
    main = ('<main id="main"><article class="read vo">%s<h1>%s</h1>'
            '<p class="src ui">Tập %d · bản đọc thử, chỉ có tiếng Việt <button class="ibtn" type="button" aria-expanded="false" aria-controls="i-vo" aria-label="Về trang này">i</button></p>'
            '<div class="itip" id="i-vo" hidden>%s</div>%s\n%s\n%s<aside class="note srcn">%s</aside>%s</article></main>') % (
            kick, E(h1), t['volume'], E(tip), pali_link(d['id']), unique_refs('\n'.join(rows)) + kidlist, fns, src, pn)
    return PAGE.replace('{{TITLE}}', E(h1)).replace('{{MAIN}}', main)

def source_line():
    """Dòng cuối trang ghi dịch giả (câu chữ Sư chốt 24/12/2026): chữ thuần, không liên kết ra ngoài."""
    return '<p>Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).</p>'

def node_texts(node):
    """Mã các bài nằm trong một mục của cây: không kể trang mở đầu chương, phần đầu sách và phần phụ chú."""
    if node.get('c'): return [i for c in node['c'] for i in node_texts(c)]
    return [] if node['i'] in FRONT else [node['i']]

def first_text(node): return node['i'] if node.get('i') else first_text(node['c'][0])

def group_nodes(nodes, phams):
    """Gom các bài liền nhau của một phẩm: danh sách (tên phẩm hoặc None, các mục). Tên lấy từ bài đầu phẩm (khoá g của cây);
    chương Sekhiya nguồn chỉ đánh số bài nên tên phẩm lấy ở mục lục đầu tập (toc_phams)."""
    out, key = [], None
    for n in nodes:
        p = num_path(n['i']) if n.get('i') else None
        head = p[:-1] if p and len(p) > 1 else None
        if n.get('g') or head != key or not out:
            key = head
            name = n.get('g') or (phams.get(tuple(str(x) for x in head)) if head and len(head) == 2 and n['i'].startswith('bu-') else None)
            if name or not out or out[-1][0]: out.append((name, []))
        out[-1][1].append(n)
    return out

def build_index(tree, titles, pending):
    """Mục lục Tạng Luật: mỗi tập một khung, mỗi chương một dòng bấm mở, phẩm nằm trong chương. <details> nên tắt JavaScript vẫn mở được."""
    phams = toc_phams({'bu-vb-front-v2': load('bu-vb-front-v2')}, 'bu-vb-front-v2')

    def pali_mark(i): return '' if i not in PALI_PAGE else 'có đối chiếu Pāli, chờ duyệt' if i in pending else 'có đối chiếu Pāli'

    def shared_mark(ids):
        # nhãn đối chiếu chỉ ghi một lần, ở tầng cao nhất mà mọi bài cùng một nhãn; các tầng dưới không lặp lại
        marks = {pali_mark(i) for i in ids}
        return marks.pop() if len(marks) == 1 else ''

    def note(ids, told):
        mark = '' if told else shared_mark(ids)
        return '%d bài%s' % (len(ids), ' · ' + mark if mark else ''), told or bool(mark)

    def link(n, told, lead=''):
        mark = '' if told else pali_mark(n['i'])
        return '<a href="%s.html"%s>%s</a>%s' % (n['i'], lead, E(titles[n['i']]), ' <span class="sg-c">%s</span>' % mark if mark else '')

    leads = {}      # mã khối -> lời giới thiệu, đặt ẩn ở cuối mục lục cho note-tip.js đọc
    def lead_attr(first):
        found = lead_of(first)
        if not found: return ''
        leads['lead-' + found[0]] = found[1]
        return ' data-note="lead-%s"%s' % (found[0], ' data-note-about="Lời dẫn gộp chung với chương đứng trước."' if first in SHARED_LEAD else '')

    def fold(name, nodes, told, depth, opening=None, grouped=True, lead=''):
        text, told = note([i for n in nodes for i in node_texts(n)], told)
        first = '<li><a href="%s.html">Trang mở đầu chương</a></li>' % opening if opening else ''
        return '<details class="sg"><summary><span%s>%s</span> <span class="sg-c">%s</span></summary><ol>%s%s</ol></details>' % (lead, E(name), text, first,
            rows(nodes, told, depth + 1) if grouped else ''.join(row(n, told, depth + 1) for n in nodes))      # bài của một phẩm thì không gom lại nữa

    def rows(nodes, told, depth):
        # depth: 1 là trong một chương, 2 là trong một phần hay một phẩm; sâu hơn thì chỉ còn tên nhóm đứng trên danh sách
        out = ''
        for name, group in group_nodes(nodes, phams):
            if name and all(not re.search(r'[^\W\d_]', titles[n['i']]) for n in group):      # bài nguồn chỉ đặt tên bằng số: một hàng ô số
                out += '<li class="sg-p"><span>%s</span><ul class="sg-n">%s</ul></li>' % (E(name), ''.join(
                    '<li><a href="%s.html" aria-label="%s">%d</a></li>' % (n['i'], E(titles[n['i']]), num_path(n['i'])[-1]) for n in group))
            elif name: out += '<li>%s</li>' % fold(name, group, told, depth, grouped=False)
            else: out += ''.join(row(n, told, depth) for n in group)
        return out

    def row(n, told, depth):
        if not n.get('c'): return '<li>%s</li>' % link(n, told)
        if depth < 2: return '<li>%s</li>' % fold(n['t'], n['c'], told, depth, n.get('i'))
        return '<li class="sg-p"><span>%s</span><ol>%s</ol></li>' % (E(n['t']), rows(n['c'], told, depth + 1))

    cards = []
    for v, vol in enumerate(tree[0]['c'], 1):
        text, told = note(node_texts(vol), False); body = ''
        for name, group in group_nodes(vol['c'], {}):
            if name: body += fold(name, group, told, 0, grouped=False, lead=lead_attr(group[0]['i'])); continue
            for n in group:
                lead = lead_attr(n.get('i') or first_text(n))
                body += fold(n['t'], n['c'], told, 0, n.get('i'), lead=lead) if n.get('c') else '<div class="sg sg-1">%s</div>' % link(n, told, lead)
        cards.append('<details class="bk"><summary><span class="bk-n">Tập %d</span> <span class="bk-p">%s</span> <span class="bk-c">%s</span></summary><div class="bk-b">%s</div></details>' % (v, E(vol['t']), text, body))
    intro = ('<p class="src ui">Bản dịch tiếng Việt của Tỳ khưu Indacanda. '
             'Phần chữ Pāli đối chiếu sẽ thêm dần ở từng bài; ở chỗ ghi “chờ duyệt”, việc xếp chữ Pāli theo từng đoạn chưa được đọc lại hết. '
             '<button class="ibtn" type="button" aria-expanded="false" aria-controls="i-toc" aria-label="Về mục lục này">i</button></p>'
             '<div class="itip" id="i-toc" hidden>Bấm tên tập, tên chương hoặc tên phẩm để mở hay gập danh sách bài. Ở chương Sekhiya, mỗi ô số là một điều học. '
             'Trên máy tính, đưa chuột vào tên chương thì hiện lời giới thiệu về chương ấy, trích nguyên văn Lời giới thiệu ở đầu tập. '
             'Nhãn “có đối chiếu Pāli” ghi ở tập hay chương nào thì đúng cho mọi bài trong đó; nếu chỉ một số bài có, nhãn nằm ngay ở bài ấy.</div>')
    notes = '<div hidden>%s</div>' % ''.join('<p id="%s" lang="vi">%s</p>' % x for x in leads.items())
    main = '<main id="main"><article class="read vo toc vtoc"><h1>Tạng Luật</h1>%s%s%s</article></main>' % (intro, ''.join(cards), notes)
    return PAGE.replace('{{TITLE}} · Tạng Luật', 'Mục lục').replace('{{MAIN}}', main)

def num_path(i):
    # đường số của mã bài: bu-vb-2-1 -> (2, 1); bu-vb-ay2 -> (4, 2); '-b' (tiêu đề trùng số) cùng đường với bài trước
    if i == 'bu-vb-ay2': return (4, 2)
    m = re.match(r'^(?:bu|bi)-vb-((?:\d+-?)+?)(?:-b)?$', i)
    return tuple(int(x) for x in m.group(1).split('-')) if m else None

# Tên tắt tám nhóm điều học, theo số chương của từng tập; tên Pāli đầy đủ nằm ở GR trong reader.js
CODES = {'bu': {2: 'pj', 3: 'ss', 4: 'ay', 5: 'np', 6: 'pc', 7: 'pd', 8: 'sk', 9: 'as'},
         'bi': {1: 'pj', 2: 'ss', 3: 'np', 4: 'pc', 5: 'pd', 6: 'sk', 7: 'as'}}
# Bài gồm nhiều điều học trong sách: ni pācittiya 91-93, ni pāṭidesanīya 1-8
SPAN = {'bi-vb-4-9-8': 3, 'bi-vb-5-1': 8}

def short_codes(ids):
    # số điều đếm liền trong cả nhóm (nissaggiya 11 là 5. 2. 1.), đếm theo thứ tự bài vì sách có chỗ in trùng số (6. 4. 4.)
    out = {}; count = {}
    for i in ids:
        p = num_path(i)
        code = CODES[i[:2]].get(p[0]) if p else None
        if not code: continue
        if len(p) == 1: out[i] = code; continue
        a = count.get((i[:2], code), 0) + 1; b = a + SPAN.get(i, 1) - 1; count[(i[:2], code)] = b
        out[i] = '%s%d' % (code, a) if a == b else '%s%d-%d' % (code, a, b)
    return out

def build_tree(ids, titles, vols, groups, docs=None):
    codes = short_codes(ids)
    works = {1: 'Phân Tích Giới Tỳ Khưu, tập I', 2: 'Phân Tích Giới Tỳ Khưu, tập II', 3: 'Phân Tích Giới Tỳ Khưu Ni'}
    vol_nodes = []
    for v in (1, 2, 3):
        top = {'t': works[v], 'c': []}; stack = []
        for i in ids:
            if vols[i] != v: continue
            node = {'i': i, 't': titles[i]}; p = num_path(i)
            if i in groups: node['g'] = groups[i]      # tên phẩm, hiện nhỏ trên bài đầu phẩm và tìm được
            if i in codes: node['a'] = codes[i]        # tên tắt cho ô Tìm bài, ví dụ np11
            if p is None: top['c'].append(node); stack = []; continue
            while stack and not (len(stack[-1][0]) < len(p) and p[:len(stack[-1][0])] == stack[-1][0]): stack.pop()
            (stack[-1][1].setdefault('c', []) if stack else top['c']).append(node); stack.append((p, node))
        vol_nodes.append(top)
    if docs: vol_nodes += outline.build_tree(ids, docs)
    return [{'t': 'Tạng Luật', 'k': 'vinaya', 'c': vol_nodes}]   # k: khoá Tạng để chọn biểu tượng (vinaya | sutta | abhidhamma)

def main():
    global PAGE
    PAGE = template(); ids = order(); os.makedirs(OUT, exist_ok=True)
    docs = {i: load(i) for i in ids}; titles = {i: label(docs[i]) for i in ids}; vols = {i: docs[i]['translation']['volume'] for i in ids}
    groups = {i: group_heading(docs[i])[0] for i in ids if group_heading(docs[i])}
    pending = {i for i in ids if outline.is_volume_text(i) and i in PALI_PAGE and bjt_page.pending_notes(ROOT, i) is not None}
    tree = build_tree(ids, titles, vols, groups, docs); kids = build_kids(tree, docs); phams = toc_phams(docs, 'bu-vb-front-v2'); n = 0
    for k, i in enumerate(ids):
        if i in PALI_PAGE: continue
        prev = ids[k - 1] if k else None; nxt = ids[k + 1] if k + 1 < len(ids) else None
        open(os.path.join(OUT, i + '.html'), 'w', encoding='utf-8').write(build_page(docs[i], prev, nxt, titles, kids, phams, docs)); n += 1
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(build_index(tree, titles, pending))
    import tamtang_build_sutta_pages as sutta      # nhập ở đây vì tệp ấy cũng nhập tệp này
    tree.append(sutta.build_tree(sutta.all_books()))      # cây thư mục chung cho cả hai Tạng
    json.dump(tree, open(os.path.join(ROOT, 'site/assets/tree.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    search_index.write(ROOT)      # trang đổi thì chỉ mục tìm kiếm đổi theo
    print('đã dựng %d trang bài và trang mục lục' % n)

if __name__ == '__main__': main()
