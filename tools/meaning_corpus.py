# Dựng kho câu kệ Pháp Cú cho nút "Tìm theo ý nghĩa": site/assets/dhp-meaning.json.
# Chỉ lấy chữ đã có trong chỉ mục tìm kiếm của trang (nguyên văn), không mở data/.
# Chạy: python3 -I tools/meaning_corpus.py          ghi lại tệp
#       python3 -I tools/meaning_corpus.py --check  so tệp với chỉ mục
import glob, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = 'site/assets/dhp-meaning.json'


def read(path, root=ROOT):
    with open(os.path.join(root, path), encoding='utf-8') as f:
        return f.read()


def build(root=ROOT):
    vi = json.loads(read('site/vi/sutta/search.json', root))['texts']
    pali = {}
    for path in glob.glob(os.path.join(root, 'site/pali/bjt/search/kn*.json')):
        with open(path, encoding='utf-8') as f:
            pali.update(json.load(f).get('texts', {}))
    verses = {}
    for chapter in range(1, 27):
        title = re.search(r'<h1[^>]*>(.*?)</h1>', read('site/vi/sutta/kn-dhp-%d.html' % chapter, root), re.S).group(1)
        title = html.unescape(re.sub(r'<[^>]+>', '', title)).strip()
        for k, layer, text in vi['kn-dhp-%d' % chapter]:
            if 0 < k < 9000:                      # hàng 9000 trở lên là lời đảnh lễ, tựa
                verses[k] = {'n': k, 'c': chapter, 'title': title, 'vi': {'k': k, 't': text}}
        for k, layer, text in pali['bjt/kn-dhp-%d' % chapter]:
            m = re.match(r'\d+\.\s*\((\d+)\)', text)   # "1.(21) …": số trong ngoặc là số kệ của cả bộ
            if m:
                verses.setdefault(int(m.group(1)), {'n': int(m.group(1)), 'c': chapter, 'title': title})['pi'] = {'k': k, 't': text}
    return json.dumps({'verses': [verses[n] for n in sorted(verses)]}, ensure_ascii=False, separators=(',', ':')) + '\n'


if __name__ == '__main__':
    text = build()
    if '--check' in sys.argv:
        ok = os.path.exists(os.path.join(ROOT, OUT)) and read(OUT) == text
        print('ĐẠT' if ok else 'LỖI: %s không khớp chỉ mục; chạy lại tools/meaning_corpus.py' % OUT)
        sys.exit(0 if ok else 1)
    with open(os.path.join(ROOT, OUT), 'w', encoding='utf-8') as f:
        f.write(text)
    verses = json.loads(text)['verses']
    print('%d kệ, %d có Việt, %d có Pāli, %d byte' % (len(verses), sum('vi' in v for v in verses), sum('pi' in v for v in verses), len(text.encode())))
