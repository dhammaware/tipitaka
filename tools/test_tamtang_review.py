# Kiểm thử tamtang_review.py trên bản sao tạm của bài mẫu; chạy: python3 tools/test_tamtang_review.py
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'data/tamtangpaliviet/vinaya/bu-vb-ay2.json')
TOOL = os.path.join(ROOT, 'tools/tamtang_review.py')
tmp = tempfile.mkdtemp(); f = os.path.join(tmp, 'b.json')
# Bản gốc thật có thể đã duyệt; đưa bản sao về trạng thái chưa duyệt để phép thử không phụ thuộc dữ liệu thật
BASE = os.path.join(tmp, 'base.json'); _d = json.load(open(SRC, encoding='utf-8'))
for _u in _d['units']:
    _u['align']['checked'] = False; _u['align']['reviewer'] = None; _u['align']['checked_at'] = None
_d['status'] = 'draft'; json.dump(_d, open(BASE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
SRC = BASE; shutil.copy(SRC, f)
def run(*a):
    r = subprocess.run([sys.executable, '-I', TOOL, *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
def doc(): return json.load(open(f, encoding='utf-8'))
orig = json.load(open(SRC, encoding='utf-8'))
fails = []
def ok(c, m):
    if not c: fails.append(m)
# 1. vòng đọc ghi không đổi gì
rc, _ = run('approve', f, '--reviewer', 'X', '--units', '1'); run('revoke', f, '--units', '1')
ok(doc() == orig, 'approve rồi revoke phải trả đúng bản cũ')
shutil.copy(SRC, f)
# 2. thiếu reviewer, khối none, khối không có
ok(run('approve', f, '--units', '1')[0] != 0, 'thiếu --reviewer phải lỗi')
ok(run('approve', f, '--reviewer', 'X', '--units', '32')[0] != 0, 'khối level none phải bị từ chối')
ok(run('approve', f, '--reviewer', 'X', '--units', '99')[0] != 0, 'khối không tồn tại phải lỗi')
ok(run('approve', f, '--reviewer', 'X', '--units', '1', '--date', '2026-13-40')[0] != 0, 'ngày sai phải lỗi')
ok(doc() == orig, 'lỗi thì không được ghi gì')
# 3. duyệt một phần: status không đổi, có reviewer và ngày
ok(run('approve', f, '--reviewer', 'Người A', '--units', '1-4', '--date', '2026-12-21')[0] == 0, 'approve 1-4')
d = doc(); u = d['units'][0]['align']
ok(u['checked'] and u['reviewer'] == 'Người A' and u['checked_at'] == '2026-12-21', 'ghi reviewer và ngày')
ok(d['status'] == 'draft', 'duyệt một phần không đổi status')
ok([x['vi'] for x in d['units']] == [x['vi'] for x in orig['units']], 'vi không đổi')
ok(run('check', f)[0] == 0, 'check sạch sau duyệt một phần')
# 4. duyệt hết khối bắt buộc: lên verified
req = [x['n'] for x in orig['units'] if x['align']['level'] != 'none']
ok(run('approve', f, '--reviewer', 'Người B', '--units', ','.join(map(str, req)), '--date', '2026-12-22')[0] == 0, 'approve tất cả')
d = doc(); ok(d['status'] == 'verified', 'đủ khối thì verified')
ok(all(not x['align']['checked'] for x in d['units'] if x['align']['level'] == 'none'), 'khối none không bị đánh dấu')
ok(run('check', f)[0] == 0, 'check sạch khi verified')
# 5. thu hồi một khối: verified xuống aligned
ok(run('revoke', f, '--units', '30')[0] == 0, 'revoke 30')
d = doc(); ok(d['status'] == 'aligned', 'thu hồi thì verified xuống aligned')
ok(d['units'][29]['align']['reviewer'] is None and d['units'][29]['align']['checked_at'] is None, 'revoke xoá reviewer và ngày')
# 6. check bắt tay sửa sai
d = doc(); d['units'][4]['align']['reviewer'] = None; json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ok(run('check', f)[0] != 0, 'check phải bắt checked thiếu reviewer')
d['units'][4]['align']['reviewer'] = 'Y'; d['status'] = 'verified'; json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
ok(run('check', f)[0] != 0, 'check phải bắt verified khi còn khối chưa duyệt')
shutil.rmtree(tmp)
print('ĐẠT' if not fails else 'LỖI:\n- ' + '\n- '.join(fails)); sys.exit(1 if fails else 0)
