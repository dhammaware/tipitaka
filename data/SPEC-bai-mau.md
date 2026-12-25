# Đặc tả JSON tối giản cho một bài mẫu (DN 1) — DỰ THẢO để duyệt

Chưa nạp gì. Đây chỉ là hình dạng tệp đề xuất; giá trị dưới đây là chỗ giữ chỗ, không phải văn bản kinh.

Đường dẫn: `data/cscd/dn/dn1.json`. Một bài một tệp (giữ tổng số tệp tĩnh dưới trần 20.000 của Cloudflare Pages khi xuất HTML gom theo bài).

```json
{
  "schema": 1,
  "id": "dn1",
  "nikaya": "dn",
  "title_pali": "<tên bài Pāli>",
  "source": {
    "name": "Mahāsaṅgīti (SuttaCentral)",
    "layer": "mula",
    "retrieved": "<YYYY-MM-DD>",
    "source_commit": "<mã commit nguồn>",
    "normalised": "ṁ→ṃ; không sửa gì khác"
  },
  "paragraphs": [
    {
      "n": 1,
      "segments": [
        { "id": "dn1:1.1.1", "pali": "<văn bản Pāli>" }
      ]
    }
  ]
}
```

Quy tắc:
- `id` bài và `segments[].id` theo mã SuttaCentral để khớp `/dpt/`.
- `paragraphs[].n` là số đoạn trong bài; lớp đối chiếu số đoạn VRI/BJT nằm ở `data/concordance/`, không trộn vào tệp này.
- `layer`: `mula` | `atthakatha` | `tika`. Tệp chú giải dùng cùng cấu trúc, thêm `commentary_on`.
- Không có trường dịch Việt: bản dịch chưa xin phép thì không vào kho.
- Chuẩn hoá chỉ ṁ → ṃ, ghi ở `source.normalised`.
- Khoá viết tiếng Anh, `snake_case` (quy ước kho).

Câu hỏi cần Sư chốt: (1) một tệp một bài hay một tệp một chương lớn cho Samyutta/Aṅguttara (hàng nghìn bài ngắn); (2) có giữ cả tiêu đề phần và dòng "paṭhamaṃ/dutiyaṃ" không; (3) tệp nằm trong kho Git hay chỉ nằm ở R2 khi bật.
