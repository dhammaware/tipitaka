# Đối chiếu bộ chuyển La-tinh sang Myanmar trên cả tạng. Chỉ đọc bản sao kho nguồn ở máy, không chép gì vào kho này.
# Dùng:
#   python3 -I tools/pali_myanmar_check.py vri <bản sao VipassanaTech/tipitaka-xml>     so từng chữ với bản Myanmar của VRI
#   python3 -I tools/pali_myanmar_check.py roundtrip <bilara-data>/root/pli/ms           chuyển đi rồi chuyển ngược
import collections
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pali_myanmar as M

LATIN = re.compile('[a-zāīūṅñṭḍṇḷṃṁ]+', re.I)
MYANMAR = re.compile('[\u1000-\u103F]+')


def vri(repo):
    def git(*a):
        return subprocess.run(['git', '-C', repo] + list(a), capture_output=True, check=True).stdout

    def paras(path):
        t = git('show', 'HEAD:' + path).decode('utf-16')
        return [re.sub('<[^>]+>', '', x) for x in re.findall('<p[ >].*?</p>', t, re.S)]
    st = collections.Counter()
    diff = collections.Counter()
    for f in git('ls-tree', '--name-only', 'HEAD', 'romn/').decode().split('\n'):
        if '.mul.' not in f:
            continue
        a, b = paras(f), paras(f.replace('romn/', 'mymr/'))
        st['files'] += 1
        if len(a) != len(b):
            sys.exit('khác số đoạn: ' + f)
        for x, y in zip(a, b):
            xs, ys = LATIN.findall(x), MYANMAR.findall(y)
            if len(xs) != len(ys):  # hai bản tách chữ khác nhau: không ghép đoán
                st['paragraphs_skipped'] += 1
                continue
            for p, q in zip(xs, ys):
                st['words'] += 1
                got = M.to_myanmar(p)
                for c in M.DA_CLUSTERS:  # chỗ cố ý khác bản số VRI (xem pali_myanmar.py)
                    for e in ('', '\u1031'):
                        got = got.replace(c + e + M.TALL_AA, c + e + M.AA)
                if got == q:
                    st['same'] += 1
                else:
                    diff[(p.lower(), M.to_myanmar(p), q)] += 1
    print(json.dumps(st, ensure_ascii=False), 'khác:', diff.most_common(20))


def roundtrip(root):
    words = collections.Counter()
    foreign = collections.Counter()
    for p in glob.glob(os.path.join(root, '**', '*.json'), recursive=True):
        with open(p, encoding='utf-8') as f:
            for v in json.load(f).values():
                foreign.update(M.foreign_words(v))
                words.update(w.lower().replace('ṁ', 'ṃ') for w in LATIN.findall(re.sub('<[^>]*>', ' ', v)))
    bad = [w for w in words if M.convert_word(w) is not None and M.reverse(M.to_myanmar(w)) != w]
    print('dạng chữ', len(words), 'lượt', sum(words.values()), 'chuyển ngược sai', len(bad), bad[:10], 'chữ ngoài bảng', dict(foreign))


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('vri', 'roundtrip'):
        sys.exit('Dùng: python3 -I tools/pali_myanmar_check.py vri|roundtrip <thư mục>')
    {'vri': vri, 'roundtrip': roundtrip}[sys.argv[1]](sys.argv[2])
