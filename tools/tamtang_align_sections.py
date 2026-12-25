# Ghép nháp theo phần cho bài mẫu Aniyata 2: chỉ ghi tham chiếu, không đụng lời dịch (`vi`).
# Dùng: python3 tools/tamtang_align_sections.py <tệp Pāli bilara> <tệp JSON bài>
# Bảng ranh giới: phần 0, 1, 3 do TK1 đề xuất; điều 2 (khối 29, 30) và phần 2 do người đối chiếu chốt 20/12/2026.
# Mọi cặp vẫn checked = false cho tới khi người đối chiếu duyệt từng cặp.
import json, sys

PALI, DOC = sys.argv[1], sys.argv[2]
pali = json.load(open(PALI, encoding='utf-8'))
PID = 'pli-tv-bu-vb-ay2'
order = [k for k, v in pali.items() if v.strip()]  # bỏ dòng tiêu đề rỗng, giữ thứ tự tệp

def rng(a, b):
    ka, kb = '%s:%s' % (PID, a), '%s:%s' % (PID, b)
    return order[order.index(ka):order.index(kb) + 1]

# (khối Việt n) -> (phần, khoảng câu Pāli | None). None = chỉ ghi phần, chưa ghép từng câu.
TABLE = {
    1: (0, ('0.4', '0.4')),
    2: (1, ('1.1', '1.8')), 3: (1, ('1.9', '1.18')), 4: (1, ('1.19.1', '1.24')),
    29: (3, ('3.1', '3.4')), 30: (3, ('3.5', '3.8')),
    31: (3, ('3.9', '3.9')), 32: (3, 'sep'),
    33: (3, ('3.10', '3.19')), 34: (3, 'sep'),
    35: (3, ('3.20', '3.20')), 36: (3, ('3.21', '3.24')),
    37: (3, ('3.25', '3.25')), 38: (3, 'sep'),
    # Phần 2: người đối chiếu chốt ngày 20/12/2026 (Sư và Gemini)
    5: (2, ('2.1.1', '2.1.2')), 6: (2, ('2.1.3', '2.1.4')), 7: (2, ('2.1.5', '2.1.6')),
    8: (2, ('2.1.7', '2.1.8')), 9: (2, ('2.1.9', '2.1.10')), 10: (2, ('2.1.11', '2.1.12')),
    11: (2, ('2.1.13', '2.1.14')), 12: (2, ('2.1.15', '2.1.16')), 13: (2, ('2.1.17', '2.1.18')),
    14: (2, ('2.1.19', '2.1.24')), 15: (2, ('2.1.25', '2.1.28')), 16: (2, ('2.1.29', '2.1.30')),
    17: (2, ('2.1.31', '2.1.32')), 18: (2, ('2.1.33', '2.1.34')),
    19: (2, ('2.2.1', '2.2.3')), 20: (2, ('2.2.4', '2.2.6')), 21: (2, ('2.2.7', '2.2.15')),
    22: (2, ('2.2.16', '2.2.24')), 23: (2, ('2.2.25', '2.2.36')), 24: (2, ('2.2.37', '2.2.45')),
    25: (2, ('2.2.46', '2.2.52')), 26: (2, ('2.2.53', '2.2.59')), 27: (2, ('2.2.60', '2.2.61')),
    28: (2, ('2.2.62', '2.2.63')),
}
SECTIONS = [
    {'section': 0, 'label': 'tiêu đề', 'pali_range': ['0.1', '0.4'], 'vi_units': [1]},
    {'section': 1, 'label': 'duyên khởi và câu điều học', 'pali_range': ['1.1', '1.24'], 'vi_units': [2, 3, 4]},
    {'section': 2, 'label': 'giải từ và các trường hợp tố cáo', 'pali_range': ['2.1.1', '2.2.63'], 'vi_units': list(range(5, 29))},
    {'section': 3, 'label': 'phán định, đọc tụng, tóm lược, kết', 'pali_range': ['3.1', '3.25'], 'vi_units': list(range(29, 39))},
]
doc = json.load(open(DOC, encoding='utf-8'))
doc['schema'] = 2
doc['status'] = 'draft'  # draft | aligned | verified; trang công bố chỉ hiện ghép khi verified
doc['sections'] = SECTIONS
for u in doc['units']:
    n = u['n']
    sec, r = TABLE.get(n, (2, None))
    if n in range(5, 29): sec = 2
    u['section'] = sec
    al = {'method': 'auto', 'level': 'section', 'checked': False, 'reviewer': None, 'checked_at': None}
    ids = []
    if r == 'sep':
        al['method'] = 'none'; al['level'] = 'none'
    elif r is not None:
        ids = rng(*r); al['level'] = 'range'
    u['pali_ids'] = ids
    u['align'] = al
json.dump(doc, open(DOC, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(DOC, 'a').write('\n')
print('ghép từng khoảng:', sum(1 for u in doc['units'] if u['align']['level'] == 'range'),
      '| chỉ theo phần:', sum(1 for u in doc['units'] if u['align']['level'] == 'section'),
      '| không ghép:', sum(1 for u in doc['units'] if u['align']['level'] == 'none'))
