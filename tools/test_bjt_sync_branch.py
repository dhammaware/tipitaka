# Kiểm bjt_sync_branch với kho tạm trên máy: chưa có nhánh, trùng nguồn, khác nguồn, có nhánh mà chưa có PR.
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import bjt_sync_branch as B
ok = True
def check(name, cond):
    global ok
    if not cond:
        ok = False
        print('LỖI:', name)
DAY = 'bjt-sync/2026-12-28'
with tempfile.TemporaryDirectory() as tmp:
    remote, work = os.path.join(tmp, 'remote.git'), os.path.join(tmp, 'work')
    B.git('init', '-q', '--bare', '-b', 'main', remote)
    B.git('clone', '-q', 'file://' + remote, work)
    def commit(message):
        B.git('-c', 'user.name=t', '-c', 'user.email=t@example.org', 'commit', '-q', '--allow-empty', '-m', message, cwd=work)
    commit('đầu')
    B.git('push', '-q', 'origin', 'HEAD:main', cwd=work)
    check('chưa có nhánh thì dùng tên trong ngày', B.choose_branch(DAY, 'dbc3a84', 0, '7', work) == DAY)
    commit('[CF-Pages-Skip] Đồng bộ bản gốc BJT từ pathnirvana/tipitaka.lk (dbc3a84)')
    commit('Dựng lại sau khi rà tay')   # người rà thêm commit lên trên vẫn phải nhận ra
    B.git('push', '-q', 'origin', 'HEAD:' + DAY, cwd=work)
    check('trùng nguồn, có PR thì thôi', B.choose_branch(DAY, 'dbc3a84', 1, '7', work) == '')
    check('trùng nguồn, chưa có PR thì mở nhánh riêng', B.choose_branch(DAY, 'dbc3a84', 0, '7', work) == DAY + '-7')
    check('khác nguồn thì mở nhánh riêng', B.choose_branch(DAY, 'aaaaaaa', 1, '7', work) == DAY + '-7')
with open(os.path.join(ROOT, '.github', 'workflows', 'bjt-sync.yml'), encoding='utf-8') as f:
    flow = f.read()
check('bjt-sync.yml dùng công cụ chọn nhánh', 'tools/bjt_sync_branch.py' in flow)
print('ĐẠT' if ok else 'KHÔNG ĐẠT')
sys.exit(0 if ok else 1)
