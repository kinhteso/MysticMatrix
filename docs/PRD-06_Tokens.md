# PRD-06: Hệ Thống Token

**Cập nhật:** 2026-03-12

## Tổng quan

Token là "tiền tệ" nội bộ của hệ thống, dùng để thanh toán cho các dịch vụ tư vấn. Mỗi user có `token_balance` được ghi trong bảng `users`. Mọi thay đổi số dư đều được ghi vào `token_transactions` để traceability.

## Bảng giá dịch vụ

| Dịch vụ | Token |
|---------|-------|
| Rút 1 lá Tarot | 5 |
| Rút 3 lá Tarot | 10 |
| Rút 10 lá Tarot (Celtic Cross) | 30 |
| AI phân tích Tarot | +20 |
| Xem Chiêm Tinh | 15 |
| Tính Thần Số Học | 10 |

## Token tặng

| Sự kiện | Token |
|---------|-------|
| Đăng ký mới | 100 (cấu hình qua `FREE_TOKENS_ON_REGISTER`) |
| Admin grant | Theo yêu cầu |

## API Endpoints

**Base prefix:** `/api/tokens`

| Method | Path | Auth | Mô tả |
|--------|------|------|-------|
| `GET` | `/balance` | JWT | Xem số dư token hiện tại |
| `GET` | `/transactions` | JWT | Lịch sử giao dịch (phân trang) |

### GET /api/tokens/balance

```json
{
  "token_balance": 85,
  "free_tokens_used": 15
}
```

### GET /api/tokens/transactions

**Query params:** `page` (default 1), `page_size` (default 20, max 100)

```json
{
  "items": [
    {
      "id": 3,
      "amount": -10,
      "transaction_type": "service",
      "reason": "Rút 3 lá Tarot",
      "balance_after": 85,
      "payment_method": "token",
      "created_at": "2026-03-12T10:00:00"
    }
  ],
  "total": 3,
  "page": 1,
  "page_size": 20
}
```

## Transaction types

| Type | Mô tả | Amount |
|------|-------|--------|
| `register_bonus` | Token tặng khi đăng ký | + (dương) |
| `tarot_draw` | Rút bài Tarot | - (âm) |
| `astrology_predict` | Xem chiêm tinh | - (âm) |
| `numerology_calculate` | Tính thần số học | - (âm) |
| `ai_reading` | AI phân tích thêm | - (âm) |
| `admin_grant` | Admin cộng thủ công | + (dương) |
| `purchase` | Nạp tiền (chưa implement) | + (dương) |

## Business logic (services/token_service.py)

### `deduct_tokens(db, user, amount, reason)`
- Kiểm tra `token_balance >= amount`
- Nếu không đủ → raise `HTTPException 402` ("Không đủ token")
- Trừ `token_balance`, cộng `free_tokens_used`
- Ghi `TokenTransaction` (amount âm)
- `db.commit()`

### `add_tokens(db, user, amount, reason, transaction_type)`
- Cộng `token_balance`
- Ghi `TokenTransaction` (amount dương)
- `db.commit()`

## Model DB: `token_transactions`

| Column | Mô tả |
|--------|-------|
| id | PK |
| user_id | FK → users |
| amount | Số token (âm = trừ, dương = cộng) |
| transaction_type | Loại giao dịch |
| reason | Mô tả ngắn |
| balance_after | Số dư sau giao dịch |
| payment_method | `token` / `system` / `bank` |
| created_at | Timestamp |

## Trang Frontend liên quan

- `frontend/pages/dashboard.html` — hiển thị số dư token, nút link đến tokens.html
- `frontend/pages/tokens.html` — dashboard token đầy đủ, lịch sử + thống kê
- `frontend/pages/profile.html` — tab "🪙 Lịch sử Token" trong hồ sơ cá nhân
