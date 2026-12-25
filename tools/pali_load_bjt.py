# Nạp chữ Pāli BJT từ bản sao kho pathnirvana/tipitaka.lk vào data/pali/bjt/, chuyển chữ máy móc Sinhala sang La-tinh (bjt-translit-v2).
# Tệp gốc không chép vào kho (Sư chốt 24/12/2026). Mục nào từ La-tinh không dựng ngược lại đúng từng ký tự thì lưu kèm chữ gốc ở native.
# Vì vậy từ dữ liệu ở đây dựng lại được trọn cột Pāli chữ Sinhala của nguồn, khớp mã băm: lệnh check kiểm điều này, không cần kho nguồn.
# Không nạp cột sinh (bản dịch tiếng Sinhala). Dấu ** (chữ đậm), {1} (con trỏ chú thích) giữ nguyên trong chữ; bộ dựng trang xử lý sau.
# Dùng:
#   python3 -I tools/pali_load_bjt.py load <bản sao kho nguồn>      nạp mọi tệp trong data/pali/bjt/SCOPE.txt
#   python3 -I tools/pali_load_bjt.py changed <bản sao kho nguồn>   in tên tệp đã nạp có cột Pāli đổi so với nguồn (không ghi gì)
#   python3 -I tools/pali_load_bjt.py check                         kiểm dữ liệu đã nạp
import datetime
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_translit_v2 as V2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'pali', 'bjt')
UNITS = os.path.join(ROOT, 'data', 'pali', 'units-bjt.json')
REPO = 'pathnirvana/tipitaka.lk'
TEXT_DIR = 'public/static/text'
SIDES = ('entries', 'footnotes')
# sequenceStart: tệp mở đầu giữa trang sách (trang chia cho hai tệp) thì nguồn ghi số mục đã nằm ở tệp trước. Giữ nguyên con số ấy.
PAGE_EXTRA = ('sequenceStart',)
# keyOffset: nguồn ghi ở tiêu đề gộp nhiều bài, là số để đánh mã bài trong mục lục của họ. Giữ nguyên con số ấy.
ENTRY_INT = ('keyOffset',)
FIELDS = {'type', 'text', 'level', 'noAudio', *ENTRY_INT}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_scope():
    with open(os.path.join(OUT, 'SCOPE.txt'), encoding='utf-8') as f:
        return [s for s in (line.split('#', 1)[0].strip() for line in f) if s]


def load_json(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def native_pages(doc):
    # Phần Pāli của tệp nguồn, đúng từng ký tự: số trang, thân kinh, chú thích.
    out = []
    for page in doc['pages']:
        if set(page['pali']) - {*SIDES, *PAGE_EXTRA}:
            raise SystemExit('cột Pāli có trường lạ: %s' % sorted(page['pali']))
        for side in SIDES:
            for e in page['pali'].get(side, []):
                if set(e) - FIELDS:
                    raise SystemExit('mục có trường lạ: %s' % sorted(e))
                if any(type(e[k]) is not int for k in ENTRY_INT if k in e):
                    raise SystemExit('keyOffset không phải số nguyên: %s' % e['keyOffset'])
        extra = {k: page['pali'][k] for k in PAGE_EXTRA if k in page['pali']}
        if any(type(v) is not int for v in extra.values()):
            raise SystemExit('sequenceStart không phải số nguyên: %s' % extra)
        out.append({'pageNum': page['pageNum'], **extra, **{s: page['pali'].get(s, []) for s in SIDES}})
    return out


def pali_sha256(pages):
    # Mã băm của riêng phần Pāli: nguồn chỉ sửa bản dịch tiếng Sinhala thì mã này không đổi.
    return sha256(json.dumps(pages, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8'))


def to_latin(e):
    out = dict(e, text=V2.transliterate(e['text']))
    if V2.needs_native(e['text']) or V2.V1.reverse(out['text']) != e['text']:   # vế sau: chữ La-tinh thường lẫn sẵn trong nguồn
        out['native'] = e['text']
    return out


def to_native(e):
    out = {k: v for k, v in e.items() if k != 'native'}
    out['text'] = e['native'] if 'native' in e else V2.V1.reverse(e['text'])
    return out


def rebuild(pages):
    return [{**p, **{s: [to_native(e) for e in p[s]] for s in SIDES}} for p in pages]


def dump(path, name, doc, pages):
    # Mỗi mục một dòng, để diff khi đồng bộ đọc được.
    line = lambda o: json.dumps(o, ensure_ascii=False)
    out = ['{', ' "file": %s,' % line(name), ' "book_id": %d,' % doc['bookId'], ' "pages": [']
    for n, p in enumerate(pages):
        out.append('  {"pageNum": %d,' % p['pageNum'] + ''.join(' "%s": %d,' % (k, p[k]) for k in PAGE_EXTRA if k in p))
        for s in SIDES:
            tail = ',' if s == SIDES[0] else ('},' if n + 1 < len(pages) else '}')
            if p[s]:
                out.append('   "%s": [' % s)
                out += ['    ' + line(e) + (',' if k + 1 < len(p[s]) else '') for k, e in enumerate(p[s])]
                out.append('   ]' + tail)
            else:
                out.append('   "%s": []%s' % (s, tail))
    out += [' ]', '}']
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out) + '\n')


def commit_of(repo):
    out = subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True, check=True).stdout.strip()
    if not re.fullmatch('[0-9a-f]{40}', out):
        raise SystemExit('commit nguồn không đủ 40 ký tự: ' + out)
    return out


def source_path(repo, name):
    path = os.path.join(repo, TEXT_DIR, name + '.json')
    if not os.path.isfile(path):
        raise SystemExit('thiếu tệp nguồn: ' + path)
    return path


def load(repo, today=None):
    plan = load_json(UNITS)
    commit = commit_of(repo)
    if commit != plan['commit']:
        raise SystemExit('commit nguồn %s khác tệp kê %s: chạy pali_page_manifest.py refresh bjt trước' % (commit[:8], plan['commit'][:8]))
    files = {}
    ready = []
    for name in read_scope():
        with open(source_path(repo, name), 'rb') as f:
            raw = f.read()
        if sha256(raw) != plan['source_sha256'][name]:
            raise SystemExit('tệp nguồn khác mã SHA-256 trong tệp kê: ' + name)
        doc = json.loads(raw)
        native = native_pages(doc)
        pages = [{**p, **{s: [to_latin(e) for e in p[s]] for s in SIDES}} for p in native]
        if rebuild(pages) != native:
            raise SystemExit('dựng ngược không ra bản gốc: ' + name)
        count = lambda s: sum(len(p[s]) for p in pages)
        files[name] = {'source_sha256': sha256(raw), 'pali_sha256': pali_sha256(native), 'pages': len(pages), 'entries': count('entries'), 'footnotes': count('footnotes'),
                       'with_native': sum('native' in e for p in pages for s in SIDES for e in p[s])}
        ready.append((name, doc, pages))
    # Ghi sau khi mọi tệp đã đạt, để không có lúc nào dữ liệu nửa cũ nửa mới.
    for name, doc, pages in ready:
        dump(os.path.join(OUT, name + '.json'), name, doc, pages)
    manifest = {'schema_version': 1, 'edition': 'bjt', 'repo': REPO, 'commit': commit, 'source_dir': TEXT_DIR, 'retrieved': today or datetime.date.today().isoformat(),
                'normalised': V2.TABLE_VERSION, 'table_sha256': V2.table_sha256(), 'license': 'CC BY-ND 4.0, kèm thư đồng ý của Path Nirvana 20/12/2026 (LICENSE-NOTE.md)', 'files': files}
    with open(os.path.join(OUT, 'MANIFEST.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
        f.write('\n')
    return manifest


def changed(repo):
    files = load_json(os.path.join(OUT, 'MANIFEST.json'))['files']
    return [n for n in read_scope() if n not in files or pali_sha256(native_pages(load_json(source_path(repo, n)))) != files[n]['pali_sha256']]


def check():
    manifest, plan = load_json(os.path.join(OUT, 'MANIFEST.json')), load_json(UNITS)
    bad = []
    if manifest['commit'] != plan['commit']:
        bad.append('commit của dữ liệu khác tệp kê')
    if (manifest['normalised'], manifest['table_sha256']) != (V2.TABLE_VERSION, V2.table_sha256()):
        bad.append('bảng chuyển chữ đã đổi, phải nạp lại')
    disk = {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(OUT, '*.json'))} - {'MANIFEST'}
    if not disk == set(manifest['files']) == set(read_scope()):
        bad.append('tệp trên đĩa, MANIFEST và SCOPE.txt không khớp nhau')
    at = {}
    for name in sorted(disk & set(manifest['files'])):
        info = manifest['files'][name]
        native = rebuild(load_json(os.path.join(OUT, name + '.json'))['pages'])
        if pali_sha256(native) != info['pali_sha256']:
            bad.append('dựng ngược không ra chữ Sinhala của nguồn: ' + name)
        if info['source_sha256'] != plan['source_sha256'][name]:
            bad.append('SHA-256 tệp nguồn khác tệp kê: ' + name)
        for p in native:
            for k, e in enumerate(p['entries']):
                at[(name, p['pageNum'], k)] = e['text']
    # Mỗi bài trong tệp kê phải mở đầu đúng chỗ, đúng chữ.
    for u in plan['units']:
        if u['start'][0] in disk and sha256(at.get(tuple(u['start']), '').encode('utf-8'))[:12] != u['hash']:
            bad.append('chữ đầu bài khác tệp kê: ' + u['id'])
    return manifest, bad


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'load':
        m = load(sys.argv[2])
        total = lambda k: sum(x[k] for x in m['files'].values())
        print('Đã nạp %d tệp, %d trang, %d mục, %d chú thích (%d mục kèm chữ gốc), commit nguồn %s'
              % (len(m['files']), total('pages'), total('entries'), total('footnotes'), total('with_native'), m['commit']))
    elif len(sys.argv) == 3 and sys.argv[1] == 'changed':
        print('\n'.join(changed(sys.argv[2])))
    elif sys.argv[1:] == ['check']:
        m, bad = check()
        for b in bad:
            print('LỖI:', b)
        if bad:
            sys.exit(1)
        print('ĐẠT: %d tệp; dựng ngược ra đúng chữ Sinhala của nguồn' % len(m['files']))
    else:
        sys.exit('Dùng: python3 -I tools/pali_load_bjt.py load|changed <bản sao kho nguồn> | check')
