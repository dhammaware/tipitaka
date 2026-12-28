# data/pali/ms: nguồn và quyền sử dụng

## Nguồn
| Mục | Nội dung |
|---|---|
| Văn bản | Mahāsaṅgīti Tipiṭaka Buddhavasse 2500, bản Pāli chữ La-tinh; theo Kết tập lần thứ sáu, Miến Điện |
| Người biên tập và xuất bản | The M.L. Maniratana Bunnag Dhamma Society Fund, 2005; dựa trên bản số hoá Chaṭṭha Saṅgāyana của Vipassana Research Institute |
| Người chuyển sang dạng dữ liệu | Blake Walsh và Bhikkhu Sujato, cho SuttaCentral |
| Kho lấy về | `suttacentral/bilara-data`, nhánh `published`, thư mục `root/pli/ms` |
| Commit | `608381e63a2bfbcdaa81e2624ab7fa5fc39a8eb6` |
| Ngày lấy | 24/12/2026 (Trường Bộ, Trung Bộ); 27/12/2026 (Tương Ưng, Tăng Chi); 28/12/2026 (Tiểu Bộ, Tạng Luật, Tạng Thắng Pháp) |
| Tên ghi trên trang | "Mahāsaṅgīti · theo Kết tập lần thứ sáu, Miến Điện" (Sư chốt 24/12/2026) |

## Quyền: phạm vi công cộng
- Mục `scpub38` trong `_publication-v2.json` của kho nguồn ghi riêng cho văn bản này: Creative Commons Zero (CC0), hiến cho phạm vi công cộng; được chép, in lại, chuyển thể.
- Sư chốt 24/12/2026: trên trang ghi "phạm vi công cộng" (Public Domain Mark). Việc ghi công nguồn vẫn giữ đủ, dù giấy phép không bắt buộc.
- Cùng mục ấy có **lời thỉnh cầu**, không phải điều kiện pháp lý: xin dùng hợp với tinh thần cộng đồng Phật giáo, và xin đừng dùng văn bản này để huấn luyện AI hay làm công nghệ sinh ra từ AI. Kho này chỉ lưu chữ để đọc và tra cứu, không dùng để huấn luyện.

## Đã đổi gì
**Chỉ một ký tự: ṁ thành ṃ** (và Ṁ thành Ṃ), để cùng cách viết với phần còn lại của DhammaWare. Hai cách viết là cùng một chữ niggahīta.

Không sửa gì khác: chữ, dấu câu, viết hoa, tựa, mã câu, thứ tự và dấu cách cuối câu đều như nguồn. Kiểm được bằng máy: đổi ngược ṃ thành ṁ thì từng tệp ra đúng SHA-256 của tệp gốc, ghi ở `MANIFEST.json` (`python3 -I tools/pali_load_ms.py check`).

SuttaCentral cho biết họ giữ đúng bản Mahāsaṅgīti, chỉ chỉnh vài dấu câu và đổi sang dạng dữ liệu của họ. Thấy chỗ nghi lỗi thì ghi sổ và báo nguồn, không tự sửa ở đây.

## Nhật ký nạp
| Ngày | Phần | Số tệp | Số câu | Ghi chú |
|---|---|---|---|---|
| 24/12/2026 | Trường Bộ (`sutta/dn`) | 34 | 16.401 | Chưa có trang nào hiển thị. Trang chỉ lên sau khi trang Chính sách mới có hiệu lực (Sư dặn 24/12/2026). |
| 24/12/2026 | Trung Bộ (`sutta/mn`) | 152 | 27.195 | Cùng commit nguồn với Trường Bộ. Tệp Trường Bộ không đổi. Chưa có trang nào hiển thị. |
| 27/12/2026 | Tương Ưng Bộ (`sutta/sn`) | 1.819 | 43.468 | 1937 bài, cùng commit nguồn. Trang Chính sách ghi phần này trước khi trang mở. |
| 27/12/2026 | Tăng Chi Bộ (`sutta/an`) | 1.408 | 41.843 | 2033 bài, cùng commit nguồn. Trang Chính sách ghi phần này trước khi trang mở. |
| 28/12/2026 | Tiểu Bộ (`sutta/kn`) | 2.351 | 155.801 | 20 sách, 2.748 bài, cùng commit nguồn. Các tệp đã nạp không đổi. Trang đọc có noindex như các bộ trước. |
| 28/12/2026 | Tạng Luật (`vinaya`) | 422 | 73.949 | 442 bài (một số tệp mang nhiều bài), cùng commit nguồn. Các tệp đã nạp không đổi. Trang đọc có noindex. |
| 28/12/2026 | Tạng Thắng Pháp (`abhidhamma`) | 1.102 | 88.414 | 7 bộ, 1.102 bài, cùng commit nguồn. Các tệp đã nạp không đổi. Trang đọc có noindex. |
