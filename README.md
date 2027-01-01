# Tipiṭaka · Tàng kinh các Trưởng lão bộ

Mã nguồn và dữ liệu của **Tàng kinh các Trưởng lão bộ** (tipitaka.dhammaware.org), thành viên của DhammaWare: Tipiṭaka Pāli của Theravāda, kèm bản dịch tiếng Việt, đọc trên web.

Source and data for the Theravāda Pāli Tipiṭaka reader at tipitaka.dhammaware.org, a DhammaWare project: Pāli text with Vietnamese translation, as a static website.

## Cấu trúc / Layout

| Thư mục | Nội dung |
|---|---|
| `site/` | Website tĩnh (HTML, CSS, JS, phông) do máy dựng |
| `data/bjt/`, `data/pali/bjt/` | Pāli theo ấn bản Buddha Jayanti (BJT), chuyển tự Sinhala sang La-tinh bằng bảng ánh xạ cố định |
| `data/pali/ms/` | Pāli theo Mahāsaṅgīti (Kết tập lần thứ sáu), qua SuttaCentral |
| `data/tamtangpaliviet/` | Bản dịch Việt của Tỳ khưu Indacanda: Tạng Luật và một số bộ thuộc Tiểu Bộ. Bản gốc tải về không nằm trong kho này |
| `tools/` | Công cụ nạp dữ liệu, dựng trang và kiểm thử (Python 3, Node) |
| `.github/workflows/` | Đồng bộ BJT hằng tuần và kiểm thử |

Trang đã mở cho máy tìm kiếm (`site/sitemap.xml`, dựng bằng `tools/sitemap_build.py`); bản giao diện máy dịch (th, si, my, km, lo) còn `noindex`. Đang xây dựng.

## Kiểm thử / Tests

Chạy từ gốc kho, ví dụ: `python3 -I tools/test_bjt_translit_v2.py`, `python3 -I tools/test_search_index.py`, `node tools/test_search.mjs`. Danh sách kiểm thử chạy tự động: `.github/workflows/bjt-tests.yml`.

Báo cáo gửi người dịch không nằm trong kho. Muốn dựng hoặc kiểm lại: đặt `TIPITAKA_REPORT_DIR` vào thư mục chứa chúng (xem đầu `tools/tamtang_indacanda_report.py`); không đặt thì bước kiểm báo "BỎ QUA".

## Giấy phép / Licence

- Mã nguồn: PolyForm Noncommercial 1.0.0, xem `LICENSE`.
- Văn bản, dữ liệu, phông, ảnh: giữ điều khoản của từng nguồn, xem `NOTICE.md` và `LICENSE-NOTE.md` trong từng thư mục dữ liệu. Dữ liệu BJT là CC BY-ND 4.0 (không được sửa lời kinh), không nằm dưới `LICENSE`.

Copyright © 2026 Devamanussānaṃ.
