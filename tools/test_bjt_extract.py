# Kiểm bjt_extract: (1) khối có chữ trùng content_hash vẫn là khối riêng, nhận dạng bằng source_pos + para_no;
# (2) mã chú thích không trùng giữa các trang; (3) dấu lạc được ghi bất thường; (4) bốn bài mẫu P1 dựng lại giống hệt tệp đã lưu.
import json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_extract as X
ok = True


def check(n, c):
    global ok
    if not c:
        ok = False
        print('LỖI:', n)


def entry(text, typ='paragraph'):
    return {'type': typ, 'level': None, 'text': text}


# (1) tệp giả có hai đoạn y hệt nhau (công thức lặp) ở hai trang, mỗi trang một chú thích.
rep = '1. තෙන සමයෙන {1} බුද්ධො.'
doc = {'pages': [
    {'pageNum': 2, 'pali': {'entries': [entry(rep), entry(rep), entry('2. බුද්ධො.')], 'footnotes': [{'text': '1. භගවා'}]}},
    {'pageNum': 4, 'pali': {'entries': [entry(rep)], 'footnotes': [{'text': '1. භගවා'}]}},
]}
with tempfile.TemporaryDirectory() as td:
    X.SRC = td
    json.dump(doc, open(os.path.join(td, 'fake.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    obj, an = X.build('fake', {'file': 'fake', 'start': (0, 0), 'end': (10 ** 9, 0)}, 'c' * 40)
b = obj['blocks']
check('4 khối', len(b) == 4)
check('hash trùng nhưng khối riêng', b[0]['content_hash'] == b[1]['content_hash'] == b[3]['content_hash'] and len({(x['source_pos']['page'], x['source_pos']['entry']) for x in b}) == 4)
check('source_pos khác nhau', [(x['source_pos']['page'], x['source_pos']['entry']) for x in b] == [(2, 0), (2, 1), (2, 2), (4, 0)])
check('para_no đúng', [x['para_no'] for x in b] == [1, 1, 2, 1])
check('mã chú thích không trùng giữa trang', [f['id'] for f in obj['footnotes']] == ['p2-1', 'p4-1'])
check('con trỏ nối đúng chú thích cùng trang', b[0]['note_refs'][0]['ref'] == 'p2-1' and b[3]['note_refs'][0]['ref'] == 'p4-1')
check('không bất thường', an == [])

# (3) dấu lạc.
an2 = []
X.process_text('ච”ාති', an2, 'p1/0')
check('dấu lạc được ghi', len(an2) == 1 and 'lạc' in an2[0][1])

# (3b) dấu trình bày $$ quanh tên tụng phẩm: bỏ ở cả hai bản chữ, không thành con trỏ chú thích; không thành cặp thì báo.
an3 = []
native, latin, refs, bold, _ = X.process_text('$$සුදින්නභාණවාරො$$', an3, 'p1/0')
check('bỏ dấu $$', (native, latin, refs, bold, an3) == ('සුදින්නභාණවාරො', 'sudinnabhāṇavāro', [], [], []))
for bad in ('$$සුදින්න', 'සුදින්න $$භාණවාරො$$'):
    an4 = []
    X.process_text(bad, an4, 'p1/0')
    check('dấu $$ lạ phải báo: ' + bad, len(an4) == 1 and '$$' in an4[0][1])

# (3c) vạch ngăn <hr/> đứng riêng một mục: bỏ cả mục, các mục khác giữ nguyên vị trí nguồn; thẻ lẫn trong chữ thì báo.
def with_rule(text):
    entries = [{'type': 'paragraph', 'text': t} for t in ('සුදින්න', text, 'භාණවාරො')]
    load, X.load_raw = X.load_raw, lambda name: ({'pages': [{'pageNum': 1, 'pali': {'entries': entries}}]}, '0' * 64)
    try:
        return X.build('fake', {'file': 'fake', 'start': (0, 0), 'end': (10 ** 9, 0)}, 'c' * 40)
    finally:
        X.load_raw = load
for rule in ('<hr/>', '------------'):
    o, an5 = with_rule(rule)
    check('bỏ vạch ngăn ' + rule, [(x['source_pos']['entry'], x['latin']) for x in o['blocks']] == [(0, 'sudinna'), (2, 'bhāṇavāro')] and an5 == [])
for bad in ('සුදින්න<hr/>', '<hr>', '<br/>', '------'):
    o, an6 = with_rule(bad)
    check('thẻ lạ phải báo: ' + bad, len(o['blocks']) == 3 and len(an6) > 0)

# (4) bốn bài mẫu P1 dựng lại giống hệt tệp đã lưu (cần data/bjt/source/ nguyên bản).
X.SRC = os.path.join(X.ROOT, 'data', 'bjt', 'source')
man = json.load(open(os.path.join(X.SRC, 'MANIFEST.json'), encoding='utf-8'))
for tid, spec in X.SAMPLES.items():
    o, _ = X.build(tid, spec, man['source_commit'])
    saved = json.load(open(os.path.join(X.ROOT, 'data', 'bjt', 'sample', tid + '.bjt.json'), encoding='utf-8'))
    check('mẫu ' + tid + ' giống tệp đã lưu', o == saved)

# (5) toàn tệp thật: mọi (trang, mục) là duy nhất dù hash trùng.
for name in sorted(man['files']):
    o, _ = X.build(name, {'file': name, 'start': (0, 0), 'end': (10 ** 9, 0)}, man['source_commit'])
    pos = [(x['source_pos']['page'], x['source_pos']['entry']) for x in o['blocks']]
    check(name + ' source_pos duy nhất', len(set(pos)) == len(pos))
    check(name + ' không còn vạch ngăn', not any('<' in x['native'] + x['latin'] for x in o['blocks'] + o['footnotes']))
    check(name + ' không còn dấu $$', not any('$' in x['native'] + x['latin'] for x in o['blocks'] + o['footnotes']))
# (6) tệp nguồn giữ nguyên: dấu $$ vẫn còn ở trang 28, mục 4 của vp-prj, và chỉ có ở đó.
raw = [(name, p['pageNum'], i) for name in sorted(man['files']) for p in X.load_raw(name)[0]['pages']
       for i, e in enumerate(p['pali']['entries']) if '$' in e['text']]
check('tệp nguồn còn nguyên dấu $$', raw == [('vp-prj', 28, 4)])
# (7) tệp nguồn cũng còn nguyên hai vạch ngăn, và chỉ có ở hai mục ấy.
raw = [(name, p['pageNum'], i) for name in sorted(man['files']) for p in X.load_raw(name)[0]['pages']
       for i, e in enumerate(p['pali']['entries']) if '<' in e['text']]
check('tệp nguồn còn nguyên vạch ngăn', raw == [('vp-prj-2-3', 204, 9), ('vp-prj-2-3', 224, 6)])
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
