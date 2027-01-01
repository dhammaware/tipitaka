# Báo trang đổi cho các máy tìm kiếm dùng IndexNow (Bing, Yandex…). Khoá IndexNow công khai (site/<khoá>.txt), không phải bí mật.
# Chạy: indexnow.py --changed <commit cũ> <commit mới> | --all ; thêm --dry để chỉ in.
import json
import re
import subprocess
import sys
import urllib.request

import sitemap_build

HOST = 'tipitaka.dhammaware.org'
KEY = '7c5457c50eebb5d0c54b5c04f1d90156'


def sitemap_urls():
    return sitemap_build.urls()


def changed_urls(old, new):
    files = subprocess.run(['git', '-c', 'core.quotepath=off', 'diff', '--name-only', old, new, '--', 'site'],
                           cwd=sitemap_build.SITE + '/..', capture_output=True, text=True, check=True).stdout.split()
    changed = {sitemap_build.url_of(f[len('site/'):]) for f in files if f.endswith('.html')}
    return sorted(changed & set(sitemap_urls()))


def submit(urls):
    for i in range(0, len(urls), 10000):   # giới hạn của IndexNow cho một lần gửi
        body = json.dumps({'host': HOST, 'key': KEY, 'keyLocation': 'https://%s/%s.txt' % (HOST, KEY),
                           'urlList': urls[i:i + 10000]}).encode()
        req = urllib.request.Request('https://api.indexnow.org/indexnow', data=body,
                                     headers={'Content-Type': 'application/json; charset=utf-8'})
        with urllib.request.urlopen(req, timeout=60) as r:
            print('IndexNow:', r.status, len(urls[i:i + 10000]), 'địa chỉ')


def main(argv):
    dry = '--dry' in argv
    if '--all' in argv:
        urls = sitemap_urls()
    elif '--changed' in argv:
        i = argv.index('--changed')
        urls = changed_urls(argv[i + 1], argv[i + 2])
    else:
        sys.exit('Cần --all hoặc --changed <cũ> <mới>')
    print(len(urls), 'địa chỉ')
    if urls and not dry:
        submit(urls)


if __name__ == '__main__':
    main(sys.argv[1:])
