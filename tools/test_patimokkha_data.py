# Kiểm dữ liệu học thuộc Pātimokkha: đủ 227 giới, đúng thứ tự, lời không bị sửa, ba nguồn chỉ cùng một giới.
import difflib, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patimokkha_data as P

rules = P.read_json(P.RULES)['rules']
by_id = {r['id']: r for r in rules}

# Đủ giới, đúng thứ tự tụng
assert [r['id'] for r in rules] == P.expected_ids() and len(rules) == 227

# Nguồn chưa đổi từ lúc soát
assert not P.changed(rules), P.changed(rules)

# Mọi đoạn Mahāsaṅgīti từ giới đầu tới giới cuối hoặc thuộc đúng một giới, hoặc là tựa, câu dẫn, câu kết của phần
source = P.read_json(P.MS)
used = [k for r in rules for k in r['ms']]
assert len(used) == len(set(used))
keys = [k.split(':')[1] for k in source]
assert [k for k in keys if k in set(used)] == used, 'sai thứ tự'
body = keys[keys.index(used[0]):keys.index(used[-1]) + 1]
closing = {13, 28, 32, 64, 158, 164, 244}   # mục hỏi thanh tịnh cuối mỗi phần
opening = {14, 29, 33, 65, 159, 165, 245}   # câu dẫn đầu mỗi phần
for k in body:
    text, section = source['pli-tv-bu-pm:' + k].strip(), int(k.split('.')[0])
    if k in used or not text or k.split('.')[1] == '0' or section in closing | opening:
        continue
    assert re.search(r'vaggo \w+\.?$', text), 'bỏ sót đoạn %s: %s' % (k, text)
for r in rules:
    assert not re.search(r'Chapter|vaggo |Uddiṭṭhā kho|uddesaṃ āgacchanti', ' '.join(P.pali_lines(r))), r['id']

# Số thứ tự trong tựa của nguồn khớp mã giới
names = {code: name for code, name, _ in P.SECTIONS}
headed = 0
for r in rules:
    code, n, section = r['id'][:2], int(r['id'][2:]), r['ms'][-1].split('.')[0]
    heads = [v.strip() for k, v in source.items() if re.fullmatch(r'pli-tv-bu-pm:%s\.0(\.\d+)?' % section, k) and not v.startswith('Chapter')]
    if heads:
        assert re.match(r'%s %d\b' % (names[code], n), heads[-1]), (r['id'], heads)
        headed += 1
assert headed >= 225, headed   # hai giới có tựa đứng ở mục riêng ngay trước

# Đoạn BJT của giới nằm trong đúng hàng của bảng ghép BJT với bản Việt
for r in rules:
    align = P.read_json('data/bjt/align/%s.json' % r['vi']['text_id'])
    blocks = P.read_json(align['bjt'])['blocks']
    cells = [c for n in r['vi']['units'] for c in align['rows'].get('k%d' % n, [])]
    found = {(blocks[c[0]]['source_pos']['page'], blocks[c[0]]['source_pos']['entry']) for c in cells}
    assert {tuple(e) for e in r['bjt']['entries']} <= found, r['id']

# Lời BJT ở địa chỉ ấy giống giới này, và giống hơn giới đứng trước, đứng sau (bắt lệch một giới trong các cặp gần giống)
def letters(parts):
    return re.sub(r'[^a-zāīūṅñṭḍṇḷṃ]', '', ''.join(parts).lower())


def likeness(bjt, rule):
    return difflib.SequenceMatcher(None, bjt, letters(P.pali_lines(rule)), autojunk=False).ratio()


plain = [r for r in rules if not r['id'].startswith('as')]   # bảy pháp dàn xếp nằm chung một đoạn BJT
for i, r in enumerate(plain):
    bjt = letters(P.bjt_texts(r))
    own = likeness(bjt, r)
    assert own >= 0.85, (r['id'], own)
    assert all(own > likeness(bjt, other) for other in plain[max(0, i - 1):i] + plain[i + 1:i + 2]), r['id']

# Gói cho trang học: chữ trùng nguồn, đủ lời chú, không có chữ hay địa chỉ BJT
pack = json.loads(P.dump(P.bundle(rules)))
assert [r['id'] for r in pack['rules']] == P.expected_ids() and sum(s['count'] for s in pack['sections']) == 227
for row, r in zip(pack['rules'], rules):
    assert [source['pli-tv-bu-pm:' + k].strip() for k in r['ms']] == row['pali']
    units = {u['n']: u['vi'] for u in P.vi_item(r)['units']}
    assert [units[n] for n in r['vi']['units']] == row['vi'] and all(row['vi'])
    assert set(row) == {'id', 'title', 'pali', 'vi', 'notes', 'vibhanga'}

# Phép so mã băm phải bắt được nguồn đổi
broken = json.loads(json.dumps(by_id['pc1']))
broken['sha256_16']['ms'] = '0' * 16
assert P.changed([broken]) == [('pc1', 'ms')]
print('Đạt: 227 giới, %d đoạn Pāli, gói %d KB' % (len(used), len(P.dump(P.bundle(rules)).encode()) // 1024))
