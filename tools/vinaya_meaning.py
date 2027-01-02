# Dựng kho điều học cho "Tìm theo ý nghĩa": site/assets/vinaya-meaning.json.
# Chỉ lấy câu điều học đã có trên trang Phân Tích Giới (site/vi/vinaya), không sửa chữ.
# Chạy: python3 -I tools/vinaya_meaning.py          ghi lại tệp
#       python3 -I tools/vinaya_meaning.py --check  so tệp với trang, và kiểm mã điều trong kho câu hỏi
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = 'site/assets/vinaya-meaning.json'
QUESTIONS = 'site/assets/vinaya-questions.json'
# Những điều có câu điều học trải trên nhiều đoạn, hoặc không mở ngoặc kép ở đầu, hoặc đức Thế Tôn quy định nhiều lần (lấy lần cuối): ghi rõ đoạn đầu và cuối.
SPANS = {'bu-vb-2-1': ('k74', 'k74'), 'bu-vb-5-2-4': ('k13', 'k13'), 'bu-vb-3-6': ('k21', 'k21'), 'bu-vb-3-13': ('k19', 'k21'), 'bu-vb-5-1-10': ('k7', 'k8'), 'bi-vb-2-10': ('k6', 'k7')}
ROW = re.compile(r'<div class="rw[^"]*" id="([^"]+)">.*?<div class="vn" lang="vi">(.*?)</div></div>', re.S)


def read(path, root=ROOT):
    with open(os.path.join(root, path), encoding='utf-8') as f:
        return f.read()


def rows(name, root):
    page = read('site/vi/vinaya/%s.html' % name, root)
    return [(k, ' '.join(html.unescape(re.sub(r'<sup.*?</sup>|<[^>]+>', '', x)).split())) for k, x in ROW.findall(page)]


def statement(name, start_id, root):
    """Trả (mã đoạn, câu điều học): lời trong ngoặc kép cuối cùng trước phần phân tích từ."""
    found = rows(name, root)
    ids = [k for k, _ in found]
    if name in SPANS:
        first, last = (ids.index(k) for k in SPANS[name])
        return ids[first], ' '.join(x for _, x in found[first:last + 1])
    result = None
    for k, x in found[ids.index(start_id) if start_id in ids else 0:]:
        if result and re.match(r'^[\d.\s“‘"]*Vị( tỳ khưu)?( ni)? nào[’”"]*\s*:', x):
            break
        if x[:1] in '“‘"' and not re.match(r'^[“‘"\s]*(Xin|Bạch|Thưa)', x) and re.search(r'phạm|saṅghādisesa|aniyata|pācittiya|pārājika|nên được thực hành', x):
            result = (k, x)
    return result


def build(root=ROOT):
    tree = json.loads(read('site/assets/tree.json', root))
    rules = []

    def walk(nodes, book):
        for n in nodes:
            code = n.get('a', '')
            if re.match(r'^(pj|ss|ay|np|pc|pd|sk)\d', code):
                name = n.get('p') or n.get('i')
                row, text = statement(name, n.get('s'), root)
                text = re.sub(r'^\d+\. (?=“)', '', re.sub(r'\[\d+\]', '', text)).strip('“”‘’" ')
                rules.append({'code': ('bi-' if 'Ni' in book else 'bu-') + code, 'file': name, 'row': row, 't': text})
            walk(n.get('c', []), book or n['t'])

    vinaya = next(x for x in tree if x.get('k') == 'vinaya')
    for book in vinaya['c']:
        walk(book.get('c', []), book['t'])
    return json.dumps({'rules': rules}, ensure_ascii=False, separators=(',', ':')) + '\n'


def earlier_versions(rules_text, root=ROOT):
    """Những điều mà sau câu đã chọn vẫn còn một lần quy định nữa, tức là chưa lấy lần cuối."""
    out = []
    for r in json.loads(rules_text)['rules']:
        found = rows(r['file'], root)
        after = [x for _, x in found[[k for k, _ in found].index(r['row']) + 1:]]
        # dòng "[Sự quy định ...]" của chính câu đã chọn đứng ngay sau nó; thêm một dòng nữa là còn lần sau
        if sum(x.startswith('[Sự quy định') for x in after) > 1:
            out.append(r['code'])
    return out


def unknown_codes(rules_text, questions_text):
    known = {r['code'] for r in json.loads(rules_text)['rules']}
    return sorted({c for q in json.loads(questions_text)['questions'] for c in q['rules'] if c not in known})


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        bad = [] if os.path.exists(os.path.join(ROOT, OUT)) and read(OUT) == text else ['%s không khớp trang Luật; chạy lại tools/vinaya_meaning.py' % OUT]
        bad += ['kho câu hỏi có mã điều lạ: %s' % c for c in unknown_codes(text, read(QUESTIONS))]
        bad += ['chưa lấy lần quy định cuối: %s' % c for c in earlier_versions(text)]
        print('LỖI:\n- ' + '\n- '.join(bad) if bad else 'ĐẠT')
        sys.exit(1 if bad else 0)
    with open(os.path.join(ROOT, OUT), 'w', encoding='utf-8') as f:
        f.write(text)
    print('%d mục điều học, %d byte' % (len(json.loads(text)['rules']), len(text.encode())))
