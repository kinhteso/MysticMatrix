# PRD-03: Module Tarot

**Cập nhật:** 2026-03-12

## Tính năng

| Tính năng | Status |
|-----------|--------|
| Danh sách 78 lá bài | ✅ |
| Rút bài ngẫu nhiên (1/3/10 lá) | ✅ |
| Lá bài thuận/ngược ngẫu nhiên | ✅ |
| AI phân tích sâu | ✅ (cần `AI_ENABLED=true`) |
| Lịch sử lần xem | ✅ (lưu `reading_history`) |

## API Endpoints

**Base prefix:** `/api/tarot`

| Method | Path | Auth | Token Cost | Mô tả |
|--------|------|------|-----------|-------|
| `GET` | `/cards` | — | 0 | Danh sách 78 lá bài |
| `POST` | `/draw` | JWT | 5/10/30 | Rút bài ngẫu nhiên |
| `POST` | `/ai-reading/{reading_id}` | JWT | +20 | AI phân tích lần xem |

### GET /api/tarot/cards

Trả về danh sách tất cả lá bài active:
```json
[
  {
    "id": 1,
    "name_vi": "Kẻ Điên",
    "name_en": "The Fool",
    "arcana_type": "major",
    "suit": null,
    "card_number": 0,
    "image_emoji": "🃏",
    "keywords_upright": "Tự do, bắt đầu, tiềm năng"
  }
]
```

### POST /api/tarot/draw

**Request body:**
```json
{
  "num_cards": 3,
  "question": "Tình yêu của tôi sẽ ra sao?"
}
```

**`num_cards`:** 1 (5 token), 3 (10 token), 10 (30 token). Giá trị khác → mặc định 1.

**Response:** `ReadingResponse` với `result_data`:
```json
{
  "question": "Tình yêu...",
  "num_cards": 3,
  "cards": [
    {
      "id": 5,
      "name_vi": "Giáo Hoàng",
      "name_en": "The Hierophant",
      "image_emoji": "⛪",
      "arcana_type": "major",
      "suit": null,
      "reversed": false,
      "meaning": "Truyền thống, tâm linh, tín ngưỡng...",
      "keywords": "Truyền thống, tâm linh, giáo dục"
    }
  ],
  "ai_interpretation": null
}
```

### POST /api/tarot/ai-reading/{reading_id}

Gọi AI phân tích reading đã có. Tốn thêm 20 token. Mỗi reading chỉ được AI một lần.

**Query param tuỳ chọn:** `extra_question` — câu hỏi bổ sung cho AI.

## Dữ liệu lá bài (seed)

- **Major Arcana:** 22 lá (The Fool đến The World)
- **Minor Arcana:** 56 lá (4 bộ × 14 lá: Wands/Cups/Swords/Pentacles)
- Mỗi lá có: `meaning_upright`, `meaning_reversed`, `keywords_upright`, `keywords_reversed`

## Token cost

| Hành động | Token |
|-----------|-------|
| Rút 1 lá | 5 |
| Rút 3 lá | 10 |
| Rút 10 lá (Celtic Cross) | 30 |
| AI phân tích thêm | +20 |

## Model DB: `tarot_cards`

| Column | Type | Mô tả |
|--------|------|-------|
| id | Integer PK | — |
| name_vi | String | Tên tiếng Việt |
| name_en | String | Tên tiếng Anh |
| arcana_type | String | `major` / `minor` |
| suit | String nullable | `wands/cups/swords/pentacles` |
| card_number | Integer | Số thứ tự trong bộ |
| image_emoji | String | Emoji đại diện |
| meaning_upright | Text | Ý nghĩa thuận |
| meaning_reversed | Text | Ý nghĩa ngược |
| keywords_upright | String | Từ khóa thuận |
| keywords_reversed | String | Từ khóa ngược |
| is_active | Boolean | Lọc bài active |

## Trang Frontend liên quan

- `frontend/pages/tarot.html`
