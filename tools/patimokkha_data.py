# Dữ liệu học thuộc Bhikkhu Pātimokkha: 227 giới, lời Mahāsaṅgīti, nghĩa Việt của Tỳ khưu Indacanda, địa chỉ trong BJT.
# data/patimokkha/rules.json chỉ ghi địa chỉ và mã băm, không chép lời. bundle() ghép lời từ dữ liệu nguồn, không sửa chữ nào.
# Chạy: python3 -I tools/patimokkha_data.py --check      so mã băm với nguồn; nguồn đổi thì báo giới nào và dừng
#       python3 -I tools/patimokkha_data.py --rehash     ghi lại mã băm, chỉ dùng sau khi đã đọc lại các giới được báo
#       python3 -I tools/patimokkha_data.py --out TỆP    ghi gói dữ liệu cho trang học (không có lời BJT)
import functools, hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = 'data/patimokkha/rules.json'
MS = 'data/pali/ms/vinaya/pli-tv-bu-pm.json'
# Mã nhóm, tên nhóm, số giới, theo thứ tự tụng
SECTIONS = [('pj', 'Pārājika', 4), ('ss', 'Saṅghādisesa', 13), ('ay', 'Aniyata', 2), ('np', 'Nissaggiya Pācittiya', 30),
            ('pc', 'Pācittiya', 92), ('pd', 'Pāṭidesanīya', 4), ('sk', 'Sekhiya', 75), ('as', 'Adhikaraṇasamatha', 7)]
NOTE_REF = re.compile(r'\[(\d+)\]')


@functools.lru_cache(maxsize=None)
def read_json(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


def expected_ids():
    return [code + str(n) for code, _, count in SECTIONS for n in range(1, count + 1)]


def pali_lines(rule):
    text = read_json(MS)
    return [text['pli-tv-bu-pm:' + key].strip() for key in rule['ms']]


def vi_item(rule):
    return read_json('data/tamtangpaliviet/vinaya/%s.json' % rule['vi']['text_id'])


def vi_paragraphs(rule):
    units = {u['n']: u['vi'] for u in vi_item(rule)['units']}
    return [units[n] for n in rule['vi']['units']]


def vi_notes(rule):
    """Lời chú được nhắc bằng [n] trong các đoạn của giới."""
    refs = {int(n) for p in vi_paragraphs(rule) for n in NOTE_REF.findall(p)}
    notes = {f['n']: f['vi'] for f in vi_item(rule).get('footnotes', [])}
    return [[n, notes[n]] for n in sorted(refs)]


def bjt_texts(rule):
    pages = {p['pageNum']: p['entries'] for p in read_json('data/pali/bjt/%s.json' % rule['bjt']['file'])['pages']}
    return [pages[page][entry]['text'] for page, entry in rule['bjt']['entries']]


def digest(parts):
    return hashlib.sha256('\n'.join(parts).encode('utf-8')).hexdigest()[:16]


def hashes(rule):
    notes = ['%d %s' % (n, t) for n, t in vi_notes(rule)]
    return {'ms': digest(pali_lines(rule)), 'vi': digest(vi_paragraphs(rule) + notes), 'bjt': digest(bjt_texts(rule))}


def changed(rules):
    """Các giới có nguồn khác với lúc soát: [(mã giới, nguồn)]."""
    return [(r['id'], side) for r in rules for side, h in hashes(r).items() if r['sha256_16'][side] != h]


def bundle(rules):
    """Gói cho trang học. Lời BJT không vào gói: 93 giới chưa được mở trong data/bjt/PUBLISH.txt."""
    return {
        'sections': [{'code': c, 'name': name, 'count': n} for c, name, n in SECTIONS],
        'rules': [{'id': r['id'], 'title': r['title_pali'], 'pali': pali_lines(r), 'vi': vi_paragraphs(r), 'notes': vi_notes(r),
                   'vibhanga': '%s#k%d' % (r['vi']['text_id'], r['vi']['units'][0])} for r in rules],
    }


def dump(data):
    """Mỗi giới một dòng, để khi đổi thì thấy ngay giới nào."""
    head = {k: v for k, v in data.items() if k != 'rules'}
    rows = ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in data['rules'])
    return json.dumps(head, ensure_ascii=False, separators=(',', ':'))[:-1] + ',"rules":[\n' + rows + '\n]}\n'


def main(argv):
    data = read_json(RULES)
    if argv[:1] == ['--rehash']:
        for rule in data['rules']:
            rule['sha256_16'] = hashes(rule)
        with open(os.path.join(ROOT, RULES), 'w', encoding='utf-8') as f:
            f.write(dump(data))
        return 0
    diff = changed(data['rules'])
    if diff:
        print('Nguồn đã đổi, cần đọc lại trước khi chạy --rehash: ' + ', '.join('%s (%s)' % d for d in diff))
        return 1
    if argv[:1] == ['--out'] and len(argv) == 2:
        with open(argv[1], 'w', encoding='utf-8') as f:
            f.write(dump(bundle(data['rules'])))
    elif argv != ['--check']:
        print('Cách dùng: --check | --rehash | --out TỆP')
        return 2
    print('Đủ %d giới, nguồn khớp mã băm.' % len(data['rules']))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
