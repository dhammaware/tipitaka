# Dựng trang học thuộc Pātimokkha trong site/patimokkha/: vi.html, en.html, rules.json và mã băm VERSION trong sw.js.
# Chạy: python3 tools/patimokkha_page.py (ghi lại), thêm --check để chỉ so. study.js, study.css, phần còn lại của sw.js viết tay.
import hashlib
import os
import re
import sys
from html import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patimokkha_data as data

SITE = os.path.join(data.ROOT, 'site')
OUT = os.path.join(SITE, 'patimokkha')
VERSION = re.compile(r"^const VERSION = '[0-9a-f]*';$", re.M)

TEXT = {
    'vi': {
        'title': 'Học thuộc Bhikkhu Pātimokkha', 'crumb': 'Học thuộc Pātimokkha', 'skip': 'Đến nội dung', 'home': 'Trang chủ', 'language': 'Ngôn ngữ', 'read': 'Cỡ chữ và phông',
        'skin': 'Giao diện', 'explain': 'Giải thích: ', 'privacy': 'Bảo mật & Bản quyền', 'icon': '', 'noscript': 'Trang học cần JavaScript. Xin bật JavaScript rồi mở lại trang.',
        'section': 'Chọn phần', 'rule': 'Chọn giới', 'mode': 'Cách học', 'modes': ['Đọc kỹ', 'Mồi chữ', 'Tụng kiểm', 'Luyện nối chữ'],
        'chain': 'Luyện nối chữ', 'chain_hint': 'Đọc phần đang sáng. Chạm vào một chữ để bắt đầu nối từ chữ ấy.', 'reps': ['5 lần', '10 lần'], 'back': 'Nấc trước', 'forward': 'Nấc kế',
        'tempo': 'Chạy theo nhịp', 'speeds': ['Chậm', 'Vừa', 'Nhanh'], 'progress': 'Tiến độ',
        'meaning': 'Nghĩa Việt', 'source': 'Đây là bản dịch của Tỳ khưu Indacanda (tamtangpaliviet.net).', 'vibhanga': 'Xem trọn phần phân tích (cần mạng)',
        'record': 'Tự ghi âm, nghe lại', 'slip': 'Vấp', 'view': 'Bộ chữ và cỡ chữ', 'scripts': ['La-tinh', 'Myanmar'], 'sizes': ['Nhỏ', 'Vừa', 'Lớn'],
        'save': 'Xuất, nhập tiến độ', 'save_state': 'Mang tiến độ sang máy khác bằng một tệp nhỏ.', 'export': 'Xuất ra tệp', 'import': 'Nhập từ tệp',
        'offline': 'Học khi không có mạng', 'retry': 'Tải tiếp', 'prev': 'Trước', 'next': 'Sau',
        'tips': {
            'progress': 'Số giới đã được đánh dấu thuộc trong trọn 227 giới.',
            'mode': 'Bốn cách học. Đọc kỹ: hiện đủ chữ. Mồi chữ: chỉ hiện phần đầu mỗi chữ. Tụng kiểm: che hết, chạm để mở từng dòng. Luyện nối chữ: học từng chữ rồi nối dần tới hết giới.',
            'chain': 'Học nối cuốn chiếu. Mỗi nấc đọc đủ 5 hoặc 10 lần, đọc xong một lần thì bấm nút, số lần đếm ngược tới 0 là sang nấc kế. Chữ mới trước, rồi nối từ đầu dòng tới chữ ấy. Xong một dòng thì gộp với các dòng trước. Hai nút mũi tên để lùi hoặc bỏ qua một nấc.',
            'tempo': 'Vệt sáng tự chạy theo nhịp: âm nặng (garu) hai phách, âm nhẹ (lahu) một phách. Dùng được ở mọi cách học; ở mức che, chữ hiện ra sau khi vệt sáng đi qua. Ở Luyện nối chữ, vệt sáng tự lặp đủ số lần rồi sang nấc kế.',
            'meaning': 'Nghĩa của giới đang học, giữ nguyên văn bản dịch, kèm lời chú nếu có.',
            'record': 'Ghi tiếng tụng của mình để nghe lại. Nút Vấp đánh dấu chỗ quên. Bản thu mất khi đóng trang hoặc sang giới khác.',
            'view': 'Đổi lời Pāli sang chữ Myanmar, hoặc đổi cỡ chữ. Lời Pāli theo bản Mahāsaṅgīti.',
            'save': 'Tệp xuất ra ghi những giới đã thuộc. Nhập tệp vào máy khác thì các giới đã thuộc ở hai máy được gộp lại.',
            'offline': 'Sau lần mở đầu, lời giới, nghĩa Việt và phông chữ được giữ trong máy.',
        },
    },
    'en': {
        'title': 'Memorise the Bhikkhu Pātimokkha', 'crumb': 'Memorise the Pātimokkha', 'skip': 'Skip to content', 'home': 'Home', 'language': 'Language', 'read': 'Text size and font',
        'skin': 'Appearance', 'explain': 'Explain: ', 'privacy': 'Privacy & Copyright', 'icon': '-en', 'noscript': 'This page needs JavaScript. Please turn it on and open the page again.',
        'section': 'Choose a section', 'rule': 'Choose a rule', 'mode': 'Way of studying', 'modes': ['Read', 'Prompt', 'Recite', 'Chain words'],
        'chain': 'Chain words', 'chain_hint': 'Read the highlighted part. Tap a word to start from there.', 'reps': ['5 times', '10 times'], 'back': 'Previous step', 'forward': 'Next step',
        'tempo': 'Follow the rhythm', 'speeds': ['Slow', 'Medium', 'Fast'], 'progress': 'Progress',
        'meaning': 'Vietnamese meaning', 'source': 'Vietnamese translation by Bhikkhu Indacanda (tamtangpaliviet.net).', 'vibhanga': 'Read the full analysis in Vietnamese (needs a connection)',
        'record': 'Record and listen back', 'slip': 'Slipped', 'view': 'Script and text size', 'scripts': ['Latin', 'Myanmar'], 'sizes': ['Small', 'Medium', 'Large'],
        'save': 'Export or import progress', 'save_state': 'Carry your progress to another device in a small file.', 'export': 'Export a file', 'import': 'Import a file',
        'offline': 'Study without a connection', 'retry': 'Continue saving', 'prev': 'Back', 'next': 'Next',
        'tips': {
            'progress': 'How many of the 227 rules you have marked as memorised.',
            'mode': 'Four ways to study. Read shows every word. Prompt shows only the start of each word. Recite covers everything; tap to open a line. Chain words builds the rule up word by word.',
            'chain': 'Learn by chaining. Read each step 5 or 10 times, pressing the button after each reading; the count runs down to 0 and the next step begins. First the new word, then everything from the start of the line up to it. When a line is done, it is joined to the lines before it. The arrows go back or skip a step.',
            'tempo': 'The highlight moves by itself: two beats for a heavy syllable (garu), one for a light syllable (lahu). It works in every mode; covered words appear once the highlight has passed. In Chain words it repeats each step the chosen number of times, then moves on.',
            'meaning': 'The meaning of this rule in Vietnamese, word for word as translated, with its notes.',
            'record': 'Record your own recitation and listen back. Slipped marks the places you forgot. The recording is lost when you close the page or change rule.',
            'view': 'Show the Pāli in Myanmar script, or change its size. The Pāli follows the Mahāsaṅgīti edition.',
            'save': 'The file lists the rules you have memorised. Importing it on another device merges both lists.',
            'offline': 'After the first visit, the rules, the Vietnamese meaning and the fonts stay on your device.',
        },
    },
}

ICONS = {
    'home': '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/>',
    'read': '<path d="M4 19 9 6l5 13M5.8 15h6.4M15 19l3-8 3 8M16 17h4"/>',
    'skin': '<path d="M12 3a9 9 0 1 0 0 18c1.2 0 1.8-.8 1.8-1.7 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-.9.8-1.7 1.8-1.7h2.1A4.3 4.3 0 0 0 21 11c0-4.4-4-8-9-8z"/><circle cx="7.5" cy="11" r="1"/><circle cx="10" cy="7" r="1"/><circle cx="14.5" cy="7" r="1"/>',
}


def icon(name):
    return '<svg viewBox="0 0 24 24" aria-hidden="true">%s</svg>' % ICONS[name]


def page(lang):
    t = {k: escape(v) if isinstance(v, str) else v for k, v in TEXT[lang].items()}

    def info(key):
        """Nút (i) và lời giải ẩn của nó; info-tip.js dùng chung sẽ hiện thành hộp nổi."""
        return ('<button class="ibtn" type="button" aria-expanded="false" aria-controls="i-%s" aria-label="%s%s">i</button><span class="itip" id="i-%s" hidden>%s</span>'
                % (key, t['explain'], t[key], key, escape(t['tips'][key])))

    def group(ident, label, names):
        buttons = ''.join('<button class="btn" type="button" aria-pressed="false">%s</button>' % escape(n) for n in names)
        return '<div class="pm-seg" id="%s" role="group" aria-label="%s">%s</div>' % (ident, label, buttons)

    def fold(key, body):
        return '<details><summary><span>%s</span>%s</summary><div class="pm-in">%s</div></details>' % (t[key], info(key), body)

    def language(code):
        return '<a href="%s.html" hreflang="%s" lang="%s"%s>%s</a>' % (code, code, code, ' aria-current="true"' if code == lang else '', code.upper())

    return '\n'.join([
        '<!DOCTYPE html>',
        '<html lang="%s">' % lang,
        '<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>%s · Tipiṭaka</title>' % t['title'],
        '<link rel="icon" href="/favicon.ico?v=1" sizes="32x32">',
        '<link rel="icon" href="/assets/favicon.svg?v=1" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon%s.png?v=1">' % t['icon'],
        '<meta name="robots" content="noindex, nofollow">',
        '<link rel="stylesheet" href="../assets/fonts.css"><link rel="stylesheet" href="../assets/tk.css"><link rel="stylesheet" href="study.css">',
        '<script>try{var s=localStorage.getItem("dw-skin");if(s&&s!=="auto")document.documentElement.setAttribute("data-skin",s)}catch(e){}</script>',
        '</head><body>',
        '<a class="skip" href="#main">%s</a>' % t['skip'],
        '<header class="top"><div class="wrap">',
        '<a class="btn" href="../%s/index.html" aria-label="%s" title="%s">%s</a>' % (lang, t['home'], t['home'], icon('home')),
        '<a class="brand" href="../%s/index.html" aria-label="Tipiṭaka"><img class="lg lg-l" src="../assets/logo.svg?v=3" alt="" width="164" height="40"><img class="lg lg-d" src="../assets/logo-dark.svg?v=3" alt="" width="164" height="40"><span class="lg-t">Tipiṭaka</span></a>' % lang,
        '<span class="crumb hide-s"><span aria-hidden="true">› </span>%s</span>' % t['crumb'],
        '<span class="sp"></span>',
        '<span class="langs" role="group" aria-label="%s">%s<i>|</i>%s</span>' % (t['language'], language('vi'), language('en')),
        '<button class="btn" id="read-btn" type="button" aria-expanded="false" aria-label="%s" title="%s">%s</button>' % (t['read'], t['read'], icon('read')),
        '<button class="btn" id="skin-btn" type="button" aria-expanded="false" aria-label="%s" title="%s">%s</button>' % (t['skin'], t['skin'], icon('skin')),
        '<div class="menu" id="read-menu" hidden></div><div class="menu" id="skin-menu" hidden></div>',
        '</div></header>',
        '<main id="main"><div class="pm">',
        '<h1>%s</h1>' % t['title'],
        '<p class="ui" id="loading" role="status"></p><noscript><p class="ui">%s</p></noscript>' % t['noscript'],
        '<div id="study" hidden>',
        '<div class="pm-progress ui"><span id="count"></span><i><s id="fill"></s></i>%s</div>' % info('progress'),
        '<div class="pm-pick"><select id="section" aria-label="%s"></select><select id="rule" aria-label="%s"></select></div>' % (t['section'], t['rule']),
        '<div class="pm-row">%s%s</div>' % (group('modes', t['mode'], t['modes']), info('mode')),
        '<article class="pm-card"><h2 id="rule-title" lang="pi"></h2><div id="text" lang="pi"></div><p class="pm-hint ui" id="hint"></p></article>',
        '<section class="pm-chain ui" id="chain" aria-label="%s" hidden><div class="pm-chain-head"><span id="chain-state" role="status"></span>%s%s</div><p>%s</p>'
        % (t['chain'], group('reps', t['chain'], t['reps']), info('chain'), t['chain_hint']),
        '<div class="pm-chain-keys"><button class="btn" id="chain-back" type="button" aria-label="%s" title="%s">‹</button><button class="btn" id="chain-tap" type="button"></button><button class="btn" id="chain-next" type="button" aria-label="%s" title="%s">›</button></div></section>'
        % (t['back'], t['back'], t['forward'], t['forward']),
        '<div class="pm-row"><button class="btn" id="play" type="button" aria-pressed="false">%s</button>%s%s</div>' % (t['tempo'], group('speeds', t['tempo'], t['speeds']), info('tempo')),
        fold('meaning', '<div id="meaning" lang="vi"></div><p class="pm-source">%s <a id="vibhanga" href="../vi/vinaya/index.html" target="_blank" rel="noopener">%s</a></p>' % (t['source'], t['vibhanga'])),
        fold('record', '<div class="pm-row"><button class="btn pm-record" id="record" type="button"></button><button class="btn" id="slip" type="button" disabled>%s</button></div><p class="pm-state ui" id="record-state" role="status"></p><audio id="audio" controls hidden></audio><div class="pm-marks" id="marks"></div>' % t['slip']),
        fold('view', '<div class="pm-row">%s</div><div class="pm-row">%s</div>' % (group('scripts', t['view'], t['scripts']), group('sizes', t['view'], t['sizes']))),
        fold('save', '<div class="pm-row"><button class="btn" id="export" type="button">%s</button><button class="btn" id="import" type="button">%s</button><input type="file" id="import-file" accept=".json,application/json" hidden></div><p class="pm-state ui" id="save-state" role="status">%s</p>' % (t['export'], t['import'], t['save_state'])),
        fold('offline', '<p class="pm-state ui" id="offline-state" role="status"></p><button class="btn" id="offline-retry" type="button" hidden>%s</button>' % t['retry']),
        '</div></div></main>',
        '<div class="pm-bar" id="bar" hidden><div><button class="btn" id="prev" type="button">%s</button><button class="btn" id="done" type="button" aria-pressed="false"></button><button class="btn" id="next" type="button">%s</button></div></div>' % (t['prev'], t['next']),
        '<footer class="foot"><nav aria-label="Footer"><a href="../%s/privacy.html">%s</a></nav>' % (lang, t['privacy']),
        '<p class="c">Copyright © 2026 Devamanussānaṃ.</p></footer>',
        '<script src="../assets/tk.js"></script><script src="../assets/pali-script.js"></script><script src="study.js"></script>',
        '</body></html>', ''])


def read(name):
    with open(os.path.join(OUT, name), encoding='utf-8') as f:
        return f.read()


def build():
    """Nội dung mới của mọi tệp do công cụ này ghi: {tên tệp: chữ}."""
    out = {lang + '.html': page(lang) for lang in TEXT}
    out['rules.json'] = data.dump(data.bundle(data.read_json(data.RULES)['rules']))
    worker = read('sw.js')
    assert len(VERSION.findall(worker)) == 1
    # Gồm cả chính sw.js (bỏ dòng VERSION), để sửa danh sách tệp thì bộ giữ trong máy cũng làm lại
    parts = [out[n] if n in out else read(n) for n in ('vi.html', 'en.html', 'study.css', 'study.js', 'rules.json')] + [VERSION.sub('', worker)]
    digest = hashlib.sha256('\0'.join(parts).encode('utf-8')).hexdigest()[:12]
    out['sw.js'] = VERSION.sub("const VERSION = '%s';" % digest, worker)
    return out


def main(argv):
    old = []
    for name, text in build().items():
        path = os.path.join(OUT, name)
        if os.path.exists(path) and read(name) == text:
            continue
        old.append(name)
        if '--check' not in argv:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
    if old and '--check' in argv:
        sys.exit('site/patimokkha đã cũ (%s): chạy python3 tools/patimokkha_page.py' % ', '.join(old))
    print('site/patimokkha:', 'đã ghi ' + ', '.join(old) if old else 'khớp nguồn')


if __name__ == '__main__':
    main(sys.argv[1:])
