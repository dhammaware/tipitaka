# data/concordance: bảng đối chiếu

Nơi để bảng nối giữa các lớp đánh số: số bài của từng nguồn (ví dụ BJT `dn-1-1` ↔ SuttaCentral `dn1` ↔ số đoạn VRI/CSCD ↔ mã câu `dn1:1.1.1`). Mỗi bảng ghi nguồn và cách kiểm. Chỉ nối ở nơi ánh xạ chắc chắn; không đoán.

## Tệp hiện có
| Tệp | Nội dung | Cách kiểm |
|---|---|---|
| `vinaya-bjt-vi.json` | Neo BJT với bản Việt theo số đoạn, tiêu đề (bốn bài mẫu) | `tools/test_bjt_extract.py` |
| `bu-vb-ay2.json`, `bu-vb-ay2.md` | Ba lớp BJT, Mahāsaṅgīti, Việt theo 38 hàng của Aniyata 2; do `tools/bjt_concordance.py` dựng từ tệp xếp đã rà | `tools/test_bjt_concordance.py` |
| `sutta-bjt-sc.json` | Tương Ưng, Tăng Chi: mã bài BJT sang mã SuttaCentral `{mã BJT: [mã SC, mức]}`. Mức `text`: chữ hoặc tên và chữ khớp rõ, được dùng để gắn liên kết. Mức `order`: suy theo thứ tự, chưa được gắn liên kết. Bài không có trong bảng là chưa nối được. Do `tools/sutta_concordance.py` dựng từ `data/pali/` | `tools/test_sutta_concordance.py` |
