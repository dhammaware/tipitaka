# Danh mục câu hỏi đời thường cho Tạng Luật

Bản nháp chờ duyệt. Dùng để đối chiếu và đo độ phủ cho "Tìm theo ý nghĩa"; **chưa nối vào mã tìm kiếm hay trang web**.

- `batch-01.jsonl` … `batch-08.jsonl`: 1027 câu đối chiếu, mỗi lô 29 đến 150 câu, mỗi dòng một câu.
- `eval.jsonl`: 115 câu chấm điểm, viết khác lời, **không đưa vào kho đối chiếu**.
- Không trùng nguyên văn với nhau, với 159 câu đang dùng trên trang, và với 40 câu thử đã có.

## Trường dữ liệu
`id`, `audience`, `question`, `rule_group`, `expected_rules`, `source_status`, `review_status`; thêm `anchor` (trang và đoạn câu điều học), `related_anchors` (đoạn liên quan đã đối chiếu), `sutta_anchors` (đoạn Kinh đối chiếu thêm, dạng `dn2#61.1`, mở ở `dhammaware.org/dpt/dn2/#61.1`), `suggested_chapter` (chương Kiền-độ gợi ý), `note`.

`source_status`:
- `da-co-ban-viet`: chỗ cần tra đã có bản Việt trên trang.
- `cho-bo-sung`: có nguồn nhưng trang chưa có; hiện không câu nào dùng nhãn này.
- `khong-co-trong-tang`: chưa tìm thấy đoạn nói trực tiếp trong Tạng Luật trên trang; đi với mã `khong-co-dieu-truc-tiep`.
- `ngoai-pham-vi`: câu hỏi của cư sĩ hay về pháp hành, không thuộc Luật; đi với mã `ngoai-pham-vi-luat`.

- Mọi mã điều học là **dự kiến** do máy soạn, chờ duyệt: đó là chỗ nên tra, không phải kết luận. Tệp không ghi câu nào "phạm" hay "không phạm".
- Luật không nêu đích danh thì đối chiếu thêm Kinh. Đoạn Kinh chỉ để đọc thêm, không thay mã điều học.
- Câu `can-khandhaka` đã gắn đoạn nên đọc ở `related_anchors`, trừ `vq-0646` (chưa tìm thấy đoạn nói trực tiếp). Đoạn do máy chọn, chờ duyệt.
- Mã `bu-as1` … `bu-as7` theo thứ tự bảy pháp ở `bu-vb-9#k3`; bảy mã này chưa có trong `site/assets/vinaya-meaning.json`.
- Điều học chung của hai hội chúng không lặp lại trong Phân Tích Giới Tỳ Khưu Ni, nên câu hỏi của ni về điều chung ghi mã `bu-`.
- `bi-pj1` … `bi-pj4` là bốn điều riêng của ni theo số trên trang, tức điều thứ 5 đến thứ 8 khi đếm cả điều chung.

## Số câu theo mục
| Mục | Đối chiếu | Chấm điểm |
|---|---:|---:|
| Tỳ khưu · Pārājika | 49 | 5 |
| Tỳ khưu · Saṅghādisesa | 64 | 10 |
| Tỳ khưu · Aniyata | 7 | 1 |
| Tỳ khưu · Nissaggiya Pācittiya | 120 | 13 |
| Tỳ khưu · Pācittiya | 331 | 38 |
| Tỳ khưu · Pāṭidesanīya | 8 | 0 |
| Tỳ khưu · Sekhiya | 137 | 14 |
| Bảy pháp dàn xếp tranh tụng (Adhikaraṇasamatha) | 21 | 7 |
| Tỳ khưu ni (điều riêng) · Pārājika | 7 | 0 |
| Tỳ khưu ni (điều riêng) · Saṅghādisesa | 14 | 1 |
| Tỳ khưu ni (điều riêng) · Nissaggiya Pācittiya | 18 | 0 |
| Tỳ khưu ni (điều riêng) · Pācittiya | 113 | 12 |
| Tỳ khưu ni (điều riêng) · Pāṭidesanīya | 2 | 0 |
| Cần Kiền-độ (Khandhaka) | 102 | 10 |
| Không có điều nói trực tiếp | 14 | 1 |
| Ngoài phạm vi Luật | 20 | 3 |
| **Tổng** | **1027** | **115** |

| Người hỏi | Số câu đối chiếu |
|---|---:|
| Tỳ khưu (và câu hỏi chung) | 592 |
| Tỳ khưu ni | 163 |
| Người mới xuất gia | 66 |
| Cư sĩ hộ trì | 152 |
| Người lớn tuổi | 26 |
| Trẻ nhỏ, người trẻ | 28 |
