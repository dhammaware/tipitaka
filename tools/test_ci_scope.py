# Kiểm cách chọn phạm vi kiểm của CI.
from ci_scope import scope


def check(paths, heavy, leak, search, added=''):
    got = scope(paths, added)
    assert got == {'heavy': heavy, 'leak': leak, 'search': search}, (paths, got)


check(['site/_redirects', 'site/index.html'], False, False, False)
check(['site/assets/fonts.css'], False, False, False)
check(['data/i18n/th/memory.json', 'site/th/index.html'], False, False, True)
check(['site/si/index.html'], False, True, False, added='+<p>සිංහල</p>')
check(['site/assets/search.js'], False, False, True)
for path in ['data/pali/ms/x.json', 'data/bjt/PUBLISH.txt', 'tools/pali_build_pages.py', 'tools/test_bjt_publish.py',
             'site/pali/bjt/a.html', 'site/vi/sutta/dn/a.html', 'site/vi/vinaya/index.html', '.github/workflows/bjt-tests.yml', 'wrangler.jsonc']:
    check(['site/index.html', path], True, True, True)
check([], True, True, True)
print('ĐẠT: chọn phạm vi kiểm của CI')
