# Danh sách chỗ thiếu dấu cách đã sửa kỹ thuật

Dùng để báo cáo minh bạch cho Tỳ khưu Indacanda (quy tắc Sư dặn 20/12/2026).

**Quy tắc.** Khi gặp chỗ thiếu dấu cách rõ ràng do gõ dính chữ (chữ thường, dấu câu, chữ hoa liền nhau), kho thêm đúng một dấu cách vào bản JSON; không đổi chữ nào. Tệp HTML gốc trong `source/` giữ nguyên để đối chiếu. Mỗi chỗ sửa ghi ở `translation.fixes` của bài, ở bảng này và ở mục "Nhật ký nạp" của `LICENSE-NOTE.md`. Chỗ nào không chắc là lỗi gõ thì không sửa, ghi riêng và hỏi người dịch qua Sư.

Kiểm: `python3 tools/tamtang_space_fixes.py check <bài.json>` (báo lỗi nếu còn chỗ nghi mà chưa ghi). Bảng này do `report` sinh ra từ dữ liệu.

| Bài | Khối | Nguồn | Trước | Sau | Ngày sửa |
|---|---|---|---|---|---|
| bu-vb-2-2 | 74 | https://www.tamtangpaliviet.net/VHoc/01/01_02.htm#02.2.1 | `tội dukkaṭa.Vị khởi` | `tội dukkaṭa. Vị khởi` | 2026-12-20 |
| bu-vb-3-8 | 55 | https://www.tamtangpaliviet.net/VHoc/01/01_06.htm#03.8 | `trong sạch.Có sự` | `trong sạch. Có sự` | 2026-12-20 |
| bu-vb-6-2-2 | 2 | https://www.tamtangpaliviet.net/VHoc/02/02_02.html# | `nói ai?Ngươi nói` | `nói ai? Ngươi nói` | 2026-12-20 |
| bu-vb-ay2 | 14 | https://www.tamtangpaliviet.net/VHoc/01/01_07.htm#04.2 | `đối với tai.Kín đáo` | `đối với tai. Kín đáo` | 2026-12-20 |
| bu-vb-2-1 | 142 | https://www.tamtangpaliviet.net/VHoc/01/01_01.htm#01.1 | `đang say sưa ...bị điên ...` | `đang say sưa ... bị điên ...` | 2026-12-24 |
| bu-vb-2-3 | 17 | https://www.tamtangpaliviet.net/VHoc/01/01_03.htm#02.3.1 | `“ Quán xét về vô thường` | `“Quán xét về vô thường` | 2026-12-24 |
| bu-vb-2-3 | 104 | https://www.tamtangpaliviet.net/VHoc/01/01_03.htm#02.3.1 | `thullaccaya.”(7)` | `thullaccaya.” (7)` | 2026-12-24 |
| bu-vb-2-4 | 198 | https://www.tamtangpaliviet.net/VHoc/01/01_03.htm#02.4.1 | `“ Trú xá` | `“Trú xá` | 2026-12-24 |
| bu-vb-3-1 | 144 | https://www.tamtangpaliviet.net/VHoc/01/01_04.htm#03.1.1 | `gắng sức,không` | `gắng sức, không` | 2026-12-24 |
| bu-vb-3-9 | 44 | https://www.tamtangpaliviet.net/VHoc/01/01_06.htm#03.9 | `Sa-môn,ngươi` | `Sa-môn, ngươi` | 2026-12-24 |
| kn-ud-5-7 | 2 | https://www.tamtangpaliviet.net/VHoc/28/Kh_04.htm#05 | `ông Anāthapiṇḍika.Vào lúc` | `ông Anāthapiṇḍika. Vào lúc` | 2026-12-23 |
