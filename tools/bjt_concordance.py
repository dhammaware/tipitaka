# Dựng bảng đối chiếu ba lớp (BJT, Mahāsaṅgīti, bản Việt) cho một bài đã xếp hàng.
# Không xếp lại, không sửa chữ: chỉ đọc tệp xếp đã rà (data/bjt/align) và mã đoạn Mahāsaṅgīti đã ghép của bản Việt.
# Dùng: python3 tools/bjt_concordance.py [bu-vb-ay2]
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return json.load(f)


def build(text_id):
    vi = load('data/tamtangpaliviet/vinaya/%s.json' % text_id)
    align = load('data/bjt/align/%s.json' % text_id)
    bjt = load(align['bjt'])
    ms = load('data/tamtangpaliviet/pali/%s.json' % vi['pali_source']['id'])
    if bjt['source']['commit'] != align['source_commit']:
        raise SystemExit('mã commit của tệp xếp và tệp bài BJT không khớp')
    if ms['source_commit'] != vi['pali_source']['source_commit']:
        raise SystemExit('mã commit Mahāsaṅgīti không khớp')
    blocks = bjt['blocks']
    words = [b['latin'].split() for b in blocks]
    used = [0] * len(blocks)
    rows, texts = [], []
    for unit in vi['units']:
        parts, chunks = [], []
        for i, count, short_hash in align['rows'].get('k%d' % unit['n'], []):
            if not blocks[i]['content_hash'].startswith(short_hash):
                raise SystemExit('hàng k%d không khớp mục nguồn %d' % (unit['n'], i))
            chunk = words[i][used[i]:used[i] + count]
            if len(chunk) != count:
                raise SystemExit('hàng k%d lấy quá số chữ của mục %d' % (unit['n'], i))
            pos = blocks[i]['source_pos']
            parts.append({'page': pos['page'], 'entry': pos['entry'], 'first_word': used[i],
                          'words': count, 'content_hash': blocks[i]['content_hash']})
            chunks.append(' '.join(chunk))
            used[i] += count
        ids = unit.get('pali_ids', [])
        rows.append({'k': unit['n'], 'para_no': unit.get('para_no'), 'bjt': parts, 'ms': ids, 'vi_unit': unit['n']})
        ms_text = ' '.join(' '.join(ms['segments'][s].split()) for s in ids if ms['segments'].get(s, '').strip())
        texts.append((unit['n'], ' '.join(chunks), ms_text, unit['vi']))
    if used != [len(w) for w in words]:
        raise SystemExit('còn chữ BJT chưa được xếp')
    table = {
        'schema_version': 1,
        'text_id': text_id,
        'layers': {
            'bjt': {'file': align['bjt'], 'source_commit': align['source_commit']},
            'ms': {'file': 'data/tamtangpaliviet/pali/%s.json' % ms['id'], 'source_commit': ms['source_commit']},
            'vi': {'file': 'data/tamtangpaliviet/vinaya/%s.json' % text_id},
        },
        'rows': rows,
    }
    return table, texts


def markdown(text_id, texts):
    def cell(s):
        return s.replace('|', '\\|').replace('\n', ' ') or '—'
    out = ['# Đối chiếu ba lớp: %s' % text_id, '',
           'Tệp do `tools/bjt_concordance.py` sinh ra, không sửa tay. BJT: Buddha Jayanti Tripitaka, theo tipitaka.lk và pitaka.lk '
           '(Path Nirvana), chuyển máy móc từ chữ Sinhala. Mahāsaṅgīti: SuttaCentral. Lời Việt: Tỳ khưu Indacanda, giữ nguyên văn.', '',
           '| Hàng | BJT | Mahāsaṅgīti | Việt |', '|---|---|---|---|']
    out += ['| %d | %s | %s | %s |' % (k, cell(b), cell(m), cell(v)) for k, b, m, v in texts]
    return '\n'.join(out) + '\n'


def outputs(text_id):
    table, texts = build(text_id)
    return {
        'data/concordance/%s.json' % text_id: json.dumps(table, ensure_ascii=False, indent=1) + '\n',
        'data/concordance/%s.md' % text_id: markdown(text_id, texts),
    }


if __name__ == '__main__':
    for path, content in outputs(sys.argv[1] if len(sys.argv) > 1 else 'bu-vb-ay2').items():
        with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
            f.write(content)
        print('đã ghi', path)
