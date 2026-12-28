# Dựng bộ biểu tượng "ba phiến lá bối buộc dây đỏ" (mẫu H2, phương án A, Sư chọn ngày 21/12/2026):
# favicon.svg, favicon.ico, apple-touch-icon.png, og-image.png. Chữ được đổi thành nét vẽ, không phụ thuộc phông của máy đọc.
# Chỉ chạy khi mẫu đổi: python3 tools/icons_build.py (cần fonttools, brotli, pillow, playwright và Chrome).
import io, math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
INK, PAPER, CREAM, LEAF, CORD, BRIGHT = '#2E1F16', '#F4EBD3', '#F4EBD3', '#D9BB85', '#9B2D1F', '#E8503A'
FONTS = [TTFont(os.path.join(SITE, 'assets/fonts/SourceSerif4-%s-600.woff2' % n)) for n in ('latin', 'latin-ext', 'vietnamese')]
# chữ Hán của cung dưới bản tiếng Hoa: phông cắt riêng đúng bảy chữ (Noto Serif TC 600, SIL OFL)
FONTS.append(TTFont(os.path.join(ROOT, 'tools/fonts/NotoSerifTC-seal-600.woff2')))

def glyph(ch):
    for f in FONTS:
        name = f.getBestCmap().get(ord(ch))
        if name:
            gs = f.getGlyphSet(); pen = SVGPathPen(gs); gs[name].draw(pen)
            return pen.getCommands(), gs[name].width, f['head'].unitsPerEm
    raise SystemExit('Phông thiếu chữ: %r' % ch)

def measure(text, size, gap):
    return sum(glyph(c)[1] * size / glyph(c)[2] for c in text) + gap * (len(text) - 1)

def arc_text(text, radius, size, gap, top, cx=200, cy=200):
    # đặt từng chữ dọc cung tròn; cung trên đọc xuôi theo chiều kim đồng hồ, cung dưới đọc ngược lại để chữ không lộn đầu
    total, x, out = measure(text, size, gap), 0.0, ''
    for c in text:
        d, adv, upm = glyph(c); s = size / upm; w = adv * s
        a = (x + w / 2 - total / 2) / radius
        ang = -math.pi / 2 + a if top else math.pi / 2 - a
        px, py = cx + radius * math.cos(ang), cy + radius * math.sin(ang)
        rot = math.degrees(ang) + (90 if top else -90)
        if d:
            out += '<path fill="%s" transform="translate(%.2f %.2f) rotate(%.2f) scale(%.5f %.5f) translate(%.1f 0)" d="%s"/>' % (INK, px, py, rot, s, -s, -adv / 2, d)
        x += w + gap
    return out

def path(d, fill='none', stroke='none', width=1, extra=''):
    return '<path d="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, fill, stroke, width, extra)

def circle(x, y, r, fill, stroke='none', width=1):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (x, y, r, fill, stroke, width)

def svg(body, box, px):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>' % (box, box, px, px, body)

def petal(x, y, angle, base, length, width, fill, stroke, sw):
    return ('<path d="M%s 0C%s %s %s %s %s 0C%s %s %s %s %s 0Z" fill="%s" stroke="%s" stroke-width="%s" transform="translate(%s %s) rotate(%s)"/>'
            % (base, base + (length - base) * .25, -width, base + (length - base) * .75, -width * .8, length,
               base + (length - base) * .75, width * .8, base + (length - base) * .25, width, base, fill, stroke, sw, x, y, angle))

# chữ cung dưới theo ngôn ngữ trang; cung trên giống nhau (Sư chốt 21/12/2026). Hậu tố tệp: '' là bản Việt, '-en' là bản Anh,
# '-zh' dùng chung cho Phồn thể và Giản thể (bảy chữ này hai lối viết giống nhau; Sư chốt 28/12/2026).
LOWER = {'': 'TÀNG KINH CÁC TRƯỞNG LÃO BỘ', '-en': 'THERAVĀDA PĀLI TIPIṬAKA', '-zh': '上座部巴利三藏'}

def seal(suffix=''):
    # dấu lớn, khung 400×400
    o = circle(200, 200, 196, PAPER, INK, 4)
    for i in range(96):
        o += ('<ellipse cx="200" cy="12.5" rx="7.6" ry="3.6" fill="%s" stroke="%s" stroke-width="1.1" transform="rotate(%s 200 200) rotate(32 200 12.5)"/>'
              % (LEAF, INK, i * 3.75))
    for r, w in ((179, 2.4), (174, .8), (130, 2.4), (125, .8)):
        o += circle(200, 200, r, 'none', INK, w)
    # chữ Hán cao hơn chữ La-tinh và ít chữ: hạ bán kính, giãn rộng hơn
    lower = (LOWER[suffix], 161, 24.0, 9.0, False) if suffix == '-zh' else (LOWER[suffix], 162, 21.0, 2.0, False)
    for text, radius, size, gap, top in (('VINAYA · SUTTA · ABHIDHAMMA', 142, 23.0, 2.4, True), lower):
        while measure(text, size, gap) > radius * math.radians(160):       # chừa chỗ cho hai chấm ở 3 và 9 giờ
            size -= .25; gap = max(1.0, gap - .05)
        o += arc_text(text, radius, size, gap, top)
    o += circle(50.5, 200, 4.5, INK) + circle(349.5, 200, 4.5, INK)
    for y in (141, 184, 227):
        o += path('M98 %dQ150 %d 200 %dQ250 %d 302 %dL306 %dQ250 %d 200 %dQ150 %d 94 %dZ' % (y, y+14, y+9, y+14, y, y+27, y+41, y+34, y+41, y+27), LEAF, INK, 2.6)
        o += path('M96 %s L95 %sQ150 %s 200 %sQ250 %s 305 %sL306 %s' % (y+27, y+29.5, y+43.5, y+36.5, y+43.5, y+29.5, y+27), INK, INK, 1)
        for dy in (8, 14, 20):
            for a, b in ((126, 180), (220, 274)):
                o += path('M%d %dQ%s %d %d %d' % (a, y+dy+5, (a+b)/2, y+dy+8, b, y+dy+5), stroke=INK, width=.7, extra='stroke-dasharray="7 3 2 3 11 3"')
        for x in (112, 288):
            o += circle(x, y+17, 4.4, INK)
    for dx in (-6, 6):
        d = 'M%s 154C%s 185 %s 225 %s 268' % (200+dx, 200+dx*1.5, 200+dx*.6, 200+dx)
        o += path(d, stroke=INK, width=11) + path(d, stroke=CORD, width=7)
    for d in ('M188 196Q200 214 214 206', 'M212 194Q200 214 186 208'):
        o += path(d, stroke=INK, width=12) + path(d, stroke=CORD, width=8)
    for d in ('M195 266Q188 290 176 304', 'M205 266Q214 290 222 306'):
        o += path(d, stroke=INK, width=8) + path(d, stroke=CORD, width=5)
    for k in (-1, 1):
        o += path('M%d 318C%d 326 %d 308 %d 296C%d 289 %d 303 %d 304C%d 304 %d 297 %d 298' % tuple(200 + k*v for v in (16, 34, 54, 72, 84, 88, 77, 71, 72, 77)), stroke=INK, width=2)
    for a, length, w in ((-160, 20, 4), (-20, 20, 4), (-130, 22, 6), (-50, 22, 6), (-90, 26, 7)):
        o += petal(200, 322, a, 3, length, w, PAPER, INK, 1.6)
    return o

def mark():
    # dấu nhỏ cho tab, lưới 16×16 (phương án A: nền nâu, dây đỏ sáng, viền kem)
    o = '<circle cx="8" cy="8" r="8" fill="%s"/><circle cx="8" cy="8" r="7.3" fill="%s"/>' % (CREAM, INK)
    for y in (4, 7, 10):
        o += '<path d="M2 %dH6V%dH2ZM10 %dH14V%dH10Z" fill="%s"/>' % (y, y+2, y, y+2, CREAM)
    return o + '<rect x="7" y="2" width="2" height="12" rx=".6" fill="%s"/>' % BRIGHT

def emblem():
    # dấu cho đầu trang: lõi của triện (ba phiến lá, dây đỏ) không có vòng chữ, nét đậm để đọc được ở 40px; khung 400×400
    o = circle(200, 200, 192, PAPER, INK, 16) + circle(200, 200, 166, 'none', INK, 5)
    for y in (106, 176, 246):
        o += path('M58 %dQ130 %d 200 %dQ270 %d 342 %dL346 %dQ270 %d 200 %dQ130 %d 54 %dZ' % (y, y+18, y+12, y+18, y, y+42, y+62, y+54, y+62, y+42), LEAF, INK, 9)
        o += circle(92, y+28, 9, INK) + circle(308, y+28, 9, INK)
    o += path('M200 82V322', stroke=INK, width=44) + path('M200 82V322', stroke=CORD, width=28)
    o += path('M162 186Q200 222 240 196M238 184Q200 222 160 204', stroke=INK, width=34) + path('M162 186Q200 222 240 196M238 184Q200 222 160 204', stroke=CORD, width=20)
    return o

def header_logo(color):
    # dấu kèm chữ Tipiṭaka, cao 40px như khung logo đầu trang
    width = int(math.ceil(49 + ink_width('Tipiṭaka', 28) + 2))
    body = '<g transform="scale(.1)">%s</g>%s' % (emblem(), block('Tipiṭaka', 28, color, 49, 29))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="40" viewBox="0 0 %d 40">%s</svg>' % (width, width, body)

def main(suffixes=()):
    # có nêu hậu tố (ví dụ: -zh) thì chỉ dựng ảnh của ngôn ngữ ấy, không đụng logo, favicon và ảnh khác
    out = os.path.join(SITE, 'assets')
    for name, color in () if suffixes else (('logo.svg', INK), ('logo-dark.svg', PAPER)):
        open(os.path.join(out, name), 'w', encoding='utf-8').write(header_logo(color))
    if not suffixes:
        open(os.path.join(out, 'logo-mark.svg'), 'w', encoding='utf-8').write(svg(emblem(), 400, 40))
        open(os.path.join(out, 'favicon.svg'), 'w', encoding='utf-8').write(svg(mark(), 16, 32))
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome'); page = browser.new_page()
        def shot(html, w, h, transparent=False):
            page.set_viewport_size({'width': w, 'height': h}); page.set_content('<body style="margin:0">' + html)
            return Image.open(io.BytesIO(page.screenshot(omit_background=transparent))).convert('RGBA')
        def small(px):
            page.set_content('<body style="margin:0">' + svg(mark(), 16, px))
            return Image.open(io.BytesIO(page.screenshot(omit_background=True, clip={'x': 0, 'y': 0, 'width': px, 'height': px}))).convert('RGBA')
        if not suffixes:
            imgs = [small(n) for n in (48, 32, 16)]
            imgs[0].save(os.path.join(SITE, 'favicon.ico'), sizes=[(48, 48), (32, 32), (16, 16)], append_images=imgs[1:])
        for suffix in suffixes or LOWER:
            mark_large = seal(suffix)
            open(os.path.join(out, 'seal%s.svg' % suffix), 'w', encoding='utf-8').write(svg(mark_large, 400, 400))
            shot('<div style="width:180px;height:180px;background:%s;display:grid;place-items:center">%s</div>' % (PAPER, svg(mark_large, 400, 172)), 180, 180) \
                .convert('RGB').save(os.path.join(SITE, 'apple-touch-icon%s.png' % suffix))
            og = ('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" style="display:block"><rect width="1200" height="630" fill="%s"/>'
                  '<rect x="44" y="44" width="1112" height="542" fill="none" stroke="%s" stroke-width="3"/><rect x="55" y="55" width="1090" height="520" fill="none" stroke="%s"/>'
                  '<g transform="translate(96 115)">%s</g>%s</svg>' % (PAPER, INK, INK, mark_large, block('Tipiṭaka', 132, INK, 562, 348)))
            shot(og, 1200, 630).convert('RGB').save(os.path.join(out, 'og-image%s.png' % suffix))
        browser.close()

def bounds(ch):
    for f in FONTS:
        name = f.getBestCmap().get(ord(ch))
        if name:
            gs = f.getGlyphSet(); pen = BoundsPen(gs); gs[name].draw(pen)
            return pen.bounds, f['head'].unitsPerEm

def ink_width(text, size):
    # bề rộng phần mực thật, không kể khoảng đệm hai đầu
    items = layout(text, size)
    (first, u1), (last, u2) = bounds(text[0]), bounds(text[-1])
    return items[-1][1] + last[2] * size / u2 - first[0] * size / u1

def block(text, size, color, left, baseline):
    first, upm = bounds(text[0])
    body = ''.join('<path transform="translate(%.1f 0) scale(%.5f %.5f)" d="%s"/>' % (x, s, -s, d) for d, x, s in layout(text, size) if d)
    return '<g fill="%s" transform="translate(%.1f %d)">%s</g>' % (color, left - first[0] * size / upm, baseline, body)

def layout(text, size):
    x, out = 0.0, []
    for c in text:
        d, adv, upm = glyph(c); s = size / upm
        out.append((d, x, s)); x += adv * s
    return out

if __name__ == '__main__': main(sys.argv[1:])
