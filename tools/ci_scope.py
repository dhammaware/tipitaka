# Chọn phạm vi kiểm cho CI theo tệp thay đổi: PR chỉ sửa giao diện, chuyển hướng, CSS, JS, i18n thì bỏ các phép kiểm nạp và đối chiếu kinh.
# In ra heavy=, leak=, search= (true/false) cho $GITHUB_OUTPUT. Tệp nào không nhận ra thì kiểm đủ.
import fnmatch
import re
import subprocess
import sys

# Đường dẫn được coi là giao diện. Dấu * khớp cả dấu /.
LIGHT = ['site/*', 'data/i18n/*', 'worker/*', 'tools/zh_*.py', 'tools/test_zh_pages.py', '*.md']
# Trang kinh dựng sẵn nằm trong site/ nhưng vẫn phải kiểm đủ
CANON = ['site/pali/*', 'site/*/vinaya/*', 'site/*/sutta/*', 'site/*/abhidhamma/*']
SEARCH = ['*search*', 'site/assets/tk.js', 'site/assets/i18n/*', 'data/i18n/*']
SINHALA = re.compile('[\u0D80-\u0DFF]')


def matches(path, patterns):
    return any(fnmatch.fnmatchcase(path, p) for p in patterns)


def scope(paths, added_text):
    """paths: tệp thay đổi; added_text: các dòng được thêm. Không biết tệp nào đổi thì kiểm đủ."""
    heavy = not paths or any(matches(p, CANON) or not matches(p, LIGHT) for p in paths)
    return {
        'heavy': heavy,
        # Chốt chặn lọt chữ BJT: chữ Sinhala mới thêm vào thì phải soi, dù chỉ là giao diện
        'leak': heavy or bool(SINHALA.search(added_text)),
        'search': heavy or any(matches(p, SEARCH) for p in paths),
    }


def git(*args):
    return subprocess.run(['git', '-c', 'core.quotepath=off', *args], capture_output=True, check=True).stdout.decode('utf-8', 'replace')


def main(argv):
    paths, added = [], ''
    if argv:  # PR: so với nhánh đích
        base = argv[0]
        paths = git('diff', '--name-only', '--no-renames', base, 'HEAD').split('\n')
        paths = [p for p in paths if p]
        added = '\n'.join(l for l in git('diff', '--no-renames', '--unified=0', base, 'HEAD').split('\n') if l.startswith('+'))
    for key, value in scope(paths, added).items():
        print('%s=%s' % (key, 'true' if value else 'false'))


if __name__ == '__main__':
    main(sys.argv[1:])
