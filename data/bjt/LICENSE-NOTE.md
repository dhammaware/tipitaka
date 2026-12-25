# data/bjt: ghi chú nguồn và điều kiện sử dụng

Ghi chú này ghi sự chấp thuận và điều kiện. Tình trạng (22/12/2026): 10 tệp gốc Tạng Luật tập 1–3 đã chép nguyên bản vào `source/`; một bài đọc thử (Aniyata 2) đã hiển thị trên trang (`noindex`); 12 chỗ bất thường của nguồn đã báo ở [issue #185](https://github.com/pathnirvana/tipitaka.lk/issues/185) (điều kiện 2).

## Nguồn
| Mục | Nội dung |
|---|---|
| Văn bản | Buddha Jayanthi Tripitaka (BJT), Pāli Tipiṭaka, chữ Sinhala |
| Nơi giữ | tipitaka.lk / pitaka.lk, do Path Nirvana Foundation duy trì; kho GitHub của họ (theo Sư: `pathnirvana/tipitaka.lk`) |
| Giấy phép đã biết | CC BY-ND 4.0 của tipitaka.lk: không được sửa, phải ghi công (xem `source/README.md`) |
| Người xin phép | Tổng Biên tập DhammaWare, thư gửi ngày 20/12/2026 (07:15, giờ ghi trong thư hồi âm) |
| Người chấp thuận | Path Nirvana, thư hồi âm 20/12/2026 lúc 10:30 (giờ Việt Nam) |

## Sự chấp thuận (ghi theo thư hồi âm)
Thư mở đầu: "You have permission to use the text." (Nghĩa: được phép dùng văn bản.) Kèm hai điều kiện, trích ngắn:
1. "Pure mechanical transliteration is fine, provided that the text is kept updated by pulling from our GitHub repository periodically." Nghĩa: được chuyển chữ máy móc thuần túy (Sinhala sang La-tinh), với điều kiện văn bản được giữ cập nhật bằng cách kéo bản mới từ kho GitHub của họ theo định kỳ.
2. "If you encounter any errors in the text, please report them as GitHub issues." Nghĩa: khi gặp lỗi trong văn bản, báo cáo dưới dạng GitHub issues (ở kho của họ).

Bản chụp thư do Sư giữ ngoài kho; Sư gửi lại ảnh chụp thư ngày 21/12/2026 (08:27), nội dung khớp với phần ghi ở trên. Sư đã gửi thư hồi âm ngày 20/12/2026 (khoảng 12:20, giờ Việt Nam), cam kết giữ hai điều kiện, chỉ chuyển chữ máy móc, ghi nguồn tipitaka.lk và pitaka.lk, và viết thư báo lại cho Path Nirvana trước khi mở công khai bất kỳ văn bản BJT nào.

## Cách kho này giữ điều kiện
1. **Chuyển chữ chỉ là máy móc thuần túy.** Một bảng ánh xạ ký tự Sinhala sang La-tinh, áp dụng giống nhau cho mọi chữ, không sửa, không chọn cách đọc, không chuẩn hoá ký tự khác. Ghi tên và phiên bản bảng ánh xạ ở từng tệp nạp (`normalised`). Đây là ngoại lệ có sự đồng ý của người giữ nguồn đối với câu "không chuyển chữ" ở `source/README.md` (câu đó ghi trước khi có thư).
2. **Đồng bộ định kỳ là điều kiện, không phải lời hứa suông.** Trước khi nạp tệp đầu tiên, Sư chốt cách đồng bộ (tần suất, ai chạy, cách kiểm bản mới) và cơ chế ấy phải chạy được. Kho ghi mã commit của kho nguồn ở từng tệp (`source_commit`) và ngày kéo gần nhất.
3. **Lỗi văn bản không tự sửa.** Ghi lại, báo ở GitHub issues của họ; trong kho giữ nguyên chữ của họ cho tới khi họ sửa và ta kéo bản mới.
4. **Ghi nguồn ở mỗi chỗ dùng:** trên từng trang đọc ghi tên ấn bản (Buddha Jayanti Tripitaka), Path Nirvana Foundation, cả tipitaka.lk lẫn pitaka.lk, giấy phép CC BY-ND 4.0, và việc chuyển tự từ chữ Sinhala mà không sửa lời kinh. Mã commit và ngày lấy không ghi trên mặt trang (Sư quyết 24/12/2026), mà lưu ở `MANIFEST.json` của phần dữ liệu và ở `LICENSE-NOTE.md`; trang Chính sách mục 4 nêu thêm khi có văn bản BJT được đăng.
5. **Không nạp hàng loạt** trước khi Sư duyệt kế hoạch nạp BJT (gồm công tắc BJT | Mahāsaṅgīti) và trang Chính sách. Kho vẫn riêng tư, trang vẫn `noindex`.
6. **Báo trước khi mở công khai (Sư cam kết trong thư hồi âm 20/12/2026):** trước khi bất kỳ văn bản BJT nào được hiển thị công khai, Sư viết thư báo lại cho Path Nirvana. **Đã xong 24/12/2026:** Path Nirvana hồi âm lúc 21:24, cho tiến hành và không cần báo thêm (xem Nhật ký nạp). Các bộ sau không phải gửi thư báo nữa. Các điều kiện ngày 20/12/2026 vẫn giữ đủ: chỉ chuyển chữ máy móc, kéo bản mới định kỳ, ghi nguồn đầy đủ, báo lỗi qua GitHub issues.
7. "Use the text" trong thư là phạm vi chung. Chỗ nào chưa rõ (ví dụ cách ghi công cụ thể, đăng công khai khi kho mở), hỏi lại Path Nirvana trước khi làm.

## Ghi chú khi công khai kho (Sư chốt 25/12/2026)
Kho công khai mới sẽ có lịch sử một commit đầu, dựng từ ảnh chụp `main` sau khi dọn. Mười tệp Sinhala gốc ở `source/` giữ nguyên phạm vi hiện có, chưa mở rộng. Thư của Path Nirvana nói "use the text" và đồng ý đăng trang; chưa nói riêng việc phát tán tệp gốc qua kho công khai. Nếu cần, hỏi họ một dòng trước khi mở kho. Đây là việc đang chờ, chưa hỏi.

## Nhật ký nạp
| Ngày | Nguồn | Tệp | Phạm vi | Ghi chú |
|---|---|---|---|---|
| 20/12/2026 | Thư hồi âm Path Nirvana | không có | chưa nạp | Ghi chấp thuận, hai điều kiện, và cam kết báo trước khi mở công khai. Chưa có dữ liệu. |
| 21/12/2026 | pathnirvana/tipitaka.lk, commit `0e53332d94648a5a9a57c2cf54fa3dfd22556486` | `data/bjt/source/vp-prj`, `vp-prj-4`, `vp-pct-2` (P1, bài mẫu) | Chép nguyên bản 3 tệp; dựng thử 4 bài mẫu (Aniyata 2, Verañjā, Vinītavatthu, Bhikkhunī Pārājika 1) | Cổng P1, Sư và Gemini duyệt 21/12; chưa mở công khai. |
| 21/12/2026 | như trên | `vp-prj-2-3`, `vp-prj-3`, `vp-prj-3-4`, `vp-pct`, `vp-pct-1-1-5`, `vp-pct-1-2`, `vp-pct-2-4` (P2) | Chép nguyên bản thêm 7 tệp, đủ 10 tệp Luật tập 1–3 (6.865 mục); bốn kiểm tra trên cả mười tệp; bật `bjt-sync.yml` mỗi tuần (điều kiện 1) | Hồ sơ `REPORT-P2.md`; bất thường của nguồn ở `REPORTS.md`, chờ báo qua GitHub issue (điều kiện 2) sau khi Sư và Gemini duyệt P2. Chưa mở công khai; Sư viết thư báo Path Nirvana trước khi mở. |
| 22/12/2026 | Thư báo trước gửi Path Nirvana | không có | đăng một trang đọc thử (Aniyata 2) | Sư gửi thư ngày 22/12/2026 trước khi mở công khai, đúng cam kết ở mục 6 |
| 22/12/2026 | Thư hồi âm Path Nirvana về trang đọc thử (đến 14:30) | không có | không nạp gì thêm | Trả lời thư báo trước cùng ngày: hoan hỷ, viết rằng "The attribution and implementation sound great", cảm ơn việc làm cẩn thận và cập nhật hằng tuần để báo lỗi. Ảnh thư lưu ở kho docs riêng tư, thư mục `bang-chung/`. Kho vẫn Private, trang vẫn `noindex`; hai điều kiện ngày 20/12 giữ nguyên. |
| 23/12/2026 | như trên, commit `0e53332d` | `vp-prj` trang 28, mục 4 | Bộ dựng bỏ dấu trình bày `$$` ở hai đầu tên tụng phẩm `sudinnabhāṇavāro` | Sư chốt 23/12/2026. Tệp nguồn giữ nguyên, không đổi chữ nào. Dấu `$$` kiểu khác thì bộ dựng báo bất thường, không tự bỏ. |
| 23/12/2026 | như trên, commit `0e53332d` | `vp-prj-2-3` trang 204, mục 9 và trang 224, mục 6 | Bộ dựng bỏ hai mục chỉ có vạch ngăn trình bày `<hr/>` | Sư chốt 23/12/2026. Tệp nguồn giữ nguyên, không đổi chữ nào. Thẻ lẫn trong chữ hoặc thẻ kiểu khác thì bộ dựng báo bất thường, không tự bỏ. Đã báo nguồn ở Issue #185. |
| 23/12/2026 | như trên, commit `0e53332d` | `vp-prj-3-4` trang 388, mục 7 | Bộ dựng bỏ mục chỉ có vạch ngăn trình bày `------------` | Sư chốt 23/12/2026. Tệp nguồn giữ nguyên, không đổi chữ nào. Mục không có chữ mà kiểu khác thì bộ dựng báo bất thường, không tự bỏ. |
| 24/12/2026 | như trên, commit `0e53332d` | `dn-1` đến `dn-3-10` (Trường Bộ, 11 tệp) | Chuyển chữ máy móc vào `data/pali/bjt/`; không chép tệp gốc, chỉ ghi SHA-256 | Sư và Gemini duyệt 24/12/2026. Quyền và cách kiểm: `data/pali/bjt/LICENSE-NOTE.md`. `bjt-sync` theo dõi thêm 11 tệp này. Chưa có trang nào hiển thị. |
| 24/12/2026 | Thư hồi âm Path Nirvana (đến 21:24), trả lời chuỗi thư Trường Bộ Sư gửi 16:32 cùng ngày | không có | không nạp gì thêm | Nguyên văn: "Thank you for the update. Please go ahead with your release—there is no need to update us further." Cam kết báo trước ở mục 6 đã xong, áp dụng cho cả các bộ sau; các điều kiện ngày 20/12/2026 giữ nguyên. Sư quyết không gửi thư đáp lễ. Kho vẫn Private, trang vẫn `noindex` cho tới khi Sư cho mở. |
