# PRD-08: Module Profile & Tokens UI

**Cập nhật:** 2026-03-13

## Tổng quan

Module Profile cung cấp giao diện để người dùng quản lý thông tin cá nhân và theo dõi lịch sử token. Module Tokens UI cung cấp bảng điều khiển token đầy đủ với thống kê.

## Tính năng

| Tính năng | Status | Trang |
|-----------|--------|-------|
| Xem thông tin tài khoản (email, role, ngày tham gia) | ✅ | profile.html |
| Đổi username | ✅ | profile.html |
| Đổi mật khẩu (validation xác nhận) | ✅ | profile.html |
| Xem số dư token trong profile | ✅ | profile.html |
| Lịch sử giao dịch token trong profile | ✅ | profile.html |
| Dashboard token đầy đủ | ✅ | tokens.html |
| Thống kê: tổng nhận / tổng chi | ✅ | tokens.html |
| Filter giao dịch (nhận/chi tiêu) | ✅ | tokens.html |
| Phân trang giao dịch | ✅ | tokens.html |

## Trang Frontend

### `frontend/pages/profile.html`

Layout 2 cột:
- **Cột trái** — Avatar card (initial từ username), tên, email, token balance, quick links dịch vụ
- **Cột phải** — 3 tabs:

| Tab | Chức năng | API call |
|-----|-----------|---------|
| 📋 Thông tin | Đổi username, xem email/role/ngày tham gia | `GET /auth/me` → `PUT /auth/profile` |
| 🔐 Bảo mật | Đổi mật khẩu với validation xác nhận | `PUT /auth/profile { password }` |
| 🪙 Lịch sử Token | Bảng giao dịch có phân trang (20/tab) | `GET /tokens/transactions?page=N` |

**Authentication:** Yêu cầu JWT. Nếu chưa đăng nhập → redirect `/pages/login.html`.

### `frontend/pages/tokens.html`

Dashboard token toàn diện:

| Phần | Mô tả |
|------|-------|
| **Balance Banner** | Số dư lớn + nút link đến Profile và Lịch sử |
| **Summary Row** | 3 boxes: Tổng giao dịch / Token đã nhận / Token đã dùng |
| **Filter + List** | Lọc Tất cả / Nhận / Chi tiêu, phân trang client-side |

**Logic tải dữ liệu:** Load tất cả transactions (tối đa 100 bản ghi qua nhiều page), tính summary client-side, render và phân trang client-side để UX nhanh.

## API Calls

Cả 2 trang đều dùng API từ `js/api.js`:

```javascript
api.me()                          // GET /auth/me — thông tin user
api.tokenBalance()                // GET /tokens/balance — số dư
api.tokenTransactions(page)       // GET /tokens/transactions?page=N
api.updateProfile({ username })   // PUT /auth/profile — đổi username
api.updateProfile({ password })   // PUT /auth/profile — đổi mật khẩu
```

## Navigation

Dashboard đã được cập nhật để kết nối đến cả 2 trang mới:
- **Navbar**: Link "🪙 Token" → `/pages/tokens.html`
- **Token card**: Nút "🪙 Lịch sử token" → `/pages/tokens.html`
- **Navbar**: Link "Hồ sơ" (navUsername) → `/pages/profile.html`

## Transaction Icons & Labels

| `transaction_type` | Icon | Tên hiển thị |
|--------------------|------|--------------|
| `register_bonus` | 🎁 | Token thưởng đăng ký |
| `tarot_draw` | 🃏 | Rút bài Tarot |
| `astrology_predict` | ⭐ | Dự đoán chiêm tinh |
| `numerology_calculate` | 🔢 | Thần số học |
| `ai_reading` | 🤖 | Phân tích AI |
| `admin_grant` | 🎰 | Admin cấp token |
| `purchase` | 💳 | Nạp token |

## Ghi chú triển khai

- **Validation mật khẩu**: Frontend kiểm tra 2 trường khớp nhau và độ dài ≥ 6 trước khi gửi API
- **Avatar tự động**: Lấy chữ cái đầu của `username` để hiển thị trong avatar circle
- **Token badge**: Hiển thị ở cả navbar top và sidebar — tự động refresh sau mỗi action
