# Hồ sơ nghiệm thu cổng P2 (mở rộng 10 tệp Luật tập 1–3)

Tệp do `tools/bjt_p2_report.py` sinh ra; chạy lại cho kết quả giống hệt. Nguồn `pathnirvana/tipitaka.lk`, commit `0e53332d94648a5a9a57c2cf54fa3dfd22556486`. Bảng chuyển chữ `bjt-translit-v1`, sha256 `aa0c16835f05149d87ad66a251a3ba2c2ea72a90dfeff45b88078eb878386c2d`.

Ba tệp đã có ở P1 (vp-prj, vp-prj-4, vp-pct-2) có sha256 y như lúc chép ở P1; bảy tệp còn lại là mới. Tất cả chép nguyên bản vào `data/bjt/source/` (10 tệp, `MANIFEST.json`).

## Bốn kiểm tra bắt buộc, trên cả 10 tệp (7914 chuỗi: mục và chú thích)

| Kiểm tra | Kết quả |
|---|---|
| (a) mọi ký tự Sinhala đều có trong bảng | ĐẠT, 0 ký tự lạ |
| (b) chuyển ngược khớp từng byte, theo từng đoạn chữ Sinhala liền | ĐẠT |
| (b2) tách dấu `{…}` `**` ở bản La-tinh bằng bản Sinhala đã tách dấu | ĐẠT, 7914 chuỗi |
| (c) số mục, thứ tự, chú thích, con trỏ chú thích giữ nguyên khi dựng toàn tệp | ĐẠT, 10/10 tệp |
| (d) đối chiếu với `@pnfo/pali-converter` (so chữ, bỏ qua chữ hoa và khoảng trắng) | ĐẠT, khớp 7911/7914 chuỗi; 3 chuỗi khác đều thuộc bất thường đã ghi ở `REPORTS.md` (xem dưới) |

### Khác biệt với thư viện tham chiếu (d)

Cả ba nằm ở chỗ nguồn có ký tự không thuộc chữ Pāli: ta giữ nguyên ký tự Sinhala ấy trong bản La-tinh (không đoán), thư viện của họ tự đổi sang chữ La-tinh hoặc đổi hoa.

- `vp-pct-2 p8/fn2`: của ta `2. apekakhavæ  – __sī1__, sīmu1` | của họ `2. Apekakhavැ – __sī1__, sīmu1`
- `vp-pct-2 p36/fn1`: của ta `1. gavēsanto – machasaṃ` | của họ `1. Gavesanto – machasaṃ`
- `vp-prj-3-4 p394/e0`: của ta `9. bhikkhu samādisitvā pakkamati: “kuṭiṃ me karothāti. na ca samādisati, desitav` | của họ `9. Bhikkhu samādisitvā pakkamati: “Kuṭiṃ me karothāti. Na ca samādisati, desitav`

### (c) chi tiết từng tệp

| Tệp | Trang | Mục | Chú thích | Dấu `{…}` | Con trỏ | Hash khác nhau | Mục trùng hash | Đạt |
|---|---|---|---|---|---|---|---|---|
| vp-pct | 125 | 962 | 171 | 173 | 173 | 889 | 73 | có |
| vp-pct-1-1-5 | 106 | 861 | 115 | 115 | 115 | 789 | 72 | có |
| vp-pct-1-2 | 48 | 613 | 40 | 40 | 40 | 516 | 97 | có |
| vp-pct-2 | 66 | 499 | 100 | 100 | 100 | 420 | 79 | có |
| vp-pct-2-4 | 125 | 1314 | 154 | 154 | 154 | 949 | 365 | có |
| vp-prj | 75 | 471 | 177 | 193 | 193 | 465 | 6 | có |
| vp-prj-2-3 | 52 | 427 | 111 | 114 | 114 | 421 | 6 | có |
| vp-prj-3 | 37 | 378 | 56 | 62 | 62 | 370 | 8 | có |
| vp-prj-3-4 | 77 | 635 | 55 | 56 | 56 | 570 | 65 | có |
| vp-prj-4 | 79 | 705 | 70 | 72 | 72 | 634 | 71 | có |
| **Cộng** | 790 | 6865 | 1049 | 1079 | 1079 | 6023 | 842 | |

Mục trùng hash là mục có chữ Sinhala y hệt một mục khác trong cùng tệp (công thức lặp). Khóa nhận dạng khối là `source_pos` + `para_no`, không phải hash; ca thử ở `tools/test_bjt_extract.py` kiểm các mục trùng hash vẫn là khối riêng, không bị gộp. `content_hash` chỉ để phát hiện nội dung đổi khi đồng bộ định kỳ.

## Dung lượng dựng toàn bộ 10 tệp (trong bộ nhớ, chưa ghi vào kho)

| Chỉ số | Giá trị |
|---|---|
| Chữ Sinhala (byte) | 3259512 |
| Chữ La-tinh (byte) | 1593064 |
| JSON đủ hai chữ, dấu, chú thích (byte) | 7459161 |
| JSON nén gzip (byte) | 1096180 |

Cổng P2 chưa ghi JSON La-tinh đầy đủ của 10 tệp vào kho (chỉ chép bản gốc); việc ghi tệp La-tinh làm ở P3 khi dựng trang, hoặc khi Sư dặn.

## Bất thường của nguồn

Chi tiết 5 trường ở `REPORTS.md`; 12 chỗ, mỗi chỗ chỉ ghi, không sửa.

- chữ ngoài Sinhala trong nguồn, giữ nguyên: 9
- dấu nguyên âm ැ (U+0DD0) chỉ có trong chú thích, không dùng trong Pāli: 1
- dấu nguyên âm ේ (U+0DDA) chỉ có trong chú thích, không dùng trong Pāli: 1
- dấu ා (U+0DCF) lạc, không có phụ âm đứng trước; giữ nguyên chữ Sinhala: 1

## Báo lỗi cho Path Nirvana (đã gửi 21/12/2026)

- Nội dung issue (tiếng Anh, bảng lỗi) và email ngắn đã gửi: lưu ở kho docs, không nằm trong kho này.

Sư đã đăng issue https://github.com/pathnirvana/tipitaka.lk/issues/185 và gửi email; đường dẫn ghi ở cột Trạng thái của `REPORTS.md`.
