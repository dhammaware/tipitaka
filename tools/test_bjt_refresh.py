# Giả lập nguồn đổi trên bản chép tạm của kho, kiểm mọi bài trong PUBLISH.txt: chỉ đổi commit, sửa một chữ, thêm một chữ,
# thêm và bớt trong cùng khối (số chữ giữ nguyên), đổi chữ trong khối được chia hàng, mất mã mục.
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bjt_page

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = 'f' * 40
IDS = sorted(t for t in bjt_page.published(ROOT) if not bjt_page.is_volume_text(t))      # tập 4 trở đi không đọc data/bjt/source/
assert {'bu-vb-ay2', 'bu-vb-5-2-1', 'bu-vb-5-2-4', 'bu-vb-5-2-10'} <= set(IDS), 'bài dùng để thử không còn được mở, xin chọn bài khác'


def read(root, path):
    with open(os.path.join(root, path), encoding='utf-8') as f:
        return f.read()


def pages(root):
    return {t: read(root, 'site/vi/vinaya/%s.html' % t) for t in IDS}


def data(root):
    out = {}
    for folder in ('data/bjt/align', 'data/bjt/batch', 'data/bjt/sample', 'data/concordance'):
        for name in os.listdir(os.path.join(root, folder)):
            out[folder + '/' + name] = read(root, folder + '/' + name)
    return out


def run(change, at=(490, 8), then=()):
    """Đổi một mục của nguồn, chạy bjt_refresh, rồi chạy các bộ kiểm thử trong then trên kết quả."""
    with tempfile.TemporaryDirectory() as td:
        for d in ('tools', 'data', 'site'):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(td, d))
        src = os.path.join(td, 'data/bjt/source/vp-prj-4.json')
        man = os.path.join(td, 'data/bjt/source/MANIFEST.json')
        if change is not None:
            doc = json.loads(read(td, src))
            entry = next(p for p in doc['pages'] if p['pageNum'] == at[0])['pali']['entries'][at[1]]
            text = change(entry['text'])
            assert text != entry['text'] or change is same, 'phép thử không đổi được chữ nào'
            entry['text'] = text
            with open(src, 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False)
            m = json.loads(read(td, man))
            m['source_commit'] = NEW
            with open(src, 'rb') as f:
                m['files']['vp-prj-4']['sha256'] = hashlib.sha256(f.read()).hexdigest()
            with open(man, 'w', encoding='utf-8') as f:
                json.dump(m, f)
        r = subprocess.run([sys.executable, '-I', os.path.join(td, 'tools/bjt_refresh.py')], capture_output=True, text=True)
        out = r.stdout + r.stderr
        assert 'Traceback' not in out, out
        for name in then:
            t = subprocess.run([sys.executable, '-I', os.path.join(td, 'tools', name)], capture_output=True, text=True)
            assert t.returncode == 0, (name, t.stdout + t.stderr)
        return r.returncode, out, pages(td), data(td)


def same(s):
    return s


before, kept = pages(ROOT), data(ROOT)

# Mỗi ca chạy trên một bản chép tạm riêng nên chạy song song được
# 1. nguồn không đổi: không ghi gì
def unchanged():
    code, out, now, files = run(None)
    assert code == 0 and now == before and files == kept, out


# 2. chỉ đổi commit: dữ liệu của mọi bài mang commit mới, trang giữ nguyên (trang không ghi mã commit), các bộ kiểm thử khác vẫn đạt
def commit_only():
    code, out, now, files = run(same, then=('test_bjt_align.py', 'test_bjt_concordance.py', 'test_bjt_publish.py'))
    assert code == 0 and 'Đã dựng lại %d bài' % len(IDS) in out, out
    for t in IDS:
        assert NEW in files['data/bjt/align/%s.json' % t] and now[t] == before[t], t


# 3. đổi chữ බුද්ධො thành බුද්ධා (cùng số chữ): chỉ đúng bài đó đổi chữ, bảng rà theo kịp
def one_word(text_id, at):
    code, out, now, _ = run(lambda s: s.replace('බුද්ධො', 'බුද්ධා', 1), at, then=('test_bjt_align.py', 'test_bjt_concordance.py'))
    assert code == 0 and text_id + ': chữ đổi ở 1 khối' in out, out
    assert 'buddhā bhagavā' in now[text_id] and 'buddhā bhagavā' not in before[text_id], text_id
    for t in set(IDS) - {text_id}:
        assert now[t] == before[t], t


# 4. các trường hợp phải dừng: không bài nào, không tệp nào bị đổi, lời báo nêu đúng bài
def swap_word(s):
    return s.replace('අධිප්පෙතො', 'බුද්ධො', 1)   # chữ không mang dấu ** in đậm


def move_word(s):
    return s.rsplit(' ', 1)[0].replace(' ', ' බුද්ධො ', 1)   # thêm một chữ, bớt một chữ


STOPS = (
        (lambda s: s + ' බුද්ධො', (490, 8), 'bu-vb-ay2', 'đổi cấu trúc'),
        (lambda s: s + ' බුද්ධො', (562, 2), 'bu-vb-5-2-4', 'đổi cấu trúc'),
        (move_word, (490, 8), 'bu-vb-ay2', 'thêm hoặc xoá'),
        (move_word, (554, 3), 'bu-vb-5-2-1', 'thêm hoặc xoá'),
        (swap_word, (492, 5), 'bu-vb-ay2', 'được chia 2 hàng'),
        (lambda s: s.replace('පරිබ්බාජකො', 'බුද්ධො', 1), (590, 0), 'bu-vb-5-2-10', 'được chia 2 hàng'),
        (lambda s: s.replace('5. 2. 4.', '5. 2. 5.'), (562, 0), '5. 2. 4.', 'có 0 lần'))


def must_stop(change, at, text_id, reason):
    code, out, now, files = run(change, at)
    assert code == 2 and text_id in out and reason in out, (text_id, reason, out)
    assert now == before and files == kept, text_id


with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
    jobs = [pool.submit(unchanged), pool.submit(commit_only)]
    jobs += [pool.submit(one_word, *c) for c in (('bu-vb-ay2', (490, 8)), ('bu-vb-5-2-1', (554, 3)))]
    jobs += [pool.submit(must_stop, *c) for c in STOPS]
    for job in jobs:
        job.result()   # lỗi của ca nào cũng được ném ra ở đây
print('ĐẠT (%d bài)' % len(IDS))
