# Hồ sơ nghiệm thu cổng P1 (nạp thử BJT)

Tệp do `tools/bjt_p1_report.py` sinh ra; chạy lại cho kết quả giống hệt. Nguồn: `pathnirvana/tipitaka.lk`, commit `0e53332d94648a5a9a57c2cf54fa3dfd22556486`.
Bảng chuyển chữ `bjt-translit-v1`, sha256 `aa0c16835f05149d87ad66a251a3ba2c2ea72a90dfeff45b88078eb878386c2d`. Ba tệp nguồn đã chép nguyên bản: vp-pct-2, vp-prj, vp-prj-4 (2022 chuỗi: mục và chú thích).

## Bốn kiểm tra bắt buộc

| Kiểm tra | Kết quả |
|---|---|
| (a) mọi ký tự Sinhala đều có trong bảng | ĐẠT, 0 ký tự lạ |
| (b) chuyển ngược khớp từng byte, theo từng đoạn chữ Sinhala liền | ĐẠT |
| (b2) tách dấu `{…}` `**` ở bản La-tinh bằng bản Sinhala đã tách dấu | ĐẠT, 2022 chuỗi |
| (c) số mục, thứ tự, chú thích, con trỏ chú thích giữ nguyên ở bốn bài mẫu | ĐẠT |
| (d) đối chiếu với `@pnfo/pali-converter` (so chữ, bỏ qua chữ hoa và khoảng trắng) | 2/2022 chuỗi khác, xem dưới |

### Khác biệt với thư viện tham chiếu (d)

- `vp-pct-2 p8/fn2`: của ta `2. apekakhavæ  – __sī1__, sīmu1` | của họ `2. Apekakhavැ – __sī1__, sīmu1`
- `vp-pct-2 p36/fn1`: của ta `1. gavēsanto – machasaṃ` | của họ `1. Gavesanto – machasaṃ`

### (c) chi tiết

| Bài | Mục nguồn | Khối | Chú thích nguồn | Chú thích | Con trỏ nguồn | Con trỏ | Đạt |
|---|---|---|---|---|---|---|---|
| bu-vb-ay2 | 34 | 34 | 0 | 0 | 0 | 0 | có |
| bu-vb-1 | 59 | 59 | 43 | 43 | 53 | 53 | có |
| bu-vb-vinitavatthu-1 | 14 | 14 | 6 | 6 | 6 | 6 | có |
| bi-vb-1-1 | 34 | 34 | 16 | 16 | 16 | 16 | có |

## Dung lượng bốn bài mẫu

| Bài | Khối | Chữ Sinhala (byte) | Chữ La-tinh (byte) | Tệp JSON | JSON nén gzip |
|---|---|---|---|---|---|
| bu-vb-ay2 | 34 | 15569 | 7619 | 35538 | 7032 |
| bu-vb-1 | 59 | 51661 | 26112 | 112017 | 21618 |
| bu-vb-vinitavatthu-1 | 14 | 3400 | 1684 | 11537 | 3647 |
| bi-vb-1-1 | 34 | 25707 | 12654 | 54686 | 10198 |

Tệp JSON gồm cả hai chữ, dấu, vị trí, chú thích; chữ Sinhala và La-tinh chỉ là hai trường. Trang HTML tĩnh ở cổng P3 chỉ mang một chữ.

## Aniyata 2 so với Mahāsaṅgīti (không chuẩn hoá, chỉ phân loại)

BJT 847 từ, Mahāsaṅgīti 876 từ, trùng 809 từ (95.5% so với BJT, chỉ để tham khảo). 31 chỗ khác nhau:

- BJT rút gọn bằng -pe-, Mahāsaṅgīti viết đủ: 1
- chữ chỉ một bên có (cạnh chỗ -pe- hoặc dấu ti): 3
- cách viết khác (kèm tách nối): 2
- cách viết khác của cùng một chữ: 9
- tách hay nối từ: 13
- tên bài và câu kết bài ghi khác nhau: 3

| # | BJT | Mahāsaṅgīti | Loại |
|---|---|---|---|
| 1 | dutiyaaniyatasikkhāpadaṃ | theravāda vinaya mahāvibhaṅga aniyatakaṇḍa dutiyaaniyatasikkhāpada | tên bài và câu kết bài ghi khác nhau |
| 2 | alaṃkammaniye | alaṅkammaniye | cách viết khác của cùng một chữ |
| 3 | kappetunti | kappetun ti | tách hay nối từ |
| 4 | tassā yeva | tassāyeva | tách hay nối từ |
| 5 | — | pe | chữ chỉ một bên có (cạnh chỗ -pe- hoặc dấu ti) |
| 6 | khīyanti | khiyyanti | cách viết khác của cùng một chữ |
| 7 | kathaṃ hi | kathañhi | cách viết khác (kèm tách nối) |
| 8 | — | āyasmantaṃ udāyiṃ anekapariyāyena vigarahitvā | chữ chỉ một bên có (cạnh chỗ -pe- hoặc dấu ti) |
| 9 | — | ti | chữ chỉ một bên có (cạnh chỗ -pe- hoặc dấu ti) |
| 10 | kathaṃ hi | pe kathañhi | cách viết khác (kèm tách nối) |
| 11 | kappessi | kappessasi | cách viết khác của cùng một chữ |
| 12 | naheva | na heva | tách hay nối từ |
| 13 | nālaṃkammaniyaṃ | nālaṅkammaniyaṃ | cách viết khác của cùng một chữ |
| 14 | naheva | na heva | tách hay nối từ |
| 15 | kuḍḍena | kuṭṭena | cách viết khác của cùng một chữ |
| 16 | kotthaliyā | kotthaḷiyā | cách viết khác của cùng một chữ |
| 17 | apaṭicchannaṃ | appaṭicchannaṃ | cách viết khác của cùng một chữ |
| 18 | nālaṃkammaniyanti | nālaṅkammaniyanti | cách viết khác của cùng một chữ |
| 19 | manussitthi | manussitthī | cách viết khác của cùng một chữ |
| 20 | samāpajji nti | samāpajjin ti | tách hay nối từ |
| 21 | samāpajjinti | samāpajjin ti | tách hay nối từ |
| 22 | ṭhitoti | ṭhito ti | tách hay nối từ |
| 23 | pe | sā ce evaṃ vadeyya ayyassa mayā sutaṃ nisinnassa mātugāmaṃ duṭṭhullāhi | BJT rút gọn bằng -pe-, Mahāsaṅgīti viết đủ |
| 24 | obhāsi nti | obhāsin ti | tách hay nối từ |
| 25 | obhāsi nti | obhāsinti | tách hay nối từ |
| 26 | apica | api ca | tách hay nối từ |
| 27 | nisinno ti | nisinnoti | tách hay nối từ |
| 28 | ṭhito ti | ṭhitoti | tách hay nối từ |
| 29 | dutiyaaniyatasikkhāpadaṃ niṭṭhitaṃ | dutiyo aniyato niṭṭhito | tên bài và câu kết bài ghi khác nhau |
| 30 | alaṃkammaniyañceva | alaṃ kammaniyañceva | tách hay nối từ |
| 31 | aniyatakaṇḍo niṭṭhito | aniyatakaṇḍaṃ niṭṭhitaṃ | tên bài và câu kết bài ghi khác nhau |

## Neo sang bản Việt (`data/concordance/vinaya-bjt-vi.json`)

| Bài | Đoạn có số ở BJT | Đoạn có số ở bản Việt | Neo được |
|---|---|---|---|
| bu-vb-ay2 | 5 | 5 | 5 |
| bu-vb-1 | 48 | 48 | 48 |
| bu-vb-vinitavatthu-1 | — | — | không có bài Việt tương ứng (bản Việt không có đơn vị kệ riêng) |
| bi-vb-1-1 | 9 | 9 | 9 |

Neo theo số đoạn (`para_no`); chỗ không có số thì chưa neo, không đoán.
