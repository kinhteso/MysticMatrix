# PRD-04: Module Chiêm Tinh (Astrology)

**Cập nhật:** 2026-03-12

## Tính năng

| Tính năng | Status |
|-----------|--------|
| Danh sách 12 cung hoàng đạo | ✅ |
| Chi tiết từng cung | ✅ |
| Dự đoán theo ngày sinh | ✅ |
| AI phân tích tự động | ✅ (nếu `AI_ENABLED=true`) |

## API Endpoints

**Base prefix:** `/api/astrology`

| Method | Path | Auth | Token Cost | Mô tả |
|--------|------|------|-----------|-------|
| `GET` | `/signs` | — | 0 | Danh sách 12 cung hoàng đạo |
| `GET` | `/signs/{sign_id}` | — | 0 | Chi tiết 1 cung |
| `POST` | `/predict` | JWT | 15 | Dự đoán theo ngày sinh |

### POST /api/astrology/predict

**Request body:**
```json
{
  "birthdate": "1995-08-20",
  "question": "Sự nghiệp của tôi năm nay?"
}
```

**Response `result_data`:**
```json
{
  "birthdate": "1995-08-20",
  "question": "...",
  "zodiac": {
    "name_vi": "Sư Tử",
    "name_en": "Leo",
    "symbol": "♌",
    "date_range": "23/7 - 22/8",
    "element": "fire",
    "ruling_planet": "Mặt Trời",
    "personality": "Tự tin, rộng lượng...",
    "strengths": "Tự tin, sáng tạo, rộng lượng...",
    "weaknesses": "Kiêu ngạo, cần được khen ngợi...",
    "love_compatibility": "Bạch Dương, Nhân Mã",
    "weekly_prediction": "Tỏa sáng và thể hiện bản thân tốt nhất tuần này.",
    "monthly_prediction": "Tháng của sự công nhận và thành công trong sự nghiệp.",
    "lucky_number": "1,4",
    "lucky_color": "Vàng kim"
  },
  "ai_interpretation": "..." 
}
```

## Logic xác định cung hoàng đạo

Dựa trên `(tháng, ngày)` của ngày sinh, map sang 12 cung:

| Cung | Khoảng ngày |
|------|-------------|
| Bạch Dương | 21/3 – 19/4 |
| Kim Ngưu | 20/4 – 20/5 |
| Song Tử | 21/5 – 20/6 |
| Cự Giải | 21/6 – 22/7 |
| Sư Tử | 23/7 – 22/8 |
| Xử Nữ | 23/8 – 22/9 |
| Thiên Bình | 23/9 – 22/10 |
| Bọ Cạp | 23/10 – 21/11 |
| Nhân Mã | 22/11 – 21/12 |
| Ma Kết | 22/12 – 19/1 |
| Bảo Bình | 20/1 – 18/2 |
| Song Ngư | 19/2 – 20/3 |

## Token cost

| Hành động | Token |
|-----------|-------|
| Xem danh sách / chi tiết cung | 0 |
| Dự đoán theo ngày sinh | 15 |

## Model DB: `zodiac_signs`

| Column | Mô tả |
|--------|-------|
| name_vi / name_en | Tên trong hai ngôn ngữ |
| symbol | Ký hiệu Unicode (♈♉...) |
| date_range | Chuỗi hiển thị ("21/3 - 19/4") |
| element | fire / earth / air / water |
| ruling_planet | Hành tinh chủ |
| personality | Mô tả tính cách |
| strengths / weaknesses | Điểm mạnh / yếu |
| love_compatibility | Các cung hợp nhau |
| weekly_prediction | Dự đoán tuần (tĩnh) |
| monthly_prediction | Dự đoán tháng (tĩnh) |
| lucky_number / lucky_color | Con số & màu may mắn |

## Trang Frontend liên quan

- `frontend/pages/astrology.html`
