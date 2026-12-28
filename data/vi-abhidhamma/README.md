# data/vi-abhidhamma: Tạng Thắng Pháp tiếng Việt

Mỗi dòng văn bản (một người dịch, một bản) là một thư mục riêng. Thêm bản tu chỉnh hay bản của dịch giả khác thì thêm thư mục, không sửa thư mục đã có.

```
data/vi-abhidhamma/<edition>/collection.json   # người dịch, nơi cung cấp, danh mục bộ và ghi công
data/vi-abhidhamma/<edition>/<part>.json       # một bộ, hoặc một tập của bộ dày (pat-1-2, pat-3-4, pat-5-6)
data/vi-abhidhamma/<edition>/LICENSE-NOTE.md   # quyền và điều kiện dùng
```

Hiện có: `tinh-su-draft` (cảo bản của ngài Tịnh Sự).

Tệp phần: `schema`, `id`, `book` (mã bộ như bản BJT: dhs, vbh, dhk, pug, kvu, yam, pat), `edition`, `source` (tên PDF, SHA-256, khoảng trang chính văn), `blocks`.

Khối: `type` (`heading`, `centered`, `para`, `item`, `number`, `footnote`), `text`, `page` (trang PDF nơi khối bắt đầu), tuỳ chọn `n` (số đoạn như bản in), `indent`, `italic`.

- Số đoạn theo bản Thái, không khớp số đoạn BJT; chưa ghép Pāli.
- Chữ giữ nguyên, kể cả lỗi gõ. Chỉ đổi kỹ thuật: chuẩn Unicode NFC; dấu đầu dòng và hoa văn phông Symbol, Wingdings đổi sang ký tự Unicode (∗ + − ❖ ❧); số chú thích đổi sang chữ số mũ; gộp dòng thành đoạn.
- Chỉ lấy phần chính văn. Bìa, mục lục, lời giới thiệu, lời tựa, tiểu sử, trang xuất bản không đưa vào.
- Chữ đậm, nghiêng ở giữa dòng chưa giữ lại.
- Dựng lại: `python3 tools/vi_abhidhamma_extract.py <thư mục PDF>` (PDF không nằm trong kho). Kiểm: `python3 tools/test_vi_abhidhamma.py`.
