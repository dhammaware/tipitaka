#!/usr/bin/env python3
"""Chuyển cảo bản Thắng Pháp tiếng Việt (PDF) thành JSON theo khối.

Tệp PDF gốc không nằm trong kho; truyền thư mục chứa chúng:
    python3 tools/vi_abhidhamma_extract.py <thư mục PDF>
Cần pdfplumber. Chỉ lấy phần chính văn; chữ giữ nguyên, không sửa lỗi gõ.
"""
import collections
import hashlib
import json
import re
import sys
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "vi-abhidhamma" / "tinh-su-draft"

# mã tệp: (mã bộ, tên tệp PDF, các khoảng trang chính văn)
PARTS = {
    "dhs": ("dhs", "1-Abhi-Phap_Tu.pdf", [(7, 220)]),
    "vbh": ("vbh", "2-Abhi-Phan_Tich.pdf", [(9, 342)]),
    "dhk": ("dhk", "3-4-Abhi-Nguyen_Chat_Ngu_va_Nhan_Che_Dinh.pdf", [(7, 56)]),
    "pug": ("pug", "3-4-Abhi-Nguyen_Chat_Ngu_va_Nhan_Che_Dinh.pdf", [(59, 109)]),
    "kvu": ("kvu", "5-Abhi-Ngu_Tong.pdf", [(15, 447)]),
    "yam": ("yam", "6-Abhi-Song_Doi.pdf", [(7, 396), (399, 680)]),
    "pat-1-2": ("pat", "7-Abhi-Vi_Tri-12.pdf", [(7, 582)]),
    "pat-3-4": ("pat", "7-Abhi-Vi_Tri-34.pdf", [(9, 472)]),
    "pat-5-6": ("pat", "7-Abhi-Vi_Tri-56.pdf", [(47, 770)]),
}

# Dấu đầu dòng và hoa văn dùng phông Symbol, Wingdings: đổi sang ký tự Unicode tương đương
GLYPHS = str.maketrans({"\uf02a": "∗", "\uf02b": "+", "\uf02d": "−", "\uf076": "❖",
                        "\uf067": "❧", "\uf068": "❧", "\uf0f6": "❖"})
SUPERSCRIPT = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
NUMBER_ONLY = re.compile(r"^(\[?\d{1,4}\]?)\s*\.$")
LIST_START = re.compile(r"^(∗|\+|−|-|–|•|❖|\d{1,4}\s*[\.\)]|[a-zđ]\)|[IVX]+[\.\-])")


def clean(text):
    return unicodedata.normalize("NFC", text.translate(GLYPHS)).strip()


def read_lines(pdf_path, ranges):
    """Đọc các dòng chính văn, bỏ đầu trang (dòng nằm trên mép 45pt)."""
    import pdfplumber
    lines = []
    with pdfplumber.open(pdf_path) as pdf:
        for first, last in ranges:
            for number in range(first, last + 1):
                page = pdf.pages[number - 1]
                for raw in page.extract_text_lines(layout=False, return_chars=True):
                    chars = [c for c in raw["chars"] if c["text"].strip()]
                    if not chars or raw["top"] < 45:
                        continue
                    size = collections.Counter(round(c["size"], 1) for c in chars).most_common(1)[0][0]
                    text = raw["text"]
                    # Số chú thích viết nhỏ lên cao: đổi sang chữ số mũ để không dính vào lời văn
                    if any(c["size"] < size - 3 and c["text"].isdigit() for c in chars):
                        pieces = [c["text"].translate(SUPERSCRIPT) if c["size"] < size - 3 and c["text"].isdigit()
                                  else c["text"] for c in raw["chars"]]
                        marks = [p for p, c in zip(pieces, raw["chars"]) if p != c["text"]]
                        for mark in marks:
                            digit = str("⁰¹²³⁴⁵⁶⁷⁸⁹".index(mark))
                            text = re.sub(r"(?<=\D)" + digit + r"(?!\d)", mark, text, count=1)
                    fonts = collections.Counter(c["fontname"].split("+")[-1] for c in chars).most_common(1)[0][0]
                    lines.append({"page": number, "x0": raw["x0"], "x1": raw["x1"], "top": raw["top"],
                                  "size": size, "bold": "Bold" in fonts, "italic": "Italic" in fonts,
                                  "text": clean(text), "width": page.width})
                page.close()
    return lines


def classify(line):
    if line["size"] <= 10.7 and line["top"] > 500:
        return "footnote"
    middle = (line["x0"] + line["x1"]) / 2
    if line["x0"] > 95 and abs(middle - line["width"] / 2) < 16:
        return "centered"
    if LIST_START.match(line["text"]):
        return "item"
    if line["bold"] and line["x0"] < 95:
        return "heading"
    return "para"


def wraps(previous, line, margin):
    """Đoạn không canh đều: dòng gần lề, chưa hết câu, dòng sau mở bằng chữ thường hay ngoặc."""
    return (previous["x1"] >= margin - 70 and not previous["text"].endswith((".", "?", "!", ":", ";"))
            and (line["text"][0].islower() or line["text"][0] == "("))


def build_blocks(lines):
    """Gộp dòng thành khối: dòng trước chạm lề phải (canh đều) thì dòng sau là phần nối tiếp."""
    margin = collections.Counter(round(l["x1"]) for l in lines if l["x1"] > 400).most_common(1)[0][0] - 4
    blocks, previous, number = [], None, None

    def flush_number():
        nonlocal number
        if number:
            blocks.append({"type": "number", "text": number[0], "page": number[1]})
            number = None

    for line in lines:
        kind = classify(line)
        alone = NUMBER_ONLY.match(line["text"])
        if alone and kind != "footnote":
            flush_number()
            number, previous = (line["text"], line["page"]), None
            continue
        joins = (
            previous is not None and number is None and (previous["x1"] >= margin or wraps(previous, line, margin))
            and (kind == "footnote") == (blocks[-1]["type"] == "footnote")
            and abs(line["size"] - previous["size"]) < 0.6 and line["bold"] == previous["bold"]
            and not (kind == "item" or (kind == "footnote" and line["text"][0].isdigit()))
            and line["page"] - previous["page"] <= 1
        )
        if joins:
            blocks[-1]["text"] += " " + line["text"]
        else:
            block = {"type": kind, "text": line["text"], "page": line["page"]}
            if number:
                block["n"], number = number[0], None
            if kind in ("para", "item", "heading"):
                block["indent"] = round(line["x0"])
            if line["italic"]:
                block["italic"] = True
            blocks.append(block)
        previous = line
    flush_number()
    return blocks


def squeeze(text):
    return re.sub(r"\s+", "", text)


def convert(job):
    part, source_dir = job
    book, name, ranges = PARTS[part]
    pdf_path = Path(source_dir) / name
    lines = read_lines(pdf_path, ranges)
    blocks = build_blocks(lines)
    # Kiểm không mất chữ: ghép mọi khối phải đúng bằng ghép mọi dòng
    before = squeeze("".join(l["text"] for l in lines))
    after = squeeze("".join(b.get("n", "") + b["text"] for b in blocks))
    if before != after:
        raise SystemExit(f"{part}: chữ sau khi gộp khối khác chữ đọc từ PDF")
    data = {
        "schema": 1, "id": part, "book": book, "edition": "tinh-su-draft",
        "source": {"file": name, "sha256": hashlib.sha256(pdf_path.read_bytes()).hexdigest(),
                   "pdf_pages": [list(r) for r in ranges]},
        "blocks": blocks,
    }
    target = OUT / f"{part}.json"
    target.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    return part, len(blocks), len(before), target.stat().st_size


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for row in pool.map(convert, [(part, sys.argv[1]) for part in PARTS]):
            print(*row)


if __name__ == "__main__":
    main()
