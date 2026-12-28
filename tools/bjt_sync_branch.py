# Chọn tên nhánh cho bjt-sync, để lượt chạy tay và lượt theo lịch cùng ngày không đẩy đè lên nhau (lượt 28/12/2026 báo đỏ vì vậy).
# In ra tên nhánh cần đẩy; in dòng trống khi nhánh cùng ngày đã có cùng bản nguồn và đã có PR (không còn gì phải làm).
# Dùng: python3 -I tools/bjt_sync_branch.py <nhánh trong ngày> <commit nguồn rút gọn> <số PR của nhánh ấy> <số lượt chạy>
import subprocess
import sys


def git(*args, cwd=None):
    return subprocess.run(['git', *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def choose_branch(branch, source_commit, pr_count, run_number, cwd=None):
    ref = 'refs/heads/' + branch
    if not git('ls-remote', '--heads', 'origin', ref, cwd=cwd).strip():
        return branch
    git('fetch', '-q', '--depth', '20', 'origin', ref, cwd=cwd)
    subjects = git('log', '--format=%s', 'FETCH_HEAD', cwd=cwd).splitlines()
    same_source = any(s.endswith('(' + source_commit + ')') and 'pathnirvana/tipitaka.lk' in s for s in subjects)
    if same_source and pr_count > 0:
        return ''
    # Nguồn đã khác, hoặc lượt trước đẩy nhánh rồi mà chưa mở được PR: dùng nhánh riêng, không ghi đè nhánh cũ.
    return '%s-%s' % (branch, run_number)


if __name__ == '__main__':
    print(choose_branch(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]))
