# Ghi chú cho Claude khi làm việc trên kho Tipiṭaka

Kho CÔNG KHAI (`dhammaware/tipitaka`). Không ghi tên người hay thông tin cá nhân ở bất cứ đâu trong kho, trừ dòng "Copyright © 2026 Devamanussānaṃ". Khoá bí mật, mã API không bao giờ vào kho; bản nháp, báo cáo nội bộ để ở kho docs.

- Kho này thay `dhammaware/tipitaka-source` (riêng tư, ĐÓNG BĂNG và đã Archive từ 26/12/2026: không đẩy, không tạo nhánh, không chạy Actions). Lịch sử bắt đầu từ một commit đầu sạch; việc cũ (PR #167, #168, #172) làm tiếp thì mở lại từ `main` của kho này.
- Trao đổi tiếng Việt, gọi "Sư", xưng "con". Tên các vị trong kinh điển viết với chữ "ngài" (không tự thêm vào lời kinh hay lời dịch của ngài Indacanda).
- Tên trong Tam Tạng ở mọi ngôn ngữ giao diện (ba Tạng, 5 Nikāya, các bộ Luật và Thắng Pháp, chương, phẩm, điều, tên ấn bản): KHÔNG dịch máy từ tiếng Anh. Dùng đúng danh xưng truyền thống mà Giáo hội Theravāda nước ấy đang dùng, có nguồn; chưa chắc thì giữ tên Pāli La-tinh kèm ghi chú, không tự chế. Trang dịch giữ noindex tới khi rà xong phần tên gọi (Sư dặn 29/12/2026).
- Mã mới đặt tên tiếng Anh (thư mục, tệp, hàm, biến, khoá dữ liệu); chú thích tiếng Việt.
- Không có HTML gốc và `pdf-text.json` của bản dịch ngài Indacanda trong kho (thư cho phép chỉ nói dùng cho website); các phép kiểm cần chúng tự bỏ qua khi thiếu.
- Báo cáo do công cụ sinh ra ghi ở `TIPITAKA_REPORT_DIR` (mặc định `reports-local/`, không commit).
- Giấy phép từng phần: xem `NOTICE.md`; mã theo PolyForm Noncommercial 1.0.0 (`LICENSE`).
- Branch `claude/…` hoặc `tipitaka/<tk>-…`; commit có dòng `Tài-khoản: tkN`; PR gắn `cho-su-duyet`, Sư gộp; không force push.
- GitHub Actions trên kho công khai này được phép tự chạy và chạy lại (Sư cho phép 25/12/2026: kho công khai dùng máy chuẩn miễn phí, không trừ hạn mức 2.000 phút của kho riêng tư). Vẫn kiểm thử ở máy trước khi đẩy. Kho riêng tư khác giữ kỷ luật cũ: không bấm chạy lại khi chưa được dặn.
- CI (Sư dặn 29/12/2026): sửa nhỏ (giao diện, CSS, JS, chuỗi dịch, chuyển hướng như `_redirects`, `index.html`) chỉ chạy bộ kiểm nhanh, không chạy bộ nạp và đối chiếu kinh BJT. Chỉ khi PR đụng `data/pali/` hay bộ dựng trong `tools/` mới chạy đủ. Bảng đường dẫn ở `tools/ci_scope.py`; thêm workflow hay phép kiểm mới thì xếp theo nguyên tắc này.
