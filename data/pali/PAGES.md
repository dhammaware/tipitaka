# Tệp kê trang và mã bài cho /pali/

Sư và Gemini duyệt cách gộp ngày 24/12/2026. Công cụ: `tools/pali_page_manifest.py`. Văn bản đã nạp: `ms/`, `bjt/` (xem `MANIFEST.json` ở từng thư mục).

## Hai lớp
- `pages-bjt.json`, `pages-ms.json`: trang nào chứa bài nào. **Chốt một lần.** Mã trang và mã bài là địa chỉ, không đổi khi nguồn sửa chữ. Kiểm thử khoá bằng mã băm.
- `units-bjt.json`, `units-ms.json`: bài bắt đầu ở đâu trong nguồn. Làm mới được khi đổi commit nguồn (`refresh`). Nguồn thêm, mất hay đổi thứ tự bài thì công cụ dừng, chờ người quyết. `units-bjt.json` kèm SHA-256 của 190 tệp gốc BJT, vì tệp gốc không chép vào kho.

## Quy tắc chia trang
Dung lượng là byte HTML ước lượng, chữ La-tinh, gồm khung trang.
1. Bài dưới 16 KB là bài ngắn, gộp với bài ngắn liền kề **cùng phẩm**, quanh 60 KB mỗi trang. Không trang nào vắt qua hai phẩm.
2. Bài từ 16 KB trở lên đứng riêng một trang.
3. Trang quá 250 KB thì tách ở tựa mục sẵn có. Tựa quá thưa thì dùng dòng canh giữa hoặc cắt ngay sau dòng kết "… niṭṭhitaṃ".

| Tạng | Trang BJT | Trang Mahāsaṅgīti |
|---|---|---|
| Luật | 163 | 160 |
| Kinh | 1.052 | 1.283 |
| Thắng Pháp | 361 | 278 |
| **Cộng** | **1.576** | **1.721** |

BJT có 8.355 bài, Mahāsaṅgīti có 8.448 bài. Cộng 705 tệp hiện có của trang: 4.002 tệp, 20.0% trần 20.000 tệp của Cloudflare Pages.

## Tạng Thắng Pháp: dựng theo đợt
Đã nạp đủ 7 bộ, trang dựng theo ba đợt (Sư chốt 25/12/2026): đợt 1 Dhammasaṅgaṇī, Vibhaṅga, Dhātukathā, Puggalapaññatti (94 trang, 284 bài, `books` của `ap` trong `pali_build_pages.py`); đợt 2 Kathāvatthu, Yamaka; đợt 3 Paṭṭhāna. Thứ tự sách ở mục lục là thứ tự truyền thống, khai ở `books`; tệp kê giữ nguyên.

## Địa chỉ
- Trang: `/pali/<bjt|ms>/<vinaya|sutta|abhidhamma>/<mã trang>`. Mã trang là mã bài đầu của trang.
- Neo: mỗi bài một neo bằng mã bài, ví dụ `/pali/ms/sutta/sn1.1#sn1.3`.
- Bài dài tách nhiều trang: `<mã bài>`, `<mã bài>--2`, `<mã bài>--3`.
- Mã bài theo mã sẵn có của từng nguồn; hai ấn bản nối nhau qua bảng ghép riêng (làm sau).

## Ranh giới bài ở BJT
Lấy theo mục lục của nguồn (`tree.json`), có dời ở vài chỗ mục lục trỏ lệch một hai dòng: tựa phẩm và số bài đứng riêng dòng ("6. 1. 2.") đi với bài sau; dòng kết "… niṭṭhitaṃ" ở lại bài trước. Ở Sekhiya (`vp-pct-1-3-…`), nguồn in tên điều ở cuối ("dutiyasikkhāpadaṃ." đứng sau lời kinh 8. 1. 2.) và mục lục trỏ vào dòng ấy; bài lấy từ dòng số đứng trước. Ở 14 bài Thắng Pháp, mục lục trỏ vào dòng kết của bài trước mà dòng ấy không có chữ niṭṭhita ("anusayavāre anulomaṃ."); các bài ấy lấy từ dòng kế, danh sách ở `LATE_START_UNITS`. Pháp Cú ở BJT chỉ chia tới phẩm; neo từng kệ lấy theo số kệ khi dựng trang.
