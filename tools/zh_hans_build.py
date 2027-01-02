# Sinh bản Giản thể (zh-Hans) từ bản Phồn thể (zh-Hant) đã viết tay: chỉ bước phụ này dùng OpenCC, và chỉ cho cặp zh-hant -> zh-hans.
# Đầu vào:  data/i18n/zh-hant/memory.json, site/assets/i18n/zh-hant.json, site/assets/i18n/pali/zh-hant.json
# Đầu ra:   data/i18n/zh-hans/memory.json, site/assets/i18n/zh-hans.json (đã commit; người đọc không tải thêm gì, OpenCC chỉ chạy lúc dựng)
# Từ cần dịch khác với bảng chuyển chuẩn ghi ở data/i18n/zh-hans-overrides.json (cụm Phồn thể -> cụm Giản thể, áp dụng trước OpenCC).
# Chạy: python3 tools/zh_hans_build.py (ghi lại), thêm --check để chỉ so. Cần: pip install opencc-python-reimplemented
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data', 'i18n')
UI = os.path.join(ROOT, 'site', 'assets', 'i18n')
CONFIG = 'tw2sp'  # chữ Phồn thể (Đài Loan) sang chữ Giản thể kèm từ ngữ thông dụng ở đại lục


def converter():
    try:
        from opencc import OpenCC
    except ImportError:
        raise SystemExit('Thiếu OpenCC: pip install opencc-python-reimplemented')
    cc = OpenCC(CONFIG)
    with open(os.path.join(DATA, 'zh-hans-overrides.json'), encoding='utf-8') as f:
        overrides = json.load(f)['phrases']

    def conv(text):
        marks = {}
        for i, (a, b) in enumerate(sorted(overrides.items(), key=lambda kv: -len(kv[0]))):
            token = '\u0001%d\u0001' % i
            if a in text:
                text = text.replace(a, token)
                marks[token] = b
        text = cc.convert(text)
        for token, b in marks.items():
            text = text.replace(token, b)
        return text
    return conv


def walk(obj, conv):
    if isinstance(obj, str):
        return conv(obj)
    if isinstance(obj, list):
        return [walk(x, conv) for x in obj]
    if isinstance(obj, dict):
        return {k: walk(v, conv) for k, v in obj.items()}
    return obj


def dump(path, obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + '\n'


def main():
    conv, stale = converter(), []
    with open(os.path.join(DATA, 'zh-hant', 'memory.json'), encoding='utf-8') as f:
        mem = json.load(f)
    # Khoá (câu tiếng Anh) và danh sách giữ nguyên không đổi; chỉ giá trị dịch đổi sang Giản thể
    jobs = [(os.path.join(DATA, 'zh-hans', 'memory.json'), {'keep': mem['keep'], 't': walk(mem['t'], conv)})]
    with open(os.path.join(UI, 'zh-hant.json'), encoding='utf-8') as f:
        jobs.append((os.path.join(UI, 'zh-hans.json'), walk(json.load(f), conv)))
    with open(os.path.join(UI, 'pali', 'zh-hant.json'), encoding='utf-8') as f:   # nhãn trang tĩnh /pali/
        jobs.append((os.path.join(UI, 'pali', 'zh-hans.json'), walk(json.load(f), conv)))
    for path, obj in jobs:
        text = dump(path, obj)
        old = open(path, encoding='utf-8').read() if os.path.exists(path) else None
        if old != text:
            stale.append(os.path.relpath(path, ROOT))
            if '--check' not in sys.argv:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(text)
    if '--check' in sys.argv and stale:
        raise SystemExit('Bản Giản thể chưa khớp bản Phồn thể (%s): chạy python3 tools/zh_hans_build.py' % ', '.join(stale))
    print('Giản thể: %s' % ('đã ghi lại ' + ', '.join(stale) if stale else 'khớp'))


if __name__ == '__main__':
    main()
