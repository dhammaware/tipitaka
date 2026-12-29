# Danh mục câu hỏi đời thường cho Tạng Luật

Bản nháp chờ duyệt. Dùng để đối chiếu và đo độ phủ cho "Tìm theo ý nghĩa"; **chưa nối vào mã tìm kiếm hay trang web**.

- `batch-01.jsonl` … `batch-07.jsonl`: 977 câu đối chiếu, mỗi lô 113 đến 150 câu, mỗi dòng một câu.
- `eval.jsonl`: 108 câu chấm điểm, viết khác lời, **không đưa vào kho đối chiếu**.
- Không trùng nguyên văn với nhau, với 159 câu đang dùng trên trang, và với 40 câu thử đã có.

## Trường dữ liệu
`id`, `nhom_luat`, `doi_tuong`, `cau_hoi`, `ma_dieu_hoc_du_kien`, `trang_thai_nguon`, `trang_thai_duyet`; thêm `neo` (trang và đoạn câu điều học), `chuong_goi_y` (chương Kiền-độ gợi ý, chưa có neo đoạn), `ghi_chu`.

- Mọi mã điều học là **dự kiến** do máy soạn, chờ duyệt. Tệp không ghi câu nào "phạm" hay "không phạm".
- Câu `can-khandhaka` ghi `da-co-ban-viet` vì Đại Phẩm, Tiểu Phẩm đã có trên trang, nhưng chưa gắn neo đoạn.
- Điều học chung của hai hội chúng không lặp lại trong Phân Tích Giới Tỳ Khưu Ni, nên câu hỏi của ni về điều chung ghi mã `bu-`.

## Số câu theo mục
| Mục | Đối chiếu | Chấm điểm |
|---|---:|---:|
| Tỳ khưu · Pārājika | 48 | 5 |
| Tỳ khưu · Saṅghādisesa | 63 | 10 |
| Tỳ khưu · Aniyata | 7 | 1 |
| Tỳ khưu · Nissaggiya Pācittiya | 117 | 13 |
| Tỳ khưu · Pācittiya | 325 | 38 |
| Tỳ khưu · Pāṭidesanīya | 8 | 0 |
| Tỳ khưu · Sekhiya | 119 | 14 |
| Tỳ khưu ni (điều riêng) · Pārājika | 7 | 0 |
| Tỳ khưu ni (điều riêng) · Saṅghādisesa | 13 | 1 |
| Tỳ khưu ni (điều riêng) · Nissaggiya Pācittiya | 13 | 0 |
| Tỳ khưu ni (điều riêng) · Pācittiya | 113 | 12 |
| Tỳ khưu ni (điều riêng) · Pāṭidesanīya | 2 | 0 |
| Cần Kiền-độ (Khandhaka) | 96 | 8 |
| Không có điều nói trực tiếp | 26 | 3 |
| Ngoài phạm vi Luật | 20 | 3 |
| **Tổng** | **977** | **108** |

| Người hỏi | Số câu đối chiếu |
|---|---:|
| Tỳ khưu (và câu hỏi chung) | 555 |
| Tỳ khưu ni | 158 |
| Người mới xuất gia | 64 |
| Cư sĩ hộ trì | 147 |
| Người lớn tuổi | 25 |
| Trẻ nhỏ, người trẻ | 28 |
