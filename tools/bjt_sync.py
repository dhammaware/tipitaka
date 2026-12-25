# Đồng bộ bản gốc chữ Sinhala của BJT từ kho pathnirvana/tipitaka.lk vào data/bjt/source/.
# Chép NGUYÊN BẢN từng tệp (không sửa một byte), ghi MANIFEST.json: commit nguồn đủ 40 ký tự, sha256, ngày lấy.
# Dùng: python3 -I tools/bjt_sync.py <thư mục kho tipitaka.lk đã clone> [--scope data/bjt/SCOPE.txt]
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, 'data', 'bjt', 'source')
SCOPE = os.path.join(ROOT, 'data', 'bjt', 'SCOPE.txt')
SRC_REPO = 'pathnirvana/tipitaka.lk'
TEXT_DIR = os.path.join('public', 'static', 'text')


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def read_scope(path):
    names = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.split('#', 1)[0].strip()
            if line:
                names.append(line)
    return names


def source_commit(repo):
    out = subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True)
    c = out.stdout.strip()
    if len(c) != 40:
        raise SystemExit('commit nguồn không đủ 40 ký tự: ' + c)
    return c


def sync(repo, scope_path=SCOPE, dest=DEST, today=None):
    names = read_scope(scope_path)
    commit = source_commit(repo)
    os.makedirs(dest, exist_ok=True)
    files = {}
    for name in names:
        src = os.path.join(repo, TEXT_DIR, name + '.json')
        if not os.path.isfile(src):
            raise SystemExit('thiếu tệp nguồn: ' + src)
        out = os.path.join(dest, name + '.json')
        shutil.copyfile(src, out)  # chép nguyên bản
        if sha256_file(src) != sha256_file(out):
            raise SystemExit('bản chép khác nguồn: ' + name)
        files[name] = {'sha256': sha256_file(out), 'bytes': os.path.getsize(out)}
    lic = os.path.join(repo, 'LICENSE.md')
    shutil.copyfile(lic, os.path.join(dest, 'LICENSE-tipitaka.lk.md'))
    manifest = {
        'source_repo': SRC_REPO,
        'source_commit': commit,
        'retrieved': today or datetime.date.today().isoformat(),
        'license': 'CC BY-ND 4.0 (LICENSE-tipitaka.lk.md)',
        'files': files,
    }
    with open(os.path.join(dest, 'MANIFEST.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    return manifest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo')
    ap.add_argument('--scope', default=SCOPE)
    a = ap.parse_args()
    m = sync(a.repo, a.scope)
    print('Đã chép %d tệp, commit nguồn %s' % (len(m['files']), m['source_commit']))


if __name__ == '__main__':
    main()
