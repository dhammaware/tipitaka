# Chuyển chữ cho Tam tạng Pāli hai ấn bản

Sư và Gemini duyệt đặc tả 24/12/2026.

## 1. BJT: Sinhala sang La-tinh, bảng `bjt-translit-v2`
Mã: `tools/bjt_translit_v2.py`. Bảng v1 giữ nguyên, nên các bài đã nạp không phải dựng lại; chữ nào v1 nhận thì v2 cho kết quả giống hệt.

Phần thêm chỉ gặp trong **chú thích** của nguồn (từ Sanskrit, vài câu tiếng Sinhala):

| Loại | Chữ |
|---|---|
| Phụ âm | ශ ś · ෂ ṣ · ඥ jñ · ඟ n̆g · ඬ n̆ḍ · ඳ n̆d |
| Nguyên âm đứng riêng | ඇ æ · ඒ ē · ඕ ō |
| Dấu nguyên âm | ෘ ṛ · ෛ ai · ෞ au · ෝ ō · ෟ l̥ |
| Visarga | ඃ ḥ |

Kiểm trên trọn chánh tạng, nguồn `pathnirvana/tipitaka.lk` commit `0e53332d`, 190 tệp:

| | Thân kinh | Chú thích |
|---|---|---|
| Số mục | 140.639 | 27.551 |
| Có chữ ngoài bảng v1 | 0 | 212 |
| Có chữ ngoài bảng v2 | 0 | 0 |
| v1 và v2 khác nhau trên chữ v1 nhận | 0 | 0 |
| Dấu nguyên âm lạc (giữ nguyên, sẽ báo nguồn) | 5 | 2 |
| Phải nhúng thẳng chữ gốc (`needs_native`) | 7 | 225 |

`needs_native`: chữ La-tinh không dựng ngược lại được đúng từng ký tự (ví dụ ඥ và ජ්ඤ đều thành "jñ"). Trang nhúng chữ gốc của nguồn ở các mục ấy, không dựng từ La-tinh.

Chạy lại: `python3 -I tools/bjt_translit_v2.py audit <thư mục public/static/text>`

## 2. Mahāsaṅgīti: La-tinh sang Myanmar, bảng `pali-myanmar-v1`
Mã: `tools/pali_myanmar.py`. Bản La-tinh là bản gốc lưu trong kho; chữ Myanmar chỉ là lớp hiển thị.

| Phép kiểm | Kết quả |
|---|---|
| So từng chữ với bản Myanmar của VRI, 61 tệp chánh tạng | 2.885.459 chữ, khác 1 (abhisambhav, chữ cụt ở nguồn VRI) |
| Chuyển đi rồi chuyển ngược, trọn Mahāsaṅgīti (`bilara-data` `608381e6`) | 153.696 dạng chữ, sai 0 |
| Chữ ngoài bảng Pāli, để nguyên La-tinh | "of" (3 lượt, chữ Anh lẫn trong nguồn) |

Văn bản của VRI chỉ dùng để đối chiếu ở máy, không chép vào kho.

Chạy lại: `python3 -I tools/pali_myanmar_check.py vri|roundtrip <thư mục>`

**Dấu câu, chỉ ở lớp hiển thị** (`display_punctuation`): phẩy thành ၊, chấm thành ။. Dấu ngay sau chữ số ("1.", "1059, 1077") giữ nguyên, vì là số đoạn, số tham chiếu. Dấu khác giữ nguyên. Dữ liệu La-tinh không đổi.

## 3. Ca mẫu dùng chung
`tools/testdata/pali-myanmar-cases.json`: 365 chữ thường gặp, phủ gần hết các cụm phụ âm có trong kinh. Bản JavaScript ở trang sau này phải đạt cùng tệp ấy.
