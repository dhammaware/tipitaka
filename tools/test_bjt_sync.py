# Kiểm bjt_sync: chép nguyên bản (sha256 trùng), MANIFEST đủ trường, commit 40 ký tự.
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_sync as S
ok = True
man = json.load(open(os.path.join(S.DEST, 'MANIFEST.json'), encoding='utf-8'))
def check(n, c):
    global ok
    if not c:
        ok = False
        print('LỖI:', n)
check('commit 40 ký tự', len(man['source_commit']) == 40)
check('có giấy phép', os.path.isfile(os.path.join(S.DEST, 'LICENSE-tipitaka.lk.md')))
scope = S.read_scope(S.SCOPE)
check('SCOPE khớp MANIFEST', sorted(scope) == sorted(man['files']))
for name, info in man['files'].items():
    p = os.path.join(S.DEST, name + '.json')
    check(name + ' sha256', S.sha256_file(p) == info['sha256'])
    check(name + ' byte', os.path.getsize(p) == info['bytes'])
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
