# data/pali/bjt: nguồn và quyền sử dụng

Thư đồng ý của Path Nirvana và mọi điều kiện: `data/bjt/LICENSE-NOTE.md`. Tệp này chỉ ghi phần riêng của `/pali/`.

| Mục | Nội dung |
|---|---|
| Văn bản | Buddha Jayanthi Tripitaka (BJT), Pāli, nguồn viết chữ Sinhala |
| Ghi công | tipitaka.lk và pitaka.lk, Path Nirvana Foundation |
| Kho lấy về | `pathnirvana/tipitaka.lk`, thư mục `public/static/text` |
| Commit lần nạp đầu | `0e53332d94648a5a9a57c2cf54fa3dfd22556486` |
| Ngày nạp đầu | 24/12/2026. Commit và ngày hiện hành: `MANIFEST.json` |
| Giấy phép | CC BY-ND 4.0; được chuyển chữ máy móc theo thư 20/12/2026, với điều kiện kéo bản mới định kỳ và báo lỗi cho họ |

## Đã làm gì với chữ
- **Chuyển chữ máy móc Sinhala sang La-tinh**, bảng `bjt-translit-v2` (`data/pali/TRANSLITERATION.md`). Không sửa, không viết hoa, không đổi dấu câu.
- Dấu `**…**` (chữ đậm) và `{1}` (con trỏ chú thích) của nguồn giữ nguyên trong chữ; bộ dựng trang xử lý khi hiển thị.
- Mục nào từ La-tinh không dựng ngược được đúng từng ký tự thì lưu kèm chữ gốc ở trường `native`.
- Vì vậy từ dữ liệu ở đây dựng lại được **trọn cột Pāli chữ Sinhala của nguồn**, khớp mã băm ở `MANIFEST.json` (`python3 -I tools/pali_load_bjt.py check`).
- Không nạp bản dịch tiếng Sinhala. Tệp gốc không chép vào kho, chỉ ghi commit và SHA-256 (Sư chốt 24/12/2026).

## Cập nhật định kỳ (điều kiện 1)
`bjt-sync.yml` chạy mỗi thứ Hai 04:17 giờ Việt Nam, theo dõi đúng các tệp trong `SCOPE.txt`. Chữ Pāli của nguồn đổi thì mở PR nháp, không tự gộp. Nạp thêm tệp thì thêm tên vào `SCOPE.txt`, bjt-sync theo dõi ngay.

## Trước khi mở công khai
Việc báo trước cho Path Nirvana, theo lời hứa ngày 20/12/2026, đã xong ngày 24/12/2026: họ hồi âm lúc 21:24, cho tiến hành và không cần báo thêm; các bộ sau không phải gửi thư báo nữa (nguyên văn ở Nhật ký nạp của `data/bjt/LICENSE-NOTE.md`). Các điều kiện ngày 20/12/2026 vẫn giữ đủ. Trang chỉ lên sau khi trang Chính sách mới có hiệu lực.

## Nhật ký nạp
| Ngày | Phần | Số tệp | Trang sách | Mục | Chú thích | Kèm chữ gốc |
|---|---|---|---|---|---|---|
| 24/12/2026 | Trường Bộ, 34 bài | 11 | 875 | 5.110 | 1.153 | 71 |
| 24/12/2026 | Trung Bộ, 152 bài | 15 | 1.089 | 6.395 | 2.966 | 7 |
| 24/12/2026 | Tương Ưng Bộ, 2.190 bài | 23 | 1.475 | 15.088 | 2.939 | 8 |
| 25/12/2026 | Tăng Chi Bộ, 1.849 bài | 28 | 1.636 | 16.006 | 2.426 | 9 |
| 25/12/2026 | Tiểu Bộ đợt 1 (Khuddakapāṭha đến Therīgāthā), 772 bài | 14 | 804 | 9.434 | 1.920 | 146 |
| 25/12/2026 | Tiểu Bộ đợt 2 (Jātaka, Apadāna, Buddhavaṃsa, Cariyāpiṭaka), 1.248 bài | 18 | 1.523 | 19.421 | 7.194 | 3 |
| 25/12/2026 | Tiểu Bộ đợt 3 (Mahāniddesa, Cūḷaniddesa, Paṭisambhidāmagga, Nettippakaraṇa, Peṭakopadesa), 553 bài | 19 | 1.372 | 9.823 | 4.915 | 525 |
| 25/12/2026 | Tạng Luật đợt 1 (Mahāvagga, Cullavagga, Parivāra), 293 bài | 14 | 1.312 | 10.670 | 1.595 | 7 |
| 25/12/2026 | Tạng Luật đợt 2 (Pārājika, Pācittiya tỳ khưu và tỳ khưu ni), 348 bài | 10 | 790 | 6.865 | 1.049 | 3 |
| 25/12/2026 | Tạng Thắng Pháp đợt 1 (Dhammasaṅgaṇī, Vibhaṅga, Kathāvatthu, Dhātukathā, Puggalapaññatti), 501 bài | 20 | 1.677 | 24.719 | 1.131 | 294 |
| 25/12/2026 | Tạng Thắng Pháp đợt 2 (Yamaka, Paṭṭhāna), 415 bài | 18 | 2.603 | 17.108 | 263 | 0 |

Ghi chú khi nạp Trung Bộ (cùng commit nguồn, tệp Trường Bộ không đổi):
- `mn-1-2` (trang 154) và `mn-1-3` (trang 308) mở đầu giữa trang sách, nguồn ghi con số `sequenceStart`. Giữ nguyên ở trang ấy.
- Ba dấu nguyên âm nguồn đặt lạc: `mn-2-5` trang 588 (hai chỗ, "ෙmathileyyakā"), `mn-3-3` trang 394, chú thích 3 ("khāෙrādakā"). Giữ nguyên, có kèm chữ gốc, sẽ báo nguồn.

Ghi chú khi nạp Tương Ưng Bộ (cùng commit nguồn, tệp Trường Bộ và Trung Bộ không đổi):
- 40 tiêu đề gộp nhiều bài ở `sn-5` và `sn-5-12` có con số `keyOffset`, nguồn dùng để đánh mã bài trong mục lục. Giữ nguyên con số ấy.
- Một dấu nguyên âm nguồn gõ thừa: `sn-3` trang 10, chú thích thứ nhất (dấu *), "bahuුsu". Giữ nguyên, có kèm chữ gốc, sẽ báo nguồn.

Ghi chú khi nạp Tăng Chi Bộ (cùng commit nguồn, tệp ba bộ trước không đổi):
- Không có dấu nguyên âm lạc nào.
- Hai chú thích nguồn chỉ ghi "missing": `an-6` trang 118, chú thích 3 và `an-7-2` trang 394, chú thích 1. Giữ nguyên, sẽ báo nguồn.
- Năm tiêu đề có `keyOffset`: `an-2` trang 146, 168, 188; `an-3-3` trang 532; `an-4-3` trang 208.
- Hai chú thích là lời của người làm bản số, viết bằng tiếng Sinhala chứ không phải Pāli: `an-5` trang 54, chú thích 3 và `an-11` trang 598, chú thích dấu *. Giữ nguyên, chuyển chữ máy móc như mọi chú thích.

Ghi chú khi nạp Tiểu Bộ đợt 1 (cùng commit nguồn, tệp bốn bộ trước không đổi): Khuddakapāṭha, Dhammapada, Udāna, Itivuttaka, Suttanipāta, Vimānavatthu, Petavatthu, Theragāthā, Therīgāthā.
- Không có dấu nguyên âm lạc nào, không có chú thích "missing".
- Phần lớn mục kèm chữ gốc là chú thích dẫn câu song song tiếng Sanskrit và Prakrit (Udānavarga, Mahāvastu, Dhammapada Prakrit), nhiều nhất ở `kn-dhp`. Chuyển chữ máy móc như mọi chú thích, kể cả chỗ nguồn gõ lầm, không sửa.
- `kn-dhp` trang 36 có hai dấu chú thích bằng chữ, {a} và {b}. Giữ nguyên.
- Một chú thích là lời viết bằng tiếng Sinhala chứ không phải Pāli: `kn-iti` trang 348, chú thích 1. Giữ nguyên.
- Một tiêu đề có `keyOffset`, ở `kn-snp-5` trang 306, giá trị 0.
- `kn-dhp` trang 76, chú thích 4 có ba dấu gạch dưới liền nhau trong số hiệu ("C ___ 24"). Đó là chữ của nguồn, không phải dấu gạch chân. Giữ nguyên.

Ghi chú khi nạp Tiểu Bộ đợt 2 (cùng commit nguồn, tệp đã nạp trước không đổi): Jātaka, Apadāna, Buddhavaṃsa, Cariyāpiṭaka.
- Không có dấu nguyên âm lạc nào, không có chú thích "missing".
- Bốn tiêu đề có `keyOffset`: `kn-jat-22-6` trang 240, 306, 346; `kn-jat-22-10` trang 408.
- `kn-bv` trang 244, chú thích a: nguồn thiếu nhiều dấu bỏ nguyên âm ("uṇahīsaṃ", "mahanatā"). Giữ nguyên.

Ghi chú khi nạp Tiểu Bộ đợt 3 (cùng commit nguồn, tệp đã nạp trước không đổi): Mahāniddesa, Cūḷaniddesa, Paṭisambhidāmagga, Nettippakaraṇa, Peṭakopadesa. Đến đây đủ Tạng Kinh.
- Hai dấu nguyên âm lạc, đã có sẵn trong sổ báo nguồn: `kn-mn-6` trang 412, mục 2 (bjt-114) và `kn-ps-1-1-17` trang 148, mục 4 (bjt-115). Giữ nguyên, có kèm chữ gốc, sẽ báo nguồn. Không có chú thích "missing".
- Phần lớn mục kèm chữ gốc là vì chú thích dẫn nguồn đánh dấu bằng chữ {a}, {b}, {c}, {d}, dùng dấu > để ghi đường dẫn sách.
- Tám chỗ nguồn gõ dấu chú thích a, b lẫn vào lời kinh, thiếu ngoặc: `kn-mn-6` trang 172 và 242; `kn-mn-14` trang 476, 528, 590 và 692; `kn-nc-5` trang 202; `kn-ps-3` trang 212. Giữ nguyên.
- `kn-ps-2` trang 142, chú thích a chỉ ghi "empty in book". Giữ nguyên.
- Tám tựa chương ở `kn-petk` và `kn-petk-6` có ký hiệu $$ của nguồn. Giữ nguyên.
- Ba chú thích có lời tiếng Sinhala: `kn-mn` trang 26, `kn-ps-1-1-17` trang 244, `kn-nett-3-3` trang 232. Giữ nguyên.

Ghi chú khi nạp Tạng Luật đợt 1 (cùng commit nguồn, tệp Tạng Kinh không đổi): Mahāvagga, Cullavagga, Parivāra. Số mục đếm từ 1.
- Không có dấu nguyên âm lạc nào, không có chú thích "missing".
- Ba tựa ở `vp-pv-14` có ký hiệu $$ của nguồn: trang 270, mục 6 và 9; trang 300, mục 8. Giữ nguyên.
- `vp-mv-6` trang 614, mục 5 và 6: hai câu kệ nguồn đánh số bằng chữ La-tinh "i." và "ii.". Giữ nguyên, có kèm chữ gốc.
- Hai chú thích dẫn tiếng Sanskrit: `vp-mv` trang 6, chú thích 2; `vp-mv-4` trang 508, chú thích 2. Giữ nguyên, chuyển chữ máy móc như mọi chú thích.
- Một tiêu đề có `keyOffset`: `vp-pv-2` trang 316, giá trị 0.
- Một mục rỗng của nguồn: `vp-cv-3` trang 360, mục 5. Giữ nguyên.
- Mười tệp Pārājika và Pācittiya để đợt 2.

Ghi chú khi nạp Tạng Luật đợt 2 (cùng commit nguồn, tệp đã nạp trước không đổi): Pārājika, Pācittiya phần tỳ khưu và phần tỳ khưu ni. Đến đây đủ Tạng Luật. Số mục đếm từ 1.
- Một dấu nguyên âm lạc: `vp-prj-3-4` trang 394, mục 1, "ca”ාti" (bjt-073). Giữ nguyên, có kèm chữ gốc. Đã báo Path Nirvana ngày 21/12/2026, issue #185. Không có chú thích "missing".
- Một tựa có ký hiệu $$ của nguồn: `vp-prj` trang 28, mục 5. Giữ nguyên.
- Ba vạch ngăn trình bày: `<hr/>` ở `vp-prj-2-3` trang 204, mục 10 và trang 224, mục 7 (có kèm chữ gốc); `------------` ở `vp-prj-3-4` trang 388, mục 8. Giữ nguyên.
- Một tiêu đề có `keyOffset`: `vp-pct-2-4` trang 364, giá trị 11.
- Mười tệp này cũng nằm ở `data/bjt/source/` cho `/vi/vinaya`, cùng mã SHA-256. `bjt-sync` theo dõi mỗi phần một cách: phần kia báo khi tệp gốc đổi bất cứ chỗ nào, phần này chỉ báo khi cột Pāli đổi. Khi nguồn đổi thì xem cả hai phần đã cùng cập nhật chưa.

Ghi chú khi nạp Tạng Thắng Pháp đợt 1 (cùng commit nguồn, tệp đã nạp trước không đổi): Dhammasaṅgaṇī, Vibhaṅga, Kathāvatthu, Dhātukathā, Puggalapaññatti. Số mục đếm từ 1.
- Không có dấu nguyên âm lạc nào, không có chú thích "missing", không có `keyOffset`.
- Ba chỗ nguồn gõ dấu chú thích a lẫn vào lời kinh, thiếu ngoặc: `ap-kvu-1-2` trang 372, mục 1; `ap-kvu-3` trang 40, mục 1; `ap-kvu-8` trang 560, mục 3. Giữ nguyên.
- Phần lớn mục kèm chữ gốc là vì chú thích dẫn nguồn ở Kathāvatthu đánh dấu bằng chữ {a}, {b}, dùng dấu > để ghi đường dẫn sách.
- Ba tựa có ký hiệu $$ của nguồn: `ap-dhs` trang 2, mục 3; `ap-dhs-3` trang 256, mục 2; `ap-pug` trang 262, mục 1. Giữ nguyên.
- Ba vạch ngăn trình bày `<hr/>` ở `ap-kvu-8`: trang 404, mục 3; trang 406, mục 14; trang 410, mục 7 (có kèm chữ gốc). Giữ nguyên.
- 242 mục rỗng của nguồn: Kathāvatthu 229, Dhātukathā 12, Vibhaṅga 1. Giữ nguyên.
- Hai chú thích có lời tiếng Sinhala: `ap-vbh-2` trang 152, chú thích 4 và `ap-vbh-6` trang 288, chú thích 1. Chú thích thứ nhất nói câu Pāli mang dấu * (mục 8 cùng trang) không có trong sách in, người làm bản số soạn thêm vào. Giữ nguyên cả câu và chú thích.
- Yamaka và Paṭṭhāna để đợt 2.

Ghi chú khi nạp Tạng Thắng Pháp đợt 2 (cùng commit nguồn, tệp đã nạp trước không đổi): Yamaka, Paṭṭhāna. Đến đây đủ Tạng Thắng Pháp, và đủ 190 tệp Tam Tạng BJT. Số mục đếm từ 1.
- Không có dấu nguyên âm lạc nào, không có chú thích "missing", không có `keyOffset`, không có mục rỗng, không có mục kèm chữ gốc.
- Sáu tựa có ký hiệu $$ của nguồn: `ap-yam-7-5` trang 560, mục 2; `ap-pat` trang 9, mục 4; trang 17, mục 6 và 7; trang 160, mục 7; trang 174, mục 8. Giữ nguyên.
- `ap-yam-3` trang 180, mục 2: ngoặc vuông mở mà không đóng. Giữ nguyên.
- Một chú thích có lời tiếng Sinhala: `ap-yam` trang 136, chú thích 1. Giữ nguyên.
- Paṭṭhāna: nguồn không có cột tiếng Sinhala, nên số trang chạy liền, không cách một trang như các bộ khác. Nguồn không có trang 528: `ap-pat` kết ở trang 527, `ap-pat-1-12` mở ở trang 529.
