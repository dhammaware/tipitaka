# Đặc tả JSON tối giản cho bài mẫu Tạng Luật (bản dịch Tỳ khưu Indacanda) — DỰ THẢO để duyệt

Chưa nạp gì. Đây là khảo sát cấu trúc (chỉ đọc) và hình dạng tệp đề xuất; giá trị trong ví dụ là chỗ giữ chỗ, không phải văn bản kinh. Điều kiện sử dụng: xem `LICENSE-NOTE.md` (giữ nguyên văn bản, ghi nguồn).

## 1. Khảo sát tamtangpaliviet.net (19/12/2026)
Cách khảo sát: đọc bốn trang qua công cụ đọc web (máy làm việc không ra được trang này bằng dòng lệnh); kết quả là bản tóm tắt cấu trúc, chưa phải mã HTML thô. Hai trang là bản lưu của công cụ (ngày lấy 30/09 và 04/12/2026). Mục nào chưa thấy ghi "chưa kiểm".

- **Tạng Luật có 9 tập**, mỗi tập một tệp PDF và một bộ trang HTML:

| Tập | Nội dung | PDF | HTML (mục lục tập) |
|---|---|---|---|
| 01 | Pārājikapāḷi, Phân Tích Giới Tỳ Khưu I | `TTPV/ttpv_01_Pr.pdf` (5,3 MB) | `VHoc/01/01_00.htm` |
| 02 | Pācittiyapāḷi bhikkhu, Phân Tích Giới Tỳ Khưu II | `ttpv_02_Pc_I.pdf` | `VHoc/02/02_00.html` |
| 03 | Pācittiyapāḷi bhikkhunī, Phân Tích Giới Tỳ Khưu Ni | `ttpv_03_Pc_II.pdf` | `VHoc/03/03_00.html` |
| 04–05 | Mahāvaggapāḷi I–II, Đại Phẩm | `ttpv_04_Mv_I.pdf`, `ttpv_05_Mv_II.pdf` | `VHoc/04/04_00.html`, `VHoc/05/05_00.html` |
| 06–07 | Cullavaggapāḷi I–II, Tiểu Phẩm | `ttpv_06_Cv_I.pdf`, `ttpv_07_Cv_II.pdf` | `VHoc/06/…`, `VHoc/07/…` |
| 08–09 | Parivārapāḷi I–II, Tập Yếu | `ttpv_08_Par_I.pdf`, `ttpv_09_Par_II.pdf` | `VHoc/08/…`, `VHoc/09/…` |

- **Cách chia trang HTML** (tập 01): `VHoc/01/01_NN.htm`; `01_00` là mục lục, lời giới thiệu, bảng thuật ngữ và chữ viết tắt; `01_01` Verañjā và Pārājika 1; `01_02` Pārājika 2; `01_03` Pārājika 3–4; `01_04` đến `01_06` Saṅghādisesa; `01_07` Aniyata 1–2 và nhóm Nissaggiya đầu; `01_08` các nhóm Nissaggiya tiếp. Trong trang có neo kiểu `#01.1`.
- **Pāli và Việt (đã kiểm trên tệp thật `01_01` và `01_07`, 20/12/2026):** trang HTML chỉ có bản dịch tiếng Việt; chữ Pāli chỉ là tên riêng và thuật ngữ rải trong lời (thẻ nghiêng `FormatItalic`). Song ngữ nằm ở PDF. Đối chiếu Pāli lấy từ SuttaCentral.
- **Dấu hiệu trong văn bản (theo trang mục lục tập 01):** tiêu đề dùng cấp `#`, `##`; phần phụ như *vatthu*, *sikkhāpadapaññatti*, *padabhājanīyaṃ* in nghiêng; chú thích của người dịch đánh dấu "ND". Số đoạn và dấu chú thích: chưa thấy, **chưa kiểm** ở trang giới luật.
- **Chữ Pāli của người dịch dùng ṃ** (chấm dưới), không thấy ṁ. Chữ Việt cần xem là Unicode hay mã cũ (trang đề nghị phông "VU-Times"): **chưa kiểm**.
- **Thông báo bản quyền trên trang:** không có (xem `LICENSE-NOTE.md`).

## 2. Bài mẫu đầu tiên đề xuất: Aniyata 2
Chọn vì ngắn nhất trong tập 01 (nằm ở `01_07`), tự đủ ý (câu chuyện, điều học, phân tích), không phải cắt giữa chừng. Phương án dự phòng: Aniyata 1.

Pāli đối chiếu: bản Mahāsaṅgīti qua SuttaCentral (bilara-data, `root/pli/ms`), mã bài dự kiến `pli-tv-bu-vb-ay2` (đã kiểm: 154 câu, 4 phần `0`–`3`, toàn ṁ), đổi **ṁ → ṃ** ở bước nạp và không sửa gì khác, đúng quy ước trong `data/cscd/LICENSE-NOTE.md`. Pāli đi kèm bản dịch của Tỳ khưu Indacanda (đã là ṃ) giữ nguyên, không chuẩn hoá.

## 3. Hình dạng tệp
Đường dẫn: `data/tamtangpaliviet/vinaya/bu-vb-ay2.json` (một bài một tệp).

```json
{
  "schema": 1,
  "id": "bu-vb-ay2",
  "pitaka": "vinaya",
  "title_pali": "<tên bài Pāli>",
  "title_vi": "<tên bài, đúng như nguồn>",
  "translation": {
    "translator": "Tỳ khưu Indacanda",
    "work": "<tên tập, ví dụ Pārājikapāḷi & Phân Tích Giới Tỳ Khưu I>",
    "volume": 1,
    "source_url": "<địa chỉ trang HTML>",
    "retrieved": "<YYYY-MM-DD>",
    "consent": { "date": "2026-12-19", "note": "data/tamtangpaliviet/LICENSE-NOTE.md" },
    "verbatim": true,
    "normalised": "<chỉ đổi định dạng kỹ thuật; không sửa chữ>"
  },
  "pali_source": {
    "name": "Mahāsaṅgīti (SuttaCentral)",
    "retrieved": "<YYYY-MM-DD>",
    "source_commit": "<mã commit nguồn>",
    "normalised": "ṁ→ṃ; không sửa gì khác"
  },
  "units": [
    {
      "n": 1,
      "kind": "vatthu",
      "vi": "<đúng nguyên văn bản dịch>",
      "pali_ids": ["pli-tv-bu-vb-ay2:1.1"],
      "notes": [ { "marker": "ND", "text": "<chú thích của người dịch, nếu có>" } ],
      "align": { "method": "manual", "checked": false }
    }
  ]
}
```

Quy tắc:
- `vi` là chữ của người dịch, giữ nguyên; `notes` giữ nguyên chú thích "ND" của ngài, không thêm lời của kho này.
- `pali_ids` trỏ tới mã câu SuttaCentral của bản Pāli đối chiếu (lấy từ `data/cscd/`); bản Pāli không chép lại trong tệp này, để một nơi duy nhất.
- `kind`: `vatthu` | `paññatti` | `padabhajaniya` | `apatti` | `anapatti` | `other` (đúng theo các phần nguồn có; không có thì `other`).
- `align.method`: `manual` (người đối chiếu) | `auto`; `checked` chỉ thành `true` khi có người duyệt.
- Không có trường nào chứa lời dịch của người khác hay của AI.
- Khoá tiếng Anh, `snake_case` (quy ước kho); chuỗi hiển thị bản Việt giữ tiếng Việt.

## 4. Quyết định của Sư (19/12/2026, đã chốt)
1. **Nguồn lấy: ưu tiên HTML** (nhẹ, giữ cấu trúc đoạn, dễ chuyển JSON); PDF chỉ dùng đối chiếu khi cần.
2. **Bảng mã chữ Việt:** nếu gặp mã cũ thì đổi sang Unicode; đó là chuyển đổi định dạng kỹ thuật, không phải sửa chữ. Thao tác ghi ở `translation.normalised` của từng tệp và ở `LICENSE-NOTE.md`.
3. **Chú thích "ND", mục lục, bảng thuật ngữ và lời giới thiệu: giữ nguyên**, để tôn trọng trọn vẹn công trình của dịch giả.
4. **Tạng Kinh: chưa khảo sát.** Làm trọn bài mẫu đầu tiên của Tạng Luật cho ổn định rồi mới sang Tạng Kinh.

## 5. Bài mẫu đã chuyển (20/12/2026)
- Nguồn: trang `01_07` do Sư lưu về qua đoạn mã đổi chữ có dấu thành mã số (tệp gốc `01_07.htm` lưu ngoài kho công khai, SHA-256 trong JSON). Không còn ký tự "�"; chữ Latin-1 và ngoặc kép cong còn nguyên. Hai lần lưu trước hỏng bảng mã nên không dùng.
- Công cụ: `tools/tamtang_html_to_json.py <tệp> <neo bắt đầu> <neo kết thúc> <đầu ra>`; chỉ bỏ thẻ trình bày, gộp khoảng trắng, giữ chữ nghiêng (`italic`) và số chú thích (`footnotes`).
- Kết quả: `vinaya/bu-vb-ay2.json`, 38 khối (tiêu đề, 5 đoạn đánh số 1–5, các đoạn giải từ không đánh số, câu kết chương). Phần Aniyata 2 không có chú thích cuối trang (`footnotes` trống) và không có "(ND)".
- Kiểm: chữ của 38 khối khớp chữ của đoạn nguồn sau khi bỏ thẻ (so độc lập, bỏ khoảng trắng); không có "�".
- `kind`: chỉ ba giá trị theo thẻ nguồn: `heading` (h3, h4), `center` (câu dứt, `--ooOoo--`), `body`. Không đoán `vatthu`, `padabhajaniya`… (sửa so với dự thảo mục 3).
- Chưa làm: ghép khối Việt với câu Pāli (`pali_ids` trống, `align.method` là `none`). Cần người đối chiếu; Pāli có 154 câu, phần 1 (26 câu) tương ứng đoạn 1–2, phần 2 (98 câu) là phần giải từ, phần 3 (26 câu) là phần phán định.
- `title_pali` để trống: nguồn Việt không ghi tiêu đề Pāli của bài.

## 6. Ghép Pāli theo phần: dự thảo (20/12/2026, chờ duyệt)
Lược đồ lên `schema` 2 (chỉ thêm, không đổi lời dịch):
- Cấp bài: `status` = `draft` | `aligned` | `verified`; `sections[]` (`section`, `label`, `pali_range`, `vi_units`).
- Cấp khối: `section` (0–3); `align` có thêm `level` (`range` = đã nối khoảng câu Pāli; `section` = mới biết phần, chưa nối từng câu; `none` = dòng trình bày như `--ooOoo--`), `reviewer`, `checked_at`.
- **Cổng công bố:** trang đăng chỉ hiện cột Pāli ghép cạnh bản dịch khi bài có `status` = `verified`; `draft` và `aligned` bị chặn. Một bài chỉ lên `verified` khi mọi khối có `checked` = `true`.

Ranh giới bốn phần của bài mẫu (khối Việt ↔ câu `pli-tv-bu-vb-ay2`), do con đề xuất theo thứ tự cấu trúc, người đối chiếu duyệt:

| Phần | Việt (khối n) | Pāli | Ghi chú |
|---|---|---|---|
| 0 tiêu đề | 1 | 0.4 | 0.1–0.3 là tên bộ và chương do SuttaCentral ghi, không có ở khối này |
| 1 duyên khởi, câu điều học | 2, 3, 4 | 1.1–1.8, 1.9–1.18, 1.19.1–1.24 | điểm chia 1.9 và 1.19 có dấu hiệu rõ ở đầu câu |
| 2 giải từ, các trường hợp tố cáo | 5–28 | 2.1.1–2.2.63 | chỉ theo phần, chưa nối từng câu (97 câu Pāli) |
| 3 phán định, đọc tụng, tóm lược, kết | 29–38 | 3.1–3.25 | khối 29, 30 cùng nhận 3.1–3.8; khối 32, 34, 38 (`--ooOoo--`) không có câu Pāli |

Công cụ: `python3 tools/tamtang_align_sections.py <tệp Pāli bilara> <tệp JSON bài>` (bảng ranh giới nằm trong công cụ; chạy lại cho kết quả giống hệt). Kết quả: 11 khối nối khoảng câu, 24 khối chỉ theo phần, 3 khối không ghép; mọi `checked` là `false`, `status` là `draft`.

Điều cần người đối chiếu quyết: (1) ranh giới 1.9 và 1.19 đúng chưa; (2) khối 29 và 30 mỗi khối ứng với những câu nào trong 3.1–3.8; (3) phần 2 nối từng câu thế nào (con chưa đề xuất, vì cần đọc nghĩa).

## 7. Người đối chiếu đã chốt (20/12/2026, Sư và Gemini)
- Điều 1: giữ đề xuất (khối 2 = 1.1–1.8; khối 3 = 1.9–1.18; khối 4 = 1.19.1–1.24).
- Điều 2: khối 29 = 3.1–3.4; khối 30 = 3.5–3.8.
- Điều 3 (phần 2): 24 khối nối từng khoảng, từ khối 5 = 2.1.1–2.1.2 đến khối 28 = 2.2.62–2.2.63 (bảng chi tiết ở `tools/tamtang_align_sections.py`).
- Kết quả sau khi cập nhật `pali_ids[]`: 35 khối nối khoảng câu, 3 khối `--ooOoo--` không ghép. Phần 2 ghép đủ 97/97 câu, không câu nào trùng, đúng thứ tự tệp Pāli. Ba câu Pāli chưa ghép là 0.1–0.3 (tên bộ và chương do SuttaCentral ghi, không có trong khối Việt).
- Lời dịch (`vi`), chữ nghiêng và `translation` giống hệt bản trước. Mọi `checked` vẫn `false`, `status` vẫn `draft`: khoảng câu đã chốt không có nghĩa là từng cặp đã được duyệt.

## 8. Công cụ ghi người duyệt (dự thảo, 20/12/2026)
`python3 tools/tamtang_review.py <status|approve|revoke|check> <bài.json> [...]`
- `approve --reviewer "<tên>" --units 5-10,29 [--date YYYY-MM-DD]`: đặt `align.checked` = `true`, ghi `align.reviewer` và `align.checked_at` (mặc định ngày hôm nay) cho các khối đã chọn. Từ chối khối `level` = `none` (dòng trình bày như `--ooOoo--`, không có cặp để duyệt) và khối chưa có `pali_ids`.
- `revoke --units ...`: trả khối về chưa duyệt, xoá người duyệt và ngày.
- `status` của bài: lên `verified` chỉ khi mọi khối bắt buộc (mọi khối trừ `level` = `none`) đã duyệt; thu hồi một khối thì `verified` xuống `aligned`. Duyệt một phần không đổi `status`.
- `check [--pali <tệp Pāli>]`: kiểm các điều kiện sau, thoát mã 1 nếu sai: `checked` thì phải có người duyệt và ngày (và ngược lại); khối cần ghép phải có `pali_ids`; `verified` thì không còn khối chưa duyệt; mọi mã câu có thật trong tệp Pāli.
- Công cụ không bao giờ ghi vào `vi`; nếu lời dịch đổi thì không ghi tệp. Kiểm thử: `python3 tools/test_tamtang_review.py`.
- **Sư quyết (20/12/2026):** trường `reviewer` được ghi tên vai `chief-editor` để truy vết nội bộ; trang công bố luôn ẩn `reviewer` (và `checked_at` nếu không cần), chỉ dựa vào `status` = `verified`.
