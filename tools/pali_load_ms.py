# Nạp chữ Pāli Mahāsaṅgīti từ bản sao kho suttacentral/bilara-data vào data/pali/ms/.
# Chỉ đổi đúng một ký tự: ṁ thành ṃ (và Ṁ thành Ṃ). Mọi byte khác giữ nguyên, kể cả mã câu và dấu cách cuối câu.
# Vì vậy đổi ngược lại phải ra đúng SHA-256 của tệp gốc: lệnh check kiểm điều này, không cần kho nguồn.
# Dùng:
#   python3 -I tools/pali_load_ms.py load <bản sao kho nguồn>   nạp mọi phần trong data/pali/ms/SCOPE.txt
#   python3 -I tools/pali_load_ms.py check                      kiểm dữ liệu đã nạp
import datetime
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'pali', 'ms')
UNITS = os.path.join(ROOT, 'data', 'pali', 'units-ms.json')
REPO = 'suttacentral/bilara-data'
SOURCE_DIR = 'root/pli/ms'
SUFFIX = '_root-pli-ms.json'
FORWARD = str.maketrans('ṁṀ', 'ṃṂ')
BACK = str.maketrans('ṃṂ', 'ṁṀ')


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_scope():
    with open(os.path.join(OUT, 'SCOPE.txt'), encoding='utf-8') as f:
        return [s for s in (line.split('#', 1)[0].strip() for line in f) if s]


def natural(s):
    return [(1, int(x), '') if x.isdigit() else (0, 0, x) for x in re.split(r'(\d+)', s)]


def convert(raw):
    # Nguồn có sẵn ṃ thì không đổi ngược được nữa: dừng, chờ người quyết.
    text = raw.decode('utf-8')
    if 'ṃ' in text or 'Ṃ' in text or '\u0307' in text or '\u0323' in text:
        raise SystemExit('nguồn có ṃ hoặc dấu chấm rời, không đổi máy móc được')
    return text.translate(FORWARD).encode('utf-8')


def restore(data):
    return data.decode('utf-8').translate(BACK).encode('utf-8')


def commit_of(repo):
    out = subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    if not re.fullmatch('[0-9a-f]{40}', out):
        raise SystemExit('commit nguồn không đủ 40 ký tự: ' + out)
    return out


def load(repo, today=None):
    with open(UNITS, encoding='utf-8') as f:
        planned = json.load(f)['commit']
    commit = commit_of(repo)
    if commit != planned:
        raise SystemExit('commit nguồn %s khác tệp kê %s: chạy pali_page_manifest.py refresh ms trước' % (commit[:8], planned[:8]))
    files = {}
    for part in read_scope():
        base = os.path.join(repo, SOURCE_DIR)
        paths = glob.glob(os.path.join(base, part, '**', '*' + SUFFIX), recursive=True)
        if not paths:
            raise SystemExit('không có tệp nguồn nào ở ' + part)
        for path in sorted(paths, key=natural):
            name = os.path.relpath(path, base)[:-len(SUFFIX)]
            with open(path, 'rb') as f:
                raw = f.read()
            data = convert(raw)
            if restore(data) != raw:
                raise SystemExit('đổi ngược không ra bản gốc: ' + name)
            dest = os.path.join(OUT, name + '.json')
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, 'wb') as f:
                f.write(data)
            files[name] = {'segments': len(json.loads(data)), 'source_sha256': sha256(raw), 'sha256': sha256(data)}
    manifest = {'schema_version': 1, 'edition': 'ms', 'repo': REPO, 'branch': 'published', 'commit': commit, 'source_dir': SOURCE_DIR,
                'retrieved': today or datetime.date.today().isoformat(), 'changes': 'ṁ → ṃ, Ṁ → Ṃ; không đổi gì khác',
                'rights': 'phạm vi công cộng (LICENSE-NOTE.md)', 'files': files}
    with open(os.path.join(OUT, 'MANIFEST.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
        f.write('\n')
    return manifest


def check():
    with open(os.path.join(OUT, 'MANIFEST.json'), encoding='utf-8') as f:
        manifest = json.load(f)
    with open(UNITS, encoding='utf-8') as f:
        units = json.load(f)
    bad = []
    if manifest['commit'] != units['commit']:
        bad.append('commit của dữ liệu khác tệp kê')
    disk = {os.path.relpath(p, OUT)[:-5] for p in glob.glob(os.path.join(OUT, '**', '*.json'), recursive=True)} - {'MANIFEST'}
    if disk != set(manifest['files']):
        bad.append('tệp trên đĩa khác MANIFEST: %s' % sorted(disk ^ set(manifest['files']))[:10])
    first = {}
    for name in sorted(disk & set(manifest['files']), key=natural):
        with open(os.path.join(OUT, name + '.json'), 'rb') as f:
            data = f.read()
        info = manifest['files'][name]
        if sha256(data) != info['sha256']:
            bad.append('tệp đã bị sửa: ' + name)
        if sha256(restore(data)) != info['source_sha256']:
            bad.append('đổi ngược không ra bản gốc: ' + name)
        if 'ṁ' in data.decode('utf-8') or 'Ṁ' in data.decode('utf-8'):
            bad.append('còn sót ṁ: ' + name)
        doc = json.loads(data)
        if len(doc) != info['segments']:
            bad.append('số câu khác MANIFEST: ' + name)
        for key, text in doc.items():
            first.setdefault(key.split(':')[0], (key, text))
    # Bài nào thuộc phần đã nạp cũng phải có, và câu đầu đúng như tệp kê đã chốt.
    names = {name.split('/')[-1] for name in disk}
    for u in units['units']:
        if u['id'] in first:
            key, text = first[u['id']]
            if key != u['start'] or sha256(text.translate(BACK).encode('utf-8'))[:12] != u['hash']:
                bad.append('câu đầu khác tệp kê: ' + u['id'])
        elif u['id'] in names:
            bad.append('thiếu bài: ' + u['id'])
    known = {u['id'] for u in units['units']}
    bad += ['bài không có trong tệp kê: ' + i for i in first if i not in known]
    return manifest, bad


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'load':
        m = load(sys.argv[2])
        print('Đã nạp %d tệp, %d câu, commit nguồn %s' % (len(m['files']), sum(x['segments'] for x in m['files'].values()), m['commit']))
    elif sys.argv[1:] == ['check']:
        m, bad = check()
        for b in bad:
            print('LỖI:', b)
        if bad:
            sys.exit(1)
        print('ĐẠT: %d tệp, %d câu; đổi ngược ṃ → ṁ ra đúng SHA-256 của nguồn' % (len(m['files']), sum(x['segments'] for x in m['files'].values())))
    else:
        sys.exit('Dùng: python3 -I tools/pali_load_ms.py load <bản sao kho nguồn> | check')
