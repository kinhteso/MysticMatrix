# PRD-07: Module Admin

**Cập nhật:** 2026-03-12

## Tính năng

| Tính năng | Status |
|-----------|--------|
| Thống kê tổng quan | ✅ |
| Danh sách & quản lý user | ✅ |
| Cấp token cho user | ✅ |
| Xem & chỉnh sửa system config | ✅ |

## API Endpoints

**Base prefix:** `/api/admin` | **Yêu cầu:** JWT + `role == "admin"`

| Method | Path | Mô tả |
|--------|------|-------|
| `GET` | `/stats` | Thống kê tổng quan |
| `GET` | `/users` | Danh sách users |
| `PUT` | `/users/{user_id}` | Cập nhật user (role, active, package) |
| `POST` | `/users/{user_id}/tokens` | Cấp token cho user |
| `GET` | `/config` | Xem tất cả system configs |
| `PUT` | `/config/{key}` | Cập nhật một config |

### GET /api/admin/stats

```json
{
  "total_users": 150,
  "active_users": 143,
  "total_readings": 1200,
  "total_tokens_issued": 50000
}
```

### GET /api/admin/users

**Query params:** `skip` (default 0), `limit` (default 50)

Trả về mảng `UserResponse`.

### PUT /api/admin/users/{user_id}

```json
{
  "is_active": true,
  "role": "admin",
  "package_id": 2
}
```

Tất cả fields đều optional. Chỉ update field được gửi lên.

### POST /api/admin/users/{user_id}/tokens

```json
{
  "amount": 500,
  "reason": "Thưởng tham gia khảo sát"
}
```

### GET /api/admin/config

Trả về tất cả `SystemConfig` records. Các config key quan trọng:

| Key | Mô tả | Default |
|-----|-------|---------|
| `ai_enabled` | Bật/tắt AI | `false` |
| `ai_provider` | Nhà cung cấp AI | `openai` |
| `ai_model` | Model AI | `gpt-4o` |
| `ai_api_key` | API key | (trống) |
| `ai_max_tokens` | Max tokens AI | `1000` |
| `ai_temperature` | Temperature AI | `0.7` |
| `ai_system_prompt_tarot` | System prompt cho Tarot | (mặc định Việt) |
| `ai_system_prompt_astrology` | System prompt cho Chiêm Tinh | (mặc định Việt) |
| `ai_system_prompt_numerology` | System prompt cho Thần Số Học | (mặc định Việt) |

### PUT /api/admin/config/{key}

```json
{
  "value": "true"
}
```

## Accounts Admin mặc định

| Email | Password | Username |
|-------|----------|----------|
| admin@tarot.vn | Admin@123 | Administrator |
| admin2@tarot.vn | Anh12345 | Admin |

## Trang Frontend liên quan

- `frontend/pages/admin.html`

## Permission matrix

| Action | user | admin |
|--------|------|-------|
| Dùng dịch vụ tư vấn | ✅ | ✅ |
| Xem profile | ✅ | ✅ |
| Xem stats admin | ❌ | ✅ |
| Quản lý users | ❌ | ✅ |
| Cấp token | ❌ | ✅ |
| Chỉnh sửa system config | ❌ | ✅ |
