# PRD-05: Module Thần Số Học (Numerology)

**Cập nhật:** 2026-03-12

## Tính năng

| Tính năng | Status |
|-----------|--------|
| Danh sách ý nghĩa các số (1-9, 11, 22, 33) | ✅ |
| Tính Số Chủ Đạo (Life Path Number) | ✅ |
| Tính Số Biểu Đạt (Expression Number) | ✅ |
| AI phân tích tự động | ✅ (nếu `AI_ENABLED=true`) |

## API Endpoints

**Base prefix:** `/api/numerology`

| Method | Path | Auth | Token Cost | Mô tả |
|--------|------|------|-----------|-------|
| `GET` | `/meanings` | — | 0 | Ý nghĩa các số |
| `POST` | `/calculate` | JWT | 10 | Tính thần số học |

### POST /api/numerology/calculate

**Request body:**
```json
{
  "full_name": "Nguyễn Văn An",
  "birthdate": "1990-05-15"
}
```

**Response `result_data`:**
```json
{
  "full_name": "Nguyễn Văn An",
  "birthdate": "1990-05-15",
  "life_path_number": 4,
  "expression_number": 7,
  "life_path_meaning": {
    "number": 4,
    "name": "Người xây dựng",
    "meaning": "Số 4 là số của nền tảng, kỷ luật...",
    "strengths": "Đáng tin cậy, kỷ luật...",
    "challenges": "Cứng nhắc, bảo thủ...",
    "career_advice": "Kỹ sư, kế toán, quản lý...",
    "love_advice": "Chung thủy, cần cam kết..."
  },
  "expression_meaning": {
    "number": 7,
    "name": "Người tìm kiếm",
    "meaning": "Số 7 là số của trí tuệ, tâm linh..."
  },
  "ai_interpretation": "..."
}
```

## Thuật toán tính số

### Số Chủ Đạo (Life Path Number)

1. Lấy tất cả chữ số từ ngày sinh (YYYY-MM-DD)
2. Cộng tổng tất cả chữ số
3. Tiếp tục cộng đến khi còn 1 chữ số, **trừ khi** kết quả là số master: `{11, 22, 33}`

**Ví dụ:** `1990-05-15` → `1+9+9+0+0+5+1+5 = 30` → `3+0 = 3`

### Số Biểu Đạt (Expression Number)

Dùng bảng Pythagorean mapping (A=1, B=2, ..., Z=8). Hỗ trợ thêm ký tự Việt phổ biến:
- Ă, Â → 1 | Đ → 4 | Ê → 5 | Ô, Ơ → 6 | Ư → 3

1. Map từng ký tự họ tên sang số
2. Cộng tổng, rút gọn như Life Path (giữ master numbers)

## Model DB: `numerology_meanings`

| Column | Mô tả |
|--------|-------|
| number | Con số (1–9, 11, 22, 33) |
| name | Tên gọi ("Người lãnh đạo"...) |
| is_master_number | Boolean |
| life_path_meaning | Ý nghĩa số chủ đạo |
| expression_meaning | Ý nghĩa số biểu đạt |
| soul_meaning | Ý nghĩa số linh hồn |
| strengths / challenges | Điểm mạnh / thách thức |
| career_advice | Lời khuyên nghề nghiệp |
| love_advice | Lời khuyên tình yêu |

## Token cost

| Hành động | Token |
|-----------|-------|
| Xem danh sách ý nghĩa | 0 |
| Tính thần số học | 10 |

## Trang Frontend liên quan

- `frontend/pages/numerology.html`
