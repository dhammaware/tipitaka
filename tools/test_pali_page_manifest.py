# Kiểm tệp kê trang /pali/ không cần kho nguồn: địa chỉ không trùng, mỗi bài đúng một chỗ, thứ tự khớp, chia trang đúng quy tắc.
import collections
import hashlib
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_page_manifest as P

ok = True


def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)


# Địa chỉ đã chốt: đổi dòng nào trong danh sách trang là đổi địa chỉ, phải có người quyết rồi mới sửa mã ở đây.
FROZEN = {'bjt': '8edec7428d3c5a1edeac5732f21e5143a5cc6b5fe94b052adf4d42305288fc71', 'ms': '8c39a76a32a28c8a68e2935dad7aababa080dae2d2925bfbb7526caf37246f27'}
EXPECT = {'bjt': (8355, 1576), 'ms': (8448, 1721)}
total = 0
for ed in ('bjt', 'ms'):
    pages = P.load(P.path_of('pages', ed))['pages']
    units = P.load(P.path_of('units', ed))
    total += len(pages)
    ids = [p['id'] for p in pages]
    check(ed + ' số bài và số trang', (len(units['units']), len(pages)) == EXPECT[ed])
    check(ed + ' địa chỉ trang đã chốt', hashlib.sha256(json.dumps(pages, sort_keys=True).encode()).hexdigest() == FROZEN[ed])
    check(ed + ' mã trang không trùng', len(set(ids)) == len(ids))
    check(ed + ' mã trang không trùng khi bỏ hoa thường', len({i.lower() for i in ids}) == len(ids))
    check(ed + ' mã trang dùng được làm địa chỉ', all(re.fullmatch(r'[a-z0-9]+(?:[.\-]+[a-z0-9]+)*', i) for i in ids))
    check(ed + ' Tạng hợp lệ', {p['pitaka'] for p in pages} == {'vinaya', 'sutta', 'abhidhamma'})
    order = []
    parts = collections.defaultdict(list)
    for p in pages:
        if 'from' in p:
            parts[p['units'][0]].append(p)
            check(ed + ' trang tách chỉ có một bài: ' + p['id'], len(p['units']) == 1)
        if '--' not in p['id']:
            order += p['units']
            check(ed + ' mã trang là mã bài đầu: ' + p['id'], p['units'][0] == p['id'])
    check(ed + ' mỗi bài đúng một chỗ, đúng thứ tự nguồn', order == [u['id'] for u in units['units']])
    for u, ps in parts.items():
        check(ed + ' các phần của bài dài đánh số liền: ' + u, len(ps) > 1 and [p['id'] for p in ps] == [u] + ['%s--%d' % (u, n) for n in range(2, len(ps) + 1)])
        at = ids.index(u)
        check(ed + ' các phần đứng liền nhau: ' + u, ids[at:at + len(ps)] == [p['id'] for p in ps])
        check(ed + ' mỗi phần bắt đầu một chỗ: ' + u, len({json.dumps(p['from']) for p in ps}) == len(ps))
    starts = [json.dumps(u['start']) for u in units['units']]
    check(ed + ' vị trí bài không trùng', len(set(starts)) == len(starts))
    check(ed + ' commit đủ 40 ký tự', re.fullmatch('[0-9a-f]{40}', units['commit']) is not None)
for ed, one, many in (('bjt', 'kn-dhp-1', ['kn-dhp-1']), ('ms', 'an1.1', ['an1.%d' % n for n in range(1, 11)]), ('ms', 'dhp1', ['dhp%d' % n for n in range(1, 21)])):
    check('không gộp vắt qua phẩm: ' + one, [p['units'] for p in P.load(P.path_of('pages', ed))['pages'] if p['id'] == one] == [many])
bjt = P.load(P.path_of('units', 'bjt'))
check('BJT đủ mã SHA-256 cho 190 tệp', len(bjt['source_sha256']) == 190 and {u['start'][0] for u in bjt['units']} <= set(bjt['source_sha256']))
check('hai ấn bản cộng lại còn xa trần 20.000 tệp', total < 4000)
site = sum(len(f) for _, _, f in os.walk(os.path.join(P.ROOT, 'site')))
check('cộng trang hiện có vẫn dưới 12.000 tệp', total + site < 12000)


# Quy tắc chia, trên dữ liệu dựng sẵn.
def unit(uid, sizes, group='g', heads=()):
    return P.Unit(uid, 'sutta', group, [P.Block([uid, i], heads[i] if i < len(heads) else 0, s, 'x') for i, s in enumerate(sizes)])


K = P.KB
got = P.plan([unit('a1', [K]), unit('a2', [K]), unit('a3', [20 * K]), unit('a4', [K]), unit('b1', [K], 'h')])
check('gộp bài ngắn cùng phẩm, bài dài đứng riêng, không gộp qua phẩm', [p['units'] for p in got] == [['a1', 'a2'], ['a3'], ['a4'], ['b1']])
got = P.plan([unit('c%d' % i, [10 * K]) for i in range(12)])
check('phẩm dài chia thành các trang đều nhau', [len(p['units']) for p in got] == [6, 6] and got[1]['id'] == 'c6')
long = unit('d', [90 * K] * 4, heads=[2, 0, 2, 0])
got = P.plan([long])
check('bài quá dài tách ở tựa', [(p['id'], p['from']) for p in got] == [('d', ['d', 0]), ('d--2', ['d', 2])])
got = P.plan([unit('e', [90 * K] * 4, heads=[2, 0, -1, 0])])
check('tách sau dòng kết, không trước', [p['from'] for p in got] == [['e', 0], ['e', 3]])
check('dung lượng tính đủ các phần', sum(P.page_sizes([long], P.plan([long])).values()) == 360 * K + 2 * P.SHELL)

# Dời ranh giới bài.
def doc(*rows):
    return {'pages': [{'pali': {'entries': [{'type': a, 'text': b} for a, b in rows]}}]}


d = doc(('paragraph', 'අ'), ('centered', '6. 1. 2.'), ('heading', 'සුත්තං'), ('paragraph', 'ක'))
check('số bài đi với bài sau', P.settle_starts(d, [((0, 0), 'x', 'g'), ((0, 2), 'y', 'g')])[1][0] == (0, 1))
d = doc(('paragraph', 'අ'), ('centered', '4. 3. 1. 6{*}\n4. 3. 1. 7'), ('heading', 'සුත්තං'), ('paragraph', 'ක'))
check('số bài có kèm con trỏ chú thích cũng đi với bài sau', P.settle_starts(d, [((0, 0), 'x', 'g'), ((0, 2), 'y', 'g')])[1][0] == (0, 1))
d = doc(('paragraph', 'අ'), ('centered', 'වග්ගො නිට්ඨිතො.'), ('paragraph', 'ක'), ('paragraph', 'ග'))
check('dòng kết ở lại bài trước', P.settle_starts(d, [((0, 0), 'x', 'g'), ((0, 1), 'y', 'g')])[1][0] == (0, 2))
d = doc(('centered', '8. 1. 1.'), ('paragraph', 'අ'), ('heading', 'පඨමසික්ඛාපදං.'), ('centered', '8. 1. 2.'), ('paragraph', 'ක'), ('heading', 'දුතියසික්ඛාපදං.'), ('centered', 'වග්ගො'))
at = lambda key: P.settle_starts(d, [((0, 0), key + '1', 'g'), ((0, 5), key + '2', 'g')])[1][0]
check('Sekhiya: tên đứng cuối điều thì bài lùi về dòng số của điều ấy', at('vp-pct-1-3-1-') == (0, 3))
check('chỗ khác thì tựa vẫn mở đầu bài', at('vp-pct-1-1-1-') == (0, 5))

# Dữ liệu Sekhiya: mỗi bài đúng một dòng số, số ấy là số thứ tự của bài trong phẩm, và chỉ có một dòng tên, đứng sau dòng số.
flat = [((s['pageNum'], n), e) for s in P.load(os.path.join(P.OUT, 'bjt', 'vp-pct-1-2.json'))['pages'] for n, e in enumerate(s['entries'])]
mine = [(u['id'], tuple(u['start'][1:])) for u in bjt['units'] if u['start'][0] == 'vp-pct-1-2']
sekhiya = 0
for k, (uid, start) in enumerate(mine):
    if not uid.startswith(P.CLOSING_TITLE_UNITS):
        continue
    sekhiya += 1
    end = mine[k + 1][1] if k + 1 < len(mine) else (10 ** 6, 0)
    rows = [e for pos, e in flat if start <= pos < end]
    numbers = [(i, re.sub(r'[\s.]+', '-', e['text']).strip('-')) for i, e in enumerate(rows) if e['type'] == 'centered' and re.fullmatch(r'8\. *\d+\. *\d+\.?', e['text'].strip())]
    names = [i for i, e in enumerate(rows) if e['type'] == 'heading' and 'sikkhāpada' in e['text']]
    check('Sekhiya: số và tên của ' + uid, len(numbers) == len(names) == 1 and numbers[0][1] == '8-' + uid[len(P.CLOSING_TITLE_UNITS):] and numbers[0][0] < names[0])
check('Sekhiya đủ 75 điều', sekhiya == 75)

# Thắng Pháp: 14 bài mà mục lục nguồn trỏ vào dòng kết của bài trước.
d = doc(('paragraph', 'අ'), ('heading', 'තිකං.'), ('centered', 'නිද්දෙසො.'), ('paragraph', 'ක'), ('paragraph', 'ග'))
at = lambda key: P.settle_starts(d, [((0, 0), 'x', 'g'), ((0, 2), key, 'g')])[1][0]
check('Thắng Pháp: dòng kết không có chữ niṭṭhita ở lại bài trước', at('ap-yam-7-2-2') == (0, 3))
check('bài khác thì dòng canh giữa sau tựa vẫn mở đầu bài', at('ap-dhs-2-1-3') == (0, 2))

# Dữ liệu: dòng ngay trước mốc đúng là dòng kết ấy, đứng sau tựa cuối của bài trước.
CLOSING_LINES = {
    'ap-dhs-1-15': 'abhidhammamātikā.', 'ap-dhs-2-1-2': 'paṭhamakabhāṇavāraṃ.', 'ap-dhs-2-1-4': 'paṭhamaṃ cittaṃ.', 'ap-dhs-3-2-9': 'dukaṃ.',
    'ap-dhs-3-2-16': 'tikaṃ.', 'ap-dhs-3-3-9': 'dukaniddeso.', 'ap-dhs-3-3-16': 'tikaniddeso.', 'ap-vbh-1-7': 'abhidhammabhājaniyaṃ.',
    'ap-vbh-7-5': 'suttantabhājaniyaṃ.', 'ap-yam-7-2-2': 'anusayavāre anulomaṃ.', 'ap-yam-7-3-4': 'sānusayavāre anulomaṃ.',
    'ap-yam-7-4-4': 'pajahanavāre anulomaṃ.', 'ap-yam-7-5-4': 'pariññāvāre anulomaṃ.', 'ap-yam-7-6-4': 'pahīnavāre anulomaṃ.'}
check('đủ 14 bài Thắng Pháp có mốc dời', set(CLOSING_LINES) == P.LATE_START_UNITS)
start_of = {u['id']: u['start'] for u in bjt['units']}
for uid, line in CLOSING_LINES.items():
    name, sheet, n = start_of[uid]
    flat = [((s['pageNum'], i), e) for s in P.load(os.path.join(P.OUT, 'bjt', name + '.json'))['pages'] for i, e in enumerate(s['entries'])]
    k = [pos for pos, _ in flat].index((sheet, n))
    check('Thắng Pháp: dòng kết đứng trước mốc của ' + uid, flat[k - 1][1]['text'] == line and flat[k - 1][1]['type'] == 'centered' and flat[k - 2][1]['type'] == 'heading')

# Nguồn thêm, mất hay đổi thứ tự bài thì dừng, không tự đổi địa chỉ.
now = [P.Unit(u['id'], '', '', []) for u in bjt['units']]
P.compare('bjt', now)
for name, changed in (('mất bài', now[1:]), ('thêm bài', now + [P.Unit('moi', '', '', [])]), ('đổi thứ tự', now[1::-1] + now[2:])):
    try:
        P.compare('bjt', changed)
        check('phải dừng khi nguồn ' + name, False)
    except SystemExit:
        pass
print('ĐẠT (%d trang)' % total if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
