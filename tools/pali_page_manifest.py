# Tệp kê ranh giới trang và mã bài cho /pali/bjt/ và /pali/ms/ (Sư và Gemini duyệt cách gộp 24/12/2026).
# Hai lớp tách nhau:
#   pages-<ấn bản>.json  trang nào chứa bài nào. CHỐT MỘT LẦN: mã trang và neo là địa chỉ, không đổi khi nguồn sửa chữ.
#   units-<ấn bản>.json  bài bắt đầu ở đâu trong nguồn, kèm mã băm mục đầu. Làm mới được khi đổi commit nguồn (lệnh refresh).
# Không chứa văn bản kinh. Đọc bản sao kho nguồn ở máy, không chép vào kho này.
# Dùng:
#   python3 -I tools/pali_page_manifest.py build   bjt|ms <bản sao kho nguồn>   chỉ chạy khi chưa có tệp kê
#   python3 -I tools/pali_page_manifest.py refresh bjt|ms <bản sao kho nguồn>   ghi lại vị trí; bài thêm hay mất thì dừng
#   python3 -I tools/pali_page_manifest.py verify  bjt|ms <bản sao kho nguồn>   kiểm tệp kê khớp nguồn, đo dung lượng trang
import collections
import glob
import hashlib
import html
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit_v2 as V2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'pali')
SOURCES = {'bjt': 'pathnirvana/tipitaka.lk', 'ms': 'suttacentral/bilara-data'}

# Dung lượng tính theo byte HTML ước lượng của trang, chữ La-tinh.
KB = 1024
SHELL = 6 * KB        # đầu trang, chân trang
BLOCK = 70            # thẻ và neo của mỗi đoạn
SHORT = 16 * KB       # bài dưới mức này là bài ngắn, được gộp với bài ngắn liền kề cùng phẩm
MERGED = 60 * KB      # mức nhắm tới của một trang gộp
LIMIT = 250 * KB      # trần của mọi trang
PART = 200 * KB       # mức nhắm tới khi tách một bài quá dài

# Thứ tự bộ trong mỗi Tạng (thứ tự đọc, bài trước và bài sau).
MS_ORDER = (['vinaya/pli-tv-bu-vb/pli-tv-bu-vb-' + k for k in ('pj', 'ss', 'ay', 'np', 'pc', 'pd', 'sk', 'as')]
            + ['vinaya/pli-tv-bi-vb/pli-tv-bi-vb-' + k for k in ('pj', 'ss', 'np', 'pc', 'pd', 'sk', 'as')]
            + ['vinaya/pli-tv-kd', 'vinaya/pli-tv-pvr', 'vinaya/pli-tv-bu-pm', 'vinaya/pli-tv-bi-pm']
            + ['sutta/' + k for k in ('dn', 'mn', 'sn', 'an')]
            + ['sutta/kn/' + k for k in ('kp', 'dhp', 'ud', 'iti', 'snp', 'vv', 'pv', 'thag', 'thig', 'tha-ap', 'thi-ap', 'bv', 'cp', 'ja',
                                        'mnd', 'cnd', 'ps', 'ne', 'pe', 'mil')]
            + ['abhidhamma/' + k for k in ('ds', 'vb', 'dt', 'pp', 'kv', 'ya', 'patthana')])
# Mục lục BJT của Pháp Cú chỉ xuống tới phẩm: mỗi "bài" ở đó đã là một phẩm, không gộp với phẩm khác.
CHAPTER_UNITS = ('kn-dhp',)
MS_HEADING = re.compile(r':(?:\d+\.)*0(?:\.\d+)?$')

# Một bài: mã, Tạng, nhóm (phẩm), và các khối theo thứ tự. Khối: (vị trí, có phải tựa mục, số byte HTML, mã băm).
Unit = collections.namedtuple('Unit', 'id pitaka group blocks')
Block = collections.namedtuple('Block', 'pos heading size digest')


def digest(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()[:12]


def natural(s):
    return [(1, int(x), '') if x.isdigit() else (0, 0, x) for x in re.split(r'(\d+)', s)]


def html_size(text):
    return len(html.escape(text, quote=False).encode('utf-8')) + BLOCK


# Dòng kết của một phần ("upajjhāyavattabhāṇavāraṃ niṭṭhitaṃ"): thuộc về phần trên, chỉ được cắt trang sau dòng này.
# Dòng số có thể kèm con trỏ chú thích: "4. 3. 1. 6{*}".
NUMBER_LINE = re.compile(r'^(?:[\d\s.\-–]|\{[^{}]*\})*\d(?:[\d\s.\-–]|\{[^{}]*\})*$')
CLOSING = re.compile('niṭṭhit|samatt|pariyosit')
# Sekhiya (Bhikkhuvibhaṅga): mục lục nguồn trỏ vào dòng tên đứng CUỐI điều ("dutiyasikkhāpadaṃ." đứng sau lời kinh 8. 1. 2.). Bài bắt đầu ở dòng số đứng trước dòng ấy.
CLOSING_TITLE_UNITS = 'vp-pct-1-3-'
# Thắng Pháp: mục lục nguồn trỏ vào dòng canh giữa khép bài trước ("anusayavāre anulomaṃ.", "tikaniddeso."), không có chữ niṭṭhita nên CLOSING không nhận ra.
# Kê từng bài, vì cùng dạng dòng ấy ở bài khác là tựa thật ("suññatavāro", "[tikaniddeso]"). Sư chốt 25/12/2026.
LATE_START_UNITS = frozenset((
    'ap-dhs-1-15', 'ap-dhs-2-1-2', 'ap-dhs-2-1-4', 'ap-dhs-3-2-9', 'ap-dhs-3-2-16', 'ap-dhs-3-3-9', 'ap-dhs-3-3-16',
    'ap-vbh-1-7', 'ap-vbh-7-5',
    'ap-yam-7-2-2', 'ap-yam-7-3-4', 'ap-yam-7-4-4', 'ap-yam-7-5-4', 'ap-yam-7-6-4'))


def heading_rank(kind, text):
    if kind not in ('heading', 'centered') or not any(V2.V1.is_sinhala(c) for c in text):
        return 0
    if CLOSING.search(V2.transliterate(text, strict=False)):
        return -1
    return 2 if kind == 'heading' else 1


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


# ---------- Đọc nguồn ----------
def settle_starts(doc, starts):
    # Mục lục của nguồn đôi khi trỏ lệch một hai dòng. Dời ranh giới (chỉ trong tệp, không vượt bài liền kề):
    # - số bài đứng riêng một dòng ("6. 1. 2.") ngay trước bài thì thuộc bài sau;
    # - dòng kết "… niṭṭhitaṃ" thì thuộc bài trước;
    # - Sekhiya: mục lục trỏ vào dòng tên ở cuối điều thì lùi về dòng số của chính điều ấy (CLOSING_TITLE_UNITS);
    # - 14 bài Thắng Pháp: dòng canh giữa ngay sau tựa cuối của bài trước thì thuộc bài trước (LATE_START_UNITS).
    flat = [((pi, ei), e['type'], e.get('text') or '') for pi, page in enumerate(doc['pages']) for ei, e in enumerate(page['pali']['entries'])]
    at = {pos: i for i, (pos, _, _) in enumerate(flat)}
    out = list(starts)
    for k in range(1, len(starts)):
        i, low = at[starts[k][0]], at[out[k - 1][0]] + 1
        high = at[starts[k + 1][0]] - 1 if k + 1 < len(starts) else len(flat) - 1
        if starts[k][1].startswith(CLOSING_TITLE_UNITS) and flat[i][1] == 'heading' and 'sikkhāpada' in V2.transliterate(flat[i][2], strict=False):
            i = next((n for n in range(i - 1, low - 1, -1) if flat[n][1] == 'centered' and NUMBER_LINE.match(flat[n][2])), i)
        while i > low and flat[i - 1][1] == 'centered' and NUMBER_LINE.match(flat[i - 1][2]):
            i -= 1
        while i < high and heading_rank(flat[i][1], flat[i][2]) == -1:
            i += 1
        if starts[k][1] in LATE_START_UNITS and i < high and flat[i][1] == 'centered' and flat[i - 1][1] == 'heading':
            i += 1
        out[k] = (flat[i][0],) + starts[k][1:]
    return out


def read_bjt(repo):
    # Mục lục của nguồn (bản lưu cuối của tree.json; bộ dựng của họ kiểm cho trùng tệp này).
    tree = load(os.path.join(repo, 'e2e', 'legacy', 'goldens', 'tree.json'))
    parents = {v[4] for v in tree.values()}
    docs = {os.path.basename(p)[:-5]: load(p) for p in V2.canon_files(os.path.join(repo, 'public', 'static', 'text'))}
    nodes = collections.defaultdict(list)
    for rank, (key, v) in enumerate(tree.items()):
        if v[5] in docs and key not in ('vp', 'sp', 'ap'):
            nodes[v[5]].append((tuple(v[3]), rank, key, key not in parents, v[4]))
    if set(nodes) != set(docs):
        raise SystemExit('tệp nguồn không có trong mục lục: %s' % sorted(set(docs) - set(nodes)))
    pitaka = {'vp': 'vinaya', 'ap': 'abhidhamma'}
    order = {'vinaya': 0, 'sutta': 1, 'abhidhamma': 2}

    def book(f):
        p = pitaka.get(f.split('-')[0], 'sutta')
        return order[p], docs[f]['bookId'], docs[f]['pages'][0]['pageNum'], min(n[1] for n in nodes[f])
    units = []
    for f in sorted(docs, key=book):
        # Tựa phẩm đứng trước bài đầu của phẩm: bài ấy bắt đầu từ tựa phẩm, để tựa không rơi vào cuối bài trước.
        starts = []
        pending = (0, 0)
        for pos, _, key, leaf, parent in sorted(nodes[f], key=lambda n: (n[0], n[3])):
            if pending is None:
                pending = pos
            if leaf:
                starts.append((pending, key, parent))
                pending = None
        starts = settle_starts(docs[f], starts)
        p = pitaka.get(f.split('-')[0], 'sutta')
        got = [[] for _ in starts]
        cur = 0
        for pi, page in enumerate(docs[f]['pages']):
            notes = sum(html_size(V2.transliterate(n.get('text') or '')) + (html_size(n['text']) if V2.needs_native(n.get('text') or '') else 0)
                        for n in page['pali'].get('footnotes', []))
            for ei, e in enumerate(page['pali']['entries']):
                while cur + 1 < len(starts) and (pi, ei) >= starts[cur + 1][0]:
                    cur += 1
                s = e.get('text') or ''
                # Chú thích cuối trang sách đi với bài chứa mục đầu của trang ấy (chỉ để ước lượng dung lượng).
                size = html_size(V2.transliterate(s)) + (notes if ei == 0 else 0)
                got[cur].append(Block([f, page['pageNum'], ei], heading_rank(e['type'], s), size, digest(s)))
        for (_, key, parent), blocks in zip(starts, got):
            units.append(Unit(key, p, key if parent in CHAPTER_UNITS else parent, blocks))
    return units


def read_ms(repo):
    base = os.path.join(repo, 'root', 'pli', 'ms')
    files = []
    for path in glob.glob(os.path.join(base, '**', '*.json'), recursive=True):
        rel = os.path.relpath(path, base)[:-len('_root-pli-ms.json')]
        rank = [i for i, k in enumerate(MS_ORDER) if rel.startswith(k) and not rel[len(k):len(k) + 1].isalpha() and rel[len(k):len(k) + 1] != '-' or rel == k]
        if len(rank) != 1:
            raise SystemExit('chưa biết thứ tự của: ' + rel)
        files.append((rank[0], natural(rel), rel, path))
    units = []
    for _, _, rel, path in sorted(files):
        doc = load(path)
        heads = [v.strip() for k, v in doc.items() if re.search(r':0\.\d+$', k)]
        by = collections.OrderedDict()
        for k, v in doc.items():
            by.setdefault(k.split(':')[0], []).append((k, v))
        # Phẩm: các tựa nằm giữa tên bộ và tên bài, trong cùng thư mục. Tệp gồm sẵn nhiều bài (an1.1-10, dhp1-20) thì chính tệp là một phẩm.
        group = rel if len(by) > 1 else os.path.dirname(rel) + '|' + '|'.join(heads[1:-1])
        for uid, segs in by.items():
            blocks = [Block(k, 2 if MS_HEADING.search(k) else 0, html_size(v), digest(v)) for k, v in segs]
            units.append(Unit(uid, rel.split('/')[0], group, blocks))
    return units


READ = {'bjt': read_bjt, 'ms': read_ms}


# ---------- Chia trang ----------
def size_of(unit):
    return sum(b.size for b in unit.blocks)


def even_cuts(sizes, target):
    # Chia dãy thành số phần ít nhất sao cho mỗi phần quanh target, các phần gần bằng nhau. Trả về chỉ số bắt đầu mỗi phần.
    total = sum(sizes)
    parts = max(1, -(-total // target))
    cuts, done = [0], 0
    for i, s in enumerate(sizes):
        if len(cuts) < parts and i > cuts[-1] and done + s / 2 > total * len(cuts) / parts:
            cuts.append(i)
        done += s
    return cuts


def section_starts(blocks, rank):
    # Khối mở đầu mỗi mục: tựa (không tính tựa phụ đứng ngay sau tựa khác), và khối đứng ngay sau dòng kết.
    out = [0]
    for i in range(1, len(blocks)):
        here, prev = blocks[i].heading, blocks[i - 1].heading
        if here >= rank and prev <= 0 or prev < 0 and here >= 0 and rank == 1:
            out.append(i)
    return out


def split_long(unit):
    # Tách một bài quá dài ở tựa mục sẵn có. Tựa mục quá thưa thì dùng thêm dòng canh giữa và dòng kết (có sẵn trong sách in).
    # Trả về chỉ số khối bắt đầu mỗi phần.
    for rank in (2, 1):
        heads = section_starts(unit.blocks, rank)
        sizes = [sum(b.size for b in unit.blocks[a:z]) for a, z in zip(heads, heads[1:] + [len(unit.blocks)])]
        cuts = even_cuts(sizes, PART)
        parts = [sum(sizes[a:z]) for a, z in zip(cuts, cuts[1:] + [len(sizes)])]
        if max(parts) + SHELL <= LIMIT:
            break
    return [heads[i] for i in cuts]


def plan(units):
    # Trả về danh sách trang: {'id', 'pitaka', 'units': [mã bài]} hoặc, với bài dài, thêm 'from': vị trí khối đầu của phần.
    pages = []
    i = 0
    while i < len(units):
        u = units[i]
        if size_of(u) >= SHORT:
            if size_of(u) + SHELL > LIMIT:
                for n, at in enumerate(split_long(u), 1):
                    pages.append({'id': u.id if n == 1 else '%s--%d' % (u.id, n), 'pitaka': u.pitaka, 'units': [u.id],
                                  'from': u.blocks[at].pos})
            else:
                pages.append({'id': u.id, 'pitaka': u.pitaka, 'units': [u.id]})
            i += 1
            continue
        j = i
        while j < len(units) and units[j].group == u.group and size_of(units[j]) < SHORT:
            j += 1
        run = units[i:j]
        cuts = even_cuts([size_of(x) for x in run], MERGED)
        for a, z in zip(cuts, cuts[1:] + [len(run)]):
            pages.append({'id': run[a].id, 'pitaka': u.pitaka, 'units': [x.id for x in run[a:z]]})
        i = j
    return pages


def page_sizes(units, pages):
    by = {u.id: u for u in units}
    out = {}
    for k, p in enumerate(pages):
        if 'from' in p:
            blocks = by[p['units'][0]].blocks
            pos = [b.pos for b in blocks]
            a = pos.index(p['from'])
            nxt = pages[k + 1] if k + 1 < len(pages) else {}
            z = pos.index(nxt['from']) if nxt.get('units') == p['units'] else len(blocks)
            out[p['id']] = SHELL + sum(b.size for b in blocks[a:z])
        else:
            out[p['id']] = SHELL + sum(size_of(by[u]) for u in p['units'])
    return out


# ---------- Ghi, đọc, kiểm ----------
def commit_of(repo):
    return subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()


def sha256_of(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def path_of(kind, ed):
    return os.path.join(OUT, '%s-%s.json' % (kind, ed))


def dump(path, head, key, rows):
    # Mỗi trang hoặc mỗi bài một dòng, để diff đọc được.
    line = lambda o: json.dumps(o, ensure_ascii=False, separators=(', ', ': '))
    body = ',\n'.join('  ' + line(r) for r in rows)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('{\n' + ''.join(' %s: %s,\n' % (json.dumps(k), json.dumps(v, indent=2) if k == 'source_sha256' else line(v)) for k, v in head.items()) + ' "%s": [\n%s\n ]\n}\n' % (key, body))


def write_units(ed, repo, units):
    head = {'schema_version': 1, 'edition': ed, 'repo': SOURCES[ed], 'commit': commit_of(repo)}
    if ed == 'bjt':
        # Tệp gốc không chép vào kho (Sư chốt 24/12/2026): máy kéo về theo commit rồi đối chiếu các mã này.
        head['source_dir'] = 'public/static/text'
        head['source_sha256'] = {os.path.basename(f)[:-5]: sha256_of(f) for f in V2.canon_files(os.path.join(repo, 'public', 'static', 'text'))}
    dump(path_of('units', ed), head, 'units',
         [{'id': u.id, 'start': u.blocks[0].pos, 'hash': u.blocks[0].digest} for u in units])


def compare(ed, units):
    # Tệp kê đã chốt phải phủ đúng các bài của nguồn, đúng thứ tự.
    have = [u for p in load(path_of('pages', ed))['pages'] if '--' not in p['id'] for u in p['units']]
    now = [u.id for u in units]
    if have != now:
        gone, new = sorted(set(have) - set(now)), sorted(set(now) - set(have))
        raise SystemExit('nguồn đổi danh sách bài, cần người quyết. Mất: %s. Thêm: %s. Đổi thứ tự: %s' % (gone[:20], new[:20], not gone and not new))


def main(cmd, ed, repo):
    units = READ[ed](repo)
    if cmd == 'build':
        if os.path.exists(path_of('pages', ed)):
            raise SystemExit('pages-%s.json đã chốt, không dựng lại. Dùng refresh hoặc verify.' % ed)
        os.makedirs(OUT, exist_ok=True)
        rule = {'short': SHORT, 'merged': MERGED, 'limit': LIMIT, 'part': PART}
        dump(path_of('pages', ed), {'schema_version': 1, 'edition': ed, 'repo': SOURCES[ed], 'built_from': commit_of(repo), 'rule_bytes': rule},
             'pages', plan(units))
        write_units(ed, repo, units)
    compare(ed, units)
    if cmd == 'refresh':
        write_units(ed, repo, units)
    pages = load(path_of('pages', ed))['pages']
    stored = load(path_of('units', ed))
    moved = [s['id'] for s, u in zip(stored['units'], units) if s['start'] != u.blocks[0].pos or s['hash'] != u.blocks[0].digest]
    if moved:
        raise SystemExit('vị trí hoặc chữ đầu bài đã đổi, chạy refresh: %s' % moved[:20])
    sizes = page_sizes(units, pages)
    big = [(p, round(s / KB)) for p, s in sizes.items() if s > LIMIT]
    per = collections.Counter(p['pitaka'] for p in pages)
    top = sorted(((round(s / KB), p) for p, s in sizes.items()), reverse=True)[:5]
    print(json.dumps({'edition': ed, 'units': len(units), 'pages': len(pages), 'per_pitaka': per, 'split_units': len({p['units'][0] for p in pages if 'from' in p}),
                      'html_mb': round(sum(sizes.values()) / KB / KB, 1), 'largest_kb': top, 'over_limit': big}, ensure_ascii=False))
    if big:
        raise SystemExit('có trang vượt trần')


if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] not in ('build', 'refresh', 'verify') or sys.argv[2] not in SOURCES:
        sys.exit('Dùng: python3 -I tools/pali_page_manifest.py build|refresh|verify bjt|ms <bản sao kho nguồn>')
    main(*sys.argv[1:])
