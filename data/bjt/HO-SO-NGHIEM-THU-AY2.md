# Hồ sơ nghiệm thu: kế hoạch nạp BJT và bài mẫu Aniyata 2 (22/12/2026)

## Kế hoạch (bản đầy đủ: `PLAN-nap-bjt.md` (lưu ở kho docs))
- **Kéo bản gốc:** `tools/bjt_sync.py` chép nguyên byte 10 tệp trong `SCOPE.txt` vào `source/`, ghi `MANIFEST.json`.
- **Cập nhật định kỳ:** `bjt-sync.yml`, thứ Hai 04:17 giờ Việt Nam; tệp đổi thì mở PR nháp, không tự gộp.
- **Chuyển chữ:** `bjt-translit-v1`, ánh xạ 1–1 bằng máy, không AI, ං → ṃ, không viết hoa, không sửa chữ. Hai dấu ngoài Pāli trong hai chú thích chuyển thành æ, ē và đã ghi ở `REPORTS.md`.
- **Lỗi nguồn:** ghi `REPORTS.md`, báo GitHub issues. 12 chỗ ở issue #185; lúc lập hồ sơ chưa thấy người giữ nguồn trả lời.
- **Nhãn nguồn:** Buddha Jayanti Tripitaka (BJT), tipitaka.lk và pitaka.lk, kèm commit nguồn. Giấy phép CC BY-ND 4.0. Đã gửi thư báo trước cho Path Nirvana ngày 22/12/2026.

## Bài mẫu Aniyata 2
| Mục | Kết quả |
|---|---|
| Văn bản | `sample/bu-vb-ay2.bjt.json`, 34 mục, trang 490–496 |
| Xếp theo bản Việt | `align/bu-vb-ay2.json`, 38 hàng (35 hàng có chữ Pāli, 3 hàng là dấu ngăn), Sư và Gemini đã rà 21/12 |
| Đối chiếu ba lớp | `../concordance/bu-vb-ay2.md` (để đọc) và `.json` (cho máy) |
| So với Mahāsaṅgīti | 31 chỗ khác, đã phân loại ở `REPORT-P1.md`; không chỗ nào bị sửa |
| Lời Việt | Của Tỳ khưu Indacanda, không đổi |
| Trên trang | `site/vi/vinaya/bu-vb-ay2.html`, BJT là bản mặc định (PR #39, Sư duyệt 22/12) |

## Kiểm lại ngày 22/12/2026
- Bộ kiểm thử trong `tools/` đạt.
- 10 tệp gốc khớp sha256 trong `MANIFEST.json`; commit `0e53332d` vẫn là đầu kho nguồn.
- `bjt-sync.yml` chạy tay lần đầu, đạt; nguồn không đổi.
- 22 tệp HTML gốc Tạng Luật tập 1–3 (PR #21) khớp sha256.

## Chờ Sư và Gemini
1. Đã chốt 22/12/2026: giữ nguyên trang đọc thử `bu-vb-ay2.html` (có `noindex`); chưa mở thêm bài BJT nào khác cho tới khi có lệnh mới.
2. Nạp đại trà tập 1–3: dựng chữ La-tinh và xếp hàng cho các bài còn lại (chưa làm); tách sang bước sau khi gộp PR #44.
