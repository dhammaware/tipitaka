# Dựng hai khối của Trang chủ (site/vi/index.html, site/en/index.html): khung "Đọc theo Tạng" và bốn ô "Cách chia của Tam tạng".
# Mọi con số đếm từ cây thư mục của trang, không gõ tay; phần còn lại của Trang chủ giữ nguyên.
# Chạy: python3 tools/home_build.py (ghi lại), thêm --check để chỉ so, không ghi.
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
DHAMMAPATHA = 'https://dhammaware.org/dpt/'
# Số bài có bản Việt ở DhammaPāṭha, chép từ dpt/stats.json của dhammaware.org ngày 27/12/2026. Trang ấy đổi số thì sửa ở đây.
DHAMMAPATHA_TEXTS = {'dn': 34, 'mn': 152, 'sn': 1805, 'an': 1395}
# khoá, tên Việt, tên Pāli, nghĩa tiếng Anh, đường dẫn ở DhammaPāṭha (Trường Bộ nằm ngay trang đầu)
NIKAYAS = [('dn', 'Trường Bộ', 'Dīgha Nikāya', 'Long Discourses', '', '#dn'),
           ('mn', 'Trung Bộ', 'Majjhima Nikāya', 'Middle-length Discourses', 'mn/', ''),
           ('sn', 'Tương Ưng Bộ', 'Saṃyutta Nikāya', 'Connected Discourses', 'sn/', ''),
           ('an', 'Tăng Chi Bộ', 'Aṅguttara Nikāya', 'Numerical Discourses', 'an/', '')]
VOLUMES = [('bu-vb-front-v1', 'Phân Tích Giới Tỳ Khưu, tập I', 'Bhikkhu Vibhaṅga, volume I'),
           ('bu-vb-front-v2', 'Phân Tích Giới Tỳ Khưu, tập II', 'Bhikkhu Vibhaṅga, volume II'),
           ('bi-vb-front', 'Phân Tích Giới Tỳ Khưu Ni', 'Bhikkhunī Vibhaṅga'),
           ('mv-front-v4', 'Đại Phẩm, tập I', 'Mahāvagga, volume I'),
           ('mv-front-v5', 'Đại Phẩm, tập II', 'Mahāvagga, volume II'),
           ('cv-front-v6', 'Tiểu Phẩm, tập I', 'Cullavagga, volume I'),
           ('cv-front-v7', 'Tiểu Phẩm, tập II', 'Cullavagga, volume II'),
           ('pv-front-v8', 'Tập Yếu, tập I', 'Parivāra, volume I'),
           ('pv-front-v9', 'Tập Yếu, tập II', 'Parivāra, volume II')]
# Sách Tiểu Bộ đã có bản Việt, theo thứ tự trong cây
BOOKS = [('kn-khp-1', 'Tiểu Tụng', 'Khuddakapāṭha'), ('kn-dhp-1', 'Pháp Cú', 'Dhammapada'), ('kn-ud-1-1', 'Phật Tự Thuyết', 'Udāna'),
         ('kn-iti-1-1', 'Phật Thuyết Như Vậy', 'Itivuttaka'), ('kn-vv-1-1', 'Chuyện Thiên Cung', 'Vimānavatthu'),
         ('kn-pv-1-1', 'Chuyện Ngạ Quỷ', 'Petavatthu'), ('kn-thag-1', 'Trưởng Lão Kệ', 'Theragāthā'), ('kn-thig-1', 'Trưởng Lão Ni Kệ', 'Therīgāthā')]
VI_NUMBERS = ['không', 'một', 'hai', 'ba', 'bốn', 'năm', 'sáu', 'bảy', 'tám', 'chín', 'mười', 'mười một', 'mười hai', 'mười ba', 'mười bốn', 'mười lăm', 'mười sáu', 'mười bảy', 'mười tám']
EN_NUMBERS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen', 'fifteen', 'sixteen', 'seventeen', 'eighteen']
ICONS = {'vinaya': '<path d="M12 3v18M7 21h10M5 7h14"/><path d="M5 7l-3 7a3.5 3.5 0 0 0 6 0zM19 7l-3 7a3.5 3.5 0 0 0 6 0z"/>',
         'sutta': '<path d="M12 6.5C10 5 7 4.5 3 4.5v14c4 0 7 .5 9 2 2-1.5 5-2 9-2v-14c-4 0-7 .5-9 2zM12 6.5v14"/>',
         'abhidhamma': '<path d="M12 3 3 8l9 5 9-5zM3 13l9 5 9-5M3 17l9 5 9-5"/>',
         'commentary': '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
         'open': '<path d="M9 5l7 7-7 7"/>', 'find': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>', 'out': '<path d="M7 17 17 7M9 7h8v8"/>'}


def icon(name, cls=''):
    return '<svg%s viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % (' class="%s"' % cls if cls else '', ICONS[name])


def load(path):
    with open(os.path.join(SITE, path), encoding='utf-8') as f:
        return json.load(f)


def first_text(node):
    return node.get('i') or node.get('p') or first_text(node['c'][0])


def count_texts(node):
    """Số bài trong một nhánh cây; trang "(tiếp)" (mã có đuôi --2) là phần sau của cùng một bài nên không đếm."""
    if node.get('c'):
        return sum(map(count_texts, node['c']))
    return 0 if re.search(r'--\d+$', node.get('i') or '') else 1


def by_key(tree):
    return {n['k']: n for n in tree}


def coverage():
    bjt, ms, vi = by_key(load('pali/bjt/tree.json')), by_key(load('pali/ms/tree.json')), by_key(load('assets/tree.json'))
    nikayas = {n['e']: n for n in bjt['sutta']['c']}
    khuddaka = nikayas['Khuddaka Nikāya']['c']
    vi_books = [n for b in vi['sutta']['c'] for n in b['c']]
    if len(vi['vinaya']['c']) != len(VOLUMES) or [n['t'] for n in vi_books] != [b[1] for b in BOOKS]:
        raise SystemExit('Danh sách tập hoặc sách trong home_build.py khác cây bản Việt: sửa VOLUMES, BOOKS.')
    return {'bjt': {k: count_texts(n) for k, n in bjt.items()}, 'nikaya': {k: count_texts(n) for k, n in nikayas.items()}, 'first': {k: first_text(n) for k, n in nikayas.items()},
            'ms': {n['e']: (count_texts(n), first_text(n)) for n in ms['sutta']['c']}, 'ms_pitaka': {k: count_texts(ms[k]) for k in ('vinaya', 'abhidhamma') if k in ms}, 'ms_books': len(next(n for n in ms['sutta']['c'] if n['e'] == 'Khuddaka Nikāya')['c']), 'ms_pitakas': set(ms), 'khuddaka': khuddaka,
            'pali_only': [n for n in khuddaka if n['t'] not in [b[2] for b in BOOKS]]}


class Page:
    def __init__(self, lang, data):
        self.en, self.data = lang == 'en', data
        self.query = '?lang=en' if self.en else ''
        self.vi_root = '../vi/' if self.en else ''

    def t(self, vi, en):
        return en if self.en else vi

    def number(self, n):
        return format(n, ',') if self.en else format(n, ',').replace(',', '.')

    def word(self, n):
        return (EN_NUMBERS if self.en else VI_NUMBERS)[n]

    def texts(self, n):
        return '%s %s' % (self.number(n), self.t('bài', 'texts'))

    def pi(self):
        return '' if self.en else ' lang="pi"'

    def info(self, key, label, text):
        """Nút (i) và khung chữ của nó; info-tip.js hiện khi rê chuột hoặc bấm."""
        return ('<button class="ibtn" type="button" aria-expanded="false" aria-controls="%s" aria-label="%s">i</button>' % (key, label),
                '<div class="itip" id="%s" hidden>%s</div>' % (key, text))

    def contents(self, edition, first='', depth=1):
        """Mục lục của một ấn bản, mở sẵn đúng bộ hoặc đúng sách (tree.js đọc phần sau dấu #)."""
        return '../pali/%s/index.html%s%s' % (edition, self.query, '#%s~%d' % (first, depth) if first else '')

    def nikaya_row(self, key, vi, pali, meaning, path, anchor):
        t, d = self.t, self.data
        n, ms, bjt = d['nikaya'][pali], d['ms'].get(pali), self.contents('bjt', d['first'][pali])
        links = '<a href="%s" aria-label="%s · BJT">BJT</a>' % (bjt, t(vi, pali))
        note = self.texts(n)
        if ms:
            links += '<a href="%s" aria-label="%s · Mahāsaṅgīti">Mahāsaṅgīti</a>' % (self.contents('ms', ms[1]), t(vi, pali))
            if ms[0] != n:
                note = 'BJT %s · Mahāsaṅgīti %s' % (self.number(n), self.number(ms[0]))
        else:
            note += self.not_loaded()
        return ('<div class="nk-r"><div class="nk-n"><b><a href="%s">%s</a></b><i%s>%s</i></div>' % (bjt, t(vi, pali), self.pi(), t(pali, meaning))
                + '<div class="nk-c"><span class="k">%s</span><div class="nk-l"><a href="%s%s%s%s" aria-label="%s · DhammaPāṭha">DhammaPāṭha%s</a></div><small>%s<span class="wd"> · </span><span class="rv-n">%s</span></small></div>'
                % (t('Bản Việt', 'Vietnamese'), DHAMMAPATHA, path, self.query, anchor, t(vi, pali), icon('out', 'ext'), self.texts(DHAMMAPATHA_TEXTS[key]), t('đang rà chữ', 'under review'))
                + '<div class="nk-c"><span class="k">Pāli</span><div class="nk-l">%s</div><small>%s</small></div></div>\n' % (links, note))

    def not_loaded(self):
        return '<span class="wd"> · Mahāsaṅgīti %s</span>' % self.t('chưa nạp', 'not yet')

    def door(self):
        t, d = self.t, self.data
        total, done, rest = len(d['khuddaka']), len(BOOKS), d['pali_only']
        di, db = self.info('i-door', t('Giải thích: Đọc theo Tạng', 'About: Read by Piṭaka'),
                           t('Mỗi hàng cho biết phần ấy đọc được ở đâu. “Bản Việt” là lời dịch, “Pāli” là nguyên văn. BJT là ấn bản Buddha Jayanti (Tích Lan); Mahāsaṅgīti theo Kết tập lần thứ sáu (Miến Điện). Mỗi ấn bản chia và đếm bài một cách, nên các con số không bằng nhau. Dấu mũi tên chéo là đường sang dhammaware.org.',
                             'Each row shows where that part can be read. BJT is the Buddha Jayanti edition (Sri Lanka); Mahāsaṅgīti follows the Sixth Council text (Myanmar). Each edition divides and counts its texts in its own way, so the numbers differ. A slanted arrow leads to dhammaware.org.'))
        pi, pb = self.info('i-dpt', t('Giải thích: bản Việt ở DhammaPāṭha', 'About: the Vietnamese at DhammaPāṭha'),
                           t('DhammaPāṭha đặt bản Pāli cạnh bản dịch của Hòa thượng Thích Minh Châu. Máy đã ghép đoạn, phần rà chữ đang làm và chưa có bài nào rà xong. Mời đọc các bài ấy tại DhammaPāṭha.',
                             'DhammaPāṭha sets the Pāli beside the Vietnamese translation of Venerable Thích Minh Châu. Paragraphs were aligned by machine; the spelling review is under way and no text is finished yet. Those texts can be read at DhammaPāṭha.'))
        ki, kb = self.info('i-kn', t('Giải thích: Tiểu Bộ', 'About: Khuddaka Nikāya'),
                           t('%s sách dưới đây do Tỳ khưu Indacanda dịch. %s sách còn lại mới có Pāli. Vài bài Tiểu Tụng và Kinh Tập cũng có ở DhammaPāṭha, theo bản dịch của Hòa thượng Thích Minh Châu. Số %d sách là theo ấn bản BJT.' % (self.word(done).capitalize(), self.word(len(rest)).capitalize(), total),
                             'The %s books below were translated by Bhikkhu Indacanda. The other %s are in Pāli only for now. A few texts of the Khuddakapāṭha and the Suttanipāta are also at DhammaPāṭha, in the translation of Venerable Thích Minh Châu. The count of %d books follows the BJT edition.' % (self.word(done), self.word(len(rest)), total)))
        volumes = ''.join('<li><a href="%svinaya/%s.html">%s</a></li>' % (self.vi_root, i, t(vi, en)) for i, vi, en in VOLUMES)
        books = ''.join('<li><a href="%ssutta/%s.html">%s</a></li>' % (self.vi_root, i, t(vi, en)) for i, vi, en in BOOKS)
        pali_only = ' '.join('<a href="%s">%s</a>' % (self.contents('bjt', first_text(b), 2), b['t']) for b in rest)
        ms = d['ms'].get('Khuddaka Nikāya')
        kms = ('<a href="%s" aria-label="%s · Mahāsaṅgīti">Mahāsaṅgīti</a>' % (self.contents('ms', ms[1]), t('Tiểu Bộ', 'Khuddaka Nikāya')),
               t('BJT %d sách · Mahāsaṅgīti %d sách', 'BJT %d books · Mahāsaṅgīti %d books') % (total, d['ms_books'])) if ms else ('', '%d %s%s' % (total, t('sách', 'books'), self.not_loaded()))
        kn, vi_sutta = self.contents('bjt', d['first']['Khuddaka Nikāya']), self.vi_root + 'sutta/index.html'
        rows = ''.join(self.nikaya_row(*n) for n in NIKAYAS)
        return ('<section class="door"><div class="door-h"><h2>%s</h2>%s</div>%s<p class="door-s">%s</p>\n' % (t('Đọc theo Tạng', 'Read by Piṭaka'), di, db, t('Mỗi phần ghi rõ dịch giả và phần đã có, phần chưa có', 'Each part names its translator, and what is and is not here yet'))
                + '<div class="pits"><section class="trad pit"><h3><a href="%svinaya/index.html" style="--c:var(--c-vin)">%s%s</a></h3><p>%s<br>%s</p>\n' % (self.vi_root, icon('vinaya'), t('Tạng Luật', 'Vinaya Piṭaka'), t('Đủ bản Việt, %s tập' % self.word(len(VOLUMES)), 'Vietnamese complete, %s volumes' % self.word(len(VOLUMES))), t('Tỳ khưu Indacanda dịch', 'Translated by Bhikkhu Indacanda'))
                + '<details class="more vol" open><summary>%s</summary><ul class="bks">%s</ul></details></section>\n' % (t('%s tập' % self.word(len(VOLUMES)).capitalize(), '%s volumes' % self.word(len(VOLUMES)).capitalize()), volumes)
                + '<section class="trad pit"><h3><a href="../pali/bjt/index.html%s#sutta" style="--c:var(--c-sut)">%s%s</a></h3><p>%s</p>\n' % (self.query, icon('sutta'), t('Tạng Kinh', 'Sutta Piṭaka'), t('Năm bộ Nikāya', 'The five Nikāyas'))
                + '<div class="nk"><div class="nk-r nk-h"><span>%s</span><span>%s %s</span><span>%s</span></div>%s\n' % (t('Bộ', 'Nikāya'), t('Bản Việt', 'Vietnamese'), pi, t('Nguyên văn Pāli', 'Pāli text'), pb)
                + rows
                + '<div class="nk-r"><div class="nk-n"><b><a href="%s">%s</a> %s</b><i%s>%s</i></div>' % (kn, t('Tiểu Bộ', 'Khuddaka Nikāya'), ki, self.pi(), t('Khuddaka Nikāya', 'Minor Collection'))
                + '<div class="nk-c"><span class="k">%s</span><div class="nk-l"><a href="%s">%s</a></div><small>%s</small></div>' % (t('Bản Việt', 'Vietnamese'), vi_sutta, t('%d trong %d sách', '%d of %d books') % (done, total), t('Tỳ khưu Indacanda dịch', 'Bhikkhu Indacanda'))
                + '<div class="nk-c"><span class="k">Pāli</span><div class="nk-l"><a href="%s" aria-label="%s · BJT">BJT</a>%s</div><small>%s</small></div></div>%s\n' % (kn, t('Tiểu Bộ', 'Khuddaka Nikāya'), kms[0], kms[1], kb)
                + '<ul class="kn8">%s</ul>\n' % books
                + '<details class="more"><summary>%s</summary><p%s>%s</p></details></div></section></div></section>' % (t('%s sách mới có Pāli' % self.word(len(rest)).capitalize(), '%s books in Pāli only' % self.word(len(rest)).capitalize()), self.pi(), pali_only))

    def card(self, key, href, title, subtitle, about, lines, find=''):
        color = {'vinaya': '--c-vin', 'sutta': '--c-sut', 'abhidhamma': '--c-abh'}.get(key, '--muted')
        head, tip = title, ''
        if href:
            head = '<a class="card-a" href="%s">%s</a>%s' % (href, title, icon('open', 'card-go'))
            find = '<a class="card-f" href="%s" data-spot="" data-scope="%s">%s%s</a>' % (href, key, icon('find'), find)
        else:
            button, tip = self.info('i-com', self.t('Giải thích: Chú giải', 'About: Aṭṭhakathā'), self.t('Kho chưa nạp Chú giải nên ô này chưa bấm được.', 'The commentaries are not in the library yet, so this box does not open anything.'))
            head += ' ' + button
        items = ''.join('<li class="c%d">%s%s</li>' % (state, '<span>%s:</span> ' % name if name else '', text) for state, name, text in lines)
        return '<div class="card" style="--c:var(%s)">%s<h3>%s</h3>%s<p class="pl"%s>%s</p><p>%s</p><ul class="cv">%s</ul>%s</div>' % (color, icon(key), head, tip, self.pi(), subtitle, about, items, find)

    def cards(self):
        t, d = self.t, self.data
        vietnamese, soon = t('Bản Việt', 'Vietnamese'), t('chưa nạp', 'not yet added')

        def full(key):
            return (2, 'BJT', t('đủ, %s', 'complete, %s') % self.texts(d['bjt'][key]))

        def ms(key):
            if key not in d['ms_pitakas']:
                return (0, 'Mahāsaṅgīti', soon)
            if key in ('vinaya', 'abhidhamma'):
                return (2, 'Mahāsaṅgīti', t('đủ, %s', 'complete, %s') % self.texts(d['ms_pitaka'][key]))
            names = [t(n[1], n[2].split()[0]) for n in NIKAYAS if n[2] in d['ms']] + [t('Tiểu Bộ', 'Khuddaka')] * ('Khuddaka Nikāya' in d['ms'])
            return (1, 'Mahāsaṅgīti', t(', '.join(names), ', '.join(names[:-1]) + ' and ' + names[-1]))
        info, body = self.info('i-cards', t('Giải thích: bốn ô này', 'About: these four boxes'),
                               t('Bấm tên một tạng để mở mục lục: Luật tạng mở mục lục bản Việt; Kinh tạng và Thắng pháp mở mục lục Pāli BJT, là bản đang có đủ bài. Bấm “Tìm trong…” thì con trỏ về ô tìm ở đầu trang và chỉ tìm trong tạng ấy. Chấm đặc là đã đủ, chấm nửa là có một phần, chấm rỗng là chưa có.',
                                 'Press a name to open its contents: the Vinaya opens the Vietnamese contents; the Sutta and the Abhidhamma open the Pāli contents of the BJT edition, which is complete. “Search the…” takes you to the search box at the top and searches that Piṭaka only. A full dot means complete, a half dot means in part, an empty dot means not here yet.'))
        grid = self.card('vinaya', self.vi_root + 'vinaya/index.html', t('Luật tạng', 'Vinaya Piṭaka'), t('Vinaya Piṭaka', 'Discipline'),
                         t('Giới luật của chư Tỳ khưu và Tỳ khưu ni: Suttavibhaṅga, Khandhaka, Parivāra.', 'The rules for monks and nuns: Suttavibhaṅga, Khandhaka, Parivāra.'),
                         [(2, vietnamese, t('đủ %s tập', 'all %s volumes') % self.word(len(VOLUMES))), full('vinaya'), ms('vinaya')], t('Tìm trong Luật tạng', 'Search the Vinaya'))
        grid += self.card('sutta', '../pali/bjt/index.html%s#sutta' % self.query, t('Kinh tạng', 'Sutta Piṭaka'), t('Sutta Piṭaka', 'Discourses'),
                          t('Năm bộ Nikāya: Trường Bộ, Trung Bộ, Tương Ưng Bộ, Tăng Chi Bộ và Tiểu Bộ.', 'The five Nikāyas: Dīgha, Majjhima, Saṃyutta, Aṅguttara and Khuddaka.'),
                          [(1, vietnamese, t('%s sách Tiểu Bộ; bốn bộ kia ở DhammaPāṭha', '%s Khuddaka books; the other four Nikāyas at DhammaPāṭha') % self.word(len(BOOKS))), full('sutta'), ms('sutta')], t('Tìm trong Kinh tạng', 'Search the Suttas'))
        grid += self.card('abhidhamma', '../pali/bjt/index.html%s#abhidhamma' % self.query, t('Thắng pháp', 'Abhidhamma Piṭaka'), t('Abhidhamma Piṭaka', 'Higher teaching'),
                          t('Bảy bộ: ', 'Seven books: ') + 'Dhammasaṅgaṇī, Vibhaṅga, Dhātukathā, Puggalapaññatti, Kathāvatthu, Yamaka, Paṭṭhāna.',
                          [(0, vietnamese, t('chưa có', 'none yet')), full('abhidhamma'), ms('abhidhamma')], t('Tìm trong Thắng pháp', 'Search the Abhidhamma'))
        grid += self.card('commentary', '', t('Chú giải', 'Aṭṭhakathā'), t('Aṭṭhakathā', 'Commentaries'),
                          t('Lời giải thích Kinh, Luật và Thắng pháp của các bậc cổ đức, đi kèm từng tạng.', 'Explanations of the Sutta, Vinaya and Abhidhamma by the ancient teachers, alongside each basket.'),
                          [(0, '', t('Chưa có trong kho', 'Not in the library yet'))])
        return ('<section class="sec"><div class="wrap"><h2 class="sec-h">%s %s</h2>%s<p>%s</p><div class="grid rv">%s</div></div></section>'
                % (t('Cách chia của Tam tạng', 'How the Canon is divided'), info, body, t('Ba tạng và phần Chú giải đi kèm.', 'The three baskets and the commentaries that accompany them.'), grid))


def build(lang, page, data):
    p = Page(lang, data)
    for name, block in (('door', p.door()), ('cards', p.cards())):
        page, n = re.subn(r'(<!-- home_build: %s -->\n).*?(\n<!-- /home_build: %s -->)' % (name, name), lambda m: m.group(1) + block + m.group(2), page, flags=re.S)
        if n != 1:
            raise SystemExit('%s/index.html: thiếu dấu home_build: %s' % (lang, name))
    return page


def main():
    data, stale = coverage(), []
    for lang in ('vi', 'en'):
        path = os.path.join(SITE, lang, 'index.html')
        with open(path, encoding='utf-8') as f:
            old = f.read()
        new = build(lang, old, data)
        if new == old:
            continue
        stale.append(lang)
        if '--check' not in sys.argv:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new)
    if '--check' in sys.argv and stale:
        raise SystemExit('Trang chủ chưa khớp cây thư mục (%s): chạy python3 tools/home_build.py' % ', '.join(stale))
    print('Trang chủ: %s' % ('đã ghi lại ' + ', '.join(stale) if stale else 'khớp'))


if __name__ == '__main__':
    main()
