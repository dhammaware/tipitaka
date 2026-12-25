# THỬ NGHIỆM, KHÔNG DÙNG ĐẠI TRÀ: đo ngày 20/12/2026 trên Aniyata 2 (đã duyệt) chỉ đúng nhóm 11/33 khối. Đề nghị ghép khối Việt với nhóm câu Pāli bằng chữ Pāli rải trong bản dịch; chưa ai duyệt.
import re, json, sys, math, unicodedata
from collections import Counter, defaultdict

def fold(w):
    w = w.lower().replace('ṁ', 'm')
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if unicodedata.category(c) != 'Mn')
    return w.replace('đ', 'd')

PALI_CH = set('āīūṃṅñṭḍṇḷ')

def vi_tokens(u):
    """Chữ Pāli rải trong khối Việt: chữ có dấu Pāli, chữ nghiêng, tên riêng viết hoa giữa câu."""
    t = u['vi']; out = set()
    for w in re.findall(r"[^\W\d_]+(?:-[^\W\d_]+)*", t):
        if any(c in PALI_CH for c in w.lower()): out.add(w)
    for it in u.get('italic', []):
        for w in re.findall(r"[^\W\d_]+", it): out.add(w)
    for m in re.finditer(r"(?<=[a-zà-ỹ,;] )([A-ZĀĪŪ][^\W\d_]{4,})", t): out.add(m.group(1))
    return {fold(w)[:5] for w in out if len(w) >= 4}

def groups(pali):
    g = []
    for k, txt in pali.items():
        key = '.'.join(k.split(':')[1].split('.')[:2])
        if not g or g[-1]['key'] != key: g.append({'key': key, 'ids': [], 'stems': set()})
        g[-1]['ids'].append(k)
        for w in re.findall(r"[^\W\d_]+", txt): g[-1]['stems'].add(fold(w)[:5])
    return g

def align(units, pali):
    G = groups(pali); n = len(G)
    df = Counter(s for g in G for s in g['stems'])
    idx = [i for i, u in enumerate(units) if u['kind'] != 'heading']
    toks = {i: vi_tokens(units[i]) for i in idx}
    def score(i, j):
        return sum(1.0 / math.log(2 + df[s]) for s in toks[i] if s in G[j]['stems'])
    # quy hoạch động đơn điệu: mỗi khối nhận một nhóm, nhóm không giảm; phạt nhảy lùi bằng cấm
    NEG = -1e9
    prev = [score(idx[0], j) for j in range(n)]; back = []
    for a in range(1, len(idx)):
        i = idx[a]; cur = []; bk = []
        best = NEG; arg = 0
        for j in range(n):
            if prev[j] > best: best = prev[j]; arg = j
            # giữ gần nhóm trước: phạt nhẹ theo bước nhảy để không nhảy xa khi thiếu bằng chứng
            cur.append(best + score(i, j)); bk.append(arg)
        back.append(bk); prev = cur
    j = max(range(n), key=lambda x: prev[x]); path = [j]
    for bk in reversed(back): j = bk[j]; path.append(j)
    path.reverse()
    res = {}
    for a, i in enumerate(idx):
        j = path[a]; sc = score(i, j)
        res[i] = {'group': G[j]['key'], 'score': round(sc, 2), 'tokens': len(toks[i]),
                  'conf': 'strong' if sc >= 1.5 and len(toks[i]) >= 2 else ('weak' if sc > 0 else 'none')}
    return res, G

if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8')); pali = json.load(open(sys.argv[2], encoding='utf-8'))
    r, G = align(d['us'], pali)
    print(Counter(v['conf'] for v in r.values()), len(r), 'khối;', len(G), 'nhóm Pāli')
