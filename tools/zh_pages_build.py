# Dựng trang các ngôn ngữ giao diện thêm (/zh-hant/, /zh-hans/, /th/...) từ trang tiếng Anh cùng tên, theo bảng dịch khoá bằng câu tiếng Anh.
# Cấu trúc trang lấy nguyên từ site/en/<trang>.html; chỉ chữ (nút, nhãn, thuộc tính aria-label, title, alt, placeholder, mô tả) đổi theo
# data/i18n/<mã>/memory.json. Danh sách ngôn ngữ đọc từ site/assets/i18n/languages.json: thêm ngôn ngữ chỉ cần một dòng ở đó và các tệp chữ.
# Câu chưa dịch thì tạm giữ tiếng Anh và chỉ nhắc (Sư chốt 29/12/2026), không chặn PR khác.
# Chạy: python3 tools/zh_pages_build.py (ghi lại), thêm --check để chỉ so; --missing in các câu chưa có bản dịch.
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
DATA = os.path.join(ROOT, 'data', 'i18n')
PAGES = ['index.html', 'privacy.html', 'councils.html']          # trang đã có bản tiếng Hoa; trang khác vẫn dẫn về bản tiếng Anh
with open(os.path.join(SITE, 'assets', 'i18n', 'languages.json'), encoding='utf-8') as _f:
    CONFIG = [l for l in json.load(_f)['languages'] if l['live']]
SOURCE = ('vi', 'en')                                  # trang viết tay hoặc dựng riêng; các ngôn ngữ còn lại dựng từ trang Anh
LANGS = {l['code']: l['hreflang'] for l in CONFIG if l['code'] not in SOURCE}  # mã thư mục -> thuộc tính lang
GROUP_LABELS = {l['code']: l['badge'] for l in CONFIG}
HREFLANGS = {l['code']: l['hreflang'] for l in CONFIG}
IMAGES = {l['code']: l.get('images', '-en') for l in CONFIG}  # hậu tố ảnh dấu và ảnh chia sẻ
# Bản máy dịch chưa có người bản ngữ rà: không cho máy tìm kiếm lập chỉ mục
MACHINE_TRANSLATED = ('th', 'si', 'my', 'km', 'lo')
ATTRS = ('aria-label', 'title', 'alt', 'placeholder', 'data-l')
NUM = re.compile(r'\d+(?:,\d{3})*')
SKIP_TAGS = ('script', 'style')


def load_memory(code):
    with open(os.path.join(DATA, code, 'memory.json'), encoding='utf-8') as f:
        m = json.load(f)
    return set(m['keep']), m['t']


def normalize(text):
    """Khoá tra: bỏ khoảng trắng thừa, số đổi thành {n} (số giữ nguyên thứ tự khi thay lại)."""
    text = re.sub(r'\s+', ' ', html.unescape(text)).strip()
    return NUM.sub('{n}', text), NUM.findall(text)


def has_words(text):
    return re.search(r'[A-Za-zĀ-ſḌ-ỹ]', text) is not None


class Translator:
    def __init__(self, code):
        self.keep, self.t = load_memory(code)
        self.missing = []

    def tr(self, raw):
        """Trả về bản dịch của một đoạn chữ (đã giữ khoảng trắng đầu cuối), hoặc nguyên văn nếu thuộc danh sách giữ nguyên."""
        key, nums = normalize(raw)
        if not has_words(key) or key in self.keep:
            return raw
        if key not in self.t:
            self.missing.append(key)
            return raw
        out = self.t[key]
        for i, n in enumerate(nums, 1):          # {n1}, {n2}... khi thứ tự số trong bản dịch khác bản Anh
            out = out.replace('{n%d}' % i, n)
        for n in nums:
            out = out.replace('{n}', n, 1)
        lead, trail = raw[:len(raw) - len(raw.lstrip())], raw[len(raw.rstrip()):]
        return lead + html.escape(out, quote=False) + trail


def translate_page(src, tr, code, name):
    parts, skip, out = re.split(r'(<[^>]+>)', src), None, []
    for p in parts:
        if p.startswith('<'):
            m = re.match(r'</?([a-zA-Z0-9]+)', p)
            tag, closing = (m.group(1).lower(), p.startswith('</')) if m else ('', False)
            if tag in SKIP_TAGS:
                skip = None if closing else tag
            for a in ATTRS:
                p = re.sub(r'(\s%s=")([^"]*)(")' % a, lambda mm: mm.group(1) + html.escape(tr.tr(html.unescape(mm.group(2))), quote=True).replace('&amp;amp;', '&amp;') + mm.group(3), p)
            if tag == 'meta' and re.search(r'name="description"|property="og:(title|description)"', p):
                p = re.sub(r'(\scontent=")([^"]*)(")', lambda mm: mm.group(1) + html.escape(tr.tr(html.unescape(mm.group(2))), quote=True) + mm.group(3), p)
            out.append(p)
        else:
            out.append(p if skip else tr.tr(p))
    return ''.join(out)


def lang_group(current, page):
    """Nhóm liên kết ngôn ngữ (dự phòng khi tắt JavaScript, và là nguồn địa chỉ cho nút xổ xuống của tk.js)."""
    links = ['<a href="../%s/%s" hreflang="%s" lang="%s"%s>%s</a>' % (c, page, h, h, ' aria-current="true"' if c == current else ' ', GROUP_LABELS[c]) for c, h in HREFLANGS.items()]
    links = [l.replace(' >', '>') for l in links]
    return '<span class="langs" role="group" aria-label="Language">%s</span>' % '<i>|</i>'.join(links)


def set_group(page_html, current, page):
    new, n = re.subn(r'<span class="langs".*?</span>', lambda m: lang_group(current, page), page_html, count=1, flags=re.S)
    if n != 1:
        raise SystemExit('%s: không thấy nhóm liên kết ngôn ngữ' % page)
    return new


def retarget_links(page_html, code):
    """Liên kết sang trang tiếng Anh cùng tên đổi sang bản tiếng Hoa khi trang ấy đã có."""
    page_html = re.sub(r'href="\.\./en/(%s)"' % '|'.join(re.escape(p) for p in PAGES), lambda m: 'href="../%s/%s"' % (code, m.group(1)), page_html)
    # ảnh dấu và ảnh chia sẻ theo ngôn ngữ (icons_build.py); ngôn ngữ chưa có ảnh riêng dùng ảnh bản Pāli La-tinh của trang Anh
    page_html = re.sub(r'((?:seal|apple-touch-icon|og-image))-en(\.(?:svg|png))', lambda m: m.group(1) + IMAGES[code] + m.group(2), page_html)
    # trang đọc Pāli nhận ?lang=<mã> (pali.js)
    return re.sub(r'(href="[^"]*/pali/[^"]*?)\?lang=en', lambda m: m.group(1) + '?lang=' + code, page_html)


def build_one(code, page, memory_note):
    with open(os.path.join(SITE, 'en', page), encoding='utf-8') as f:
        src = f.read()
    tr = Translator(code)
    # nhóm ngôn ngữ để trống khi dịch rồi mới ghi lại: ký hiệu (TH, SI...) không phải câu cần dịch
    src = re.sub(r'(<span class="langs"[^>]*>).*?</span>', r'\1</span>', src, count=1, flags=re.S)
    out = set_group(translate_page(retarget_links(src, code), tr, code, page), code, page)
    out = out.replace('<html lang="en">', '<html lang="%s">' % LANGS[code], 1)
    if code in MACHINE_TRANSLATED:
        out = out.replace('content="index, follow"', 'content="noindex, nofollow"', 1)
    if page == 'index.html':
        # Ghi rõ trang này chỉ dịch giao diện; lời kinh vẫn là Pāli và tiếng Việt
        note = '<p class="lead">%s</p>' % html.escape(tr.t.get('__lang_note__', ''), quote=False)
        out, n = re.subn(r'(<p class="lead">.*?</p>)', lambda m: m.group(1) + note, out, count=1, flags=re.S)
        if n != 1 or not tr.t.get('__lang_note__'):
            raise SystemExit('%s/%s: thiếu chỗ chèn hoặc thiếu câu __lang_note__' % (code, page))
    if page == 'privacy.html' and tr.t.get('__mt_note__'):
        # Bản máy dịch: ghi rõ bản tiếng Anh làm chuẩn, kèm liên kết tới bản ấy (chèn sau khi đã đổi liên kết)
        note = '<p class="mt-note"><a href="../en/privacy.html" hreflang="en">%s</a></p>' % html.escape(tr.t['__mt_note__'], quote=False)
        out, n = re.subn(r'</h1>', lambda m: m.group(0) + note, out, count=1)
        if n != 1:
            raise SystemExit('%s/%s: không thấy chỗ chèn câu __mt_note__' % (code, page))
    return out, tr.missing


def main():
    check, show_missing = '--check' in sys.argv, '--missing' in sys.argv
    stale, missing_all = [], {}
    for code in LANGS:
        if not os.path.exists(os.path.join(DATA, code, 'memory.json')):
            continue
        for page in PAGES:
            out, missing = build_one(code, page, None)
            if missing:
                missing_all.setdefault(code, {})[page] = sorted(set(missing))
            path = os.path.join(SITE, code, page)
            old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
            if old != out:
                stale.append('%s/%s' % (code, page))
                if not check:
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(out)
    # nhóm liên kết ngôn ngữ của trang Việt, Anh luôn cập nhật theo danh sách trang có bản tiếng Hoa
    for lang in ('vi', 'en'):
        for page in PAGES:
            path = os.path.join(SITE, lang, page)
            old = open(path, encoding='utf-8').read()
            new = set_group(old, lang, page)
            if new != old:
                stale.append('%s/%s' % (lang, page))
                if not check:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(new)
    # ::warning:: hiện thành lời nhắc trên GitHub Actions, không làm lượt kiểm hỏng
    for code, pages in missing_all.items():
        for page, keys in pages.items():
            print('::warning::%s/%s: %d câu chưa dịch, đang hiện tiếng Anh' % (code, page, len(keys)))
            if show_missing:
                for k in keys:
                    print('  ', json.dumps(k, ensure_ascii=False))
    if check and stale:
        print('::warning::Trang dịch chưa khớp trang Anh (%s): chạy python3 tools/zh_pages_build.py' % ', '.join(stale))
    print('Trang dịch: %s' % (('chưa khớp ' if check else 'đã ghi lại ') + ', '.join(stale) if stale else 'khớp'))


if __name__ == '__main__':
    main()
