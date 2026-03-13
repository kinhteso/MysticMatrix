# PRD-02: Module Xác Thực (Auth)

**Cập nhật:** 2026-03-12

## Tính năng

| Tính năng | Status |
|-----------|--------|
| Đăng ký tài khoản | ✅ |
| Đăng nhập (email + password) | ✅ |
| JWT Access Token | ✅ |
| Xem thông tin bản thân (`/me`) | ✅ |
| Cập nhật profile (username, password) | ✅ |
| Đăng nhập Google OAuth | 🔜 (Phương án B: seed trực tiếp) |

## API Endpoints

**Base prefix:** `/api/auth`

| Method | Path | Auth | Mô tả |
|--------|------|------|-------|
| `POST` | `/register` | — | Đăng ký tài khoản mới |
| `POST` | `/login` | — | Đăng nhập, nhận JWT |
| `GET` | `/me` | JWT | Lấy thông tin user hiện tại |
| `PUT` | `/profile` | JWT | Cập nhật username / password |

### POST /api/auth/register

**Request body:**
```json
{
  "email": "user@example.com",
  "username": "myusername",
  "password": "min6chars"
}
```

**Response 201:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user_id": 1,
  "username": "myusername",
  "role": "user"
}
```

**Validation:**
- `username`: tối thiểu 3 ký tự
- `password`: tối thiểu 6 ký tự
- Email phải unique, username phải unique

**Side effects:** Tự động cộng `FREE_TOKENS_ON_REGISTER` (mặc định 100) token khi đăng ký thành công.

### POST /api/auth/login

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "mypassword"
}
```

**Response 200:** Tương tự register — trả về JWT token.

**Lưu ý:** Chỉ user có `is_active=true` mới đăng nhập được.

## Bảo mật

### Password hashing
```
plain_password
    → SHA-256 hex digest (bypass bcrypt 72-byte limit)
    → bcrypt.hashpw(prepared, salt)
    → stored as hashed_password
```

### JWT
- Algorithm: HS256
- Payload: `{"sub": "<user_id>", "exp": <timestamp>}`
- Expiry: `ACCESS_TOKEN_EXPIRE_MINUTES` (default 1440 = 24h)
- Truyền qua header: `Authorization: Bearer <token>`

### Route protection
- `get_current_user` — yêu cầu JWT hợp lệ + user active
- `get_current_admin` — thêm điều kiện `role == "admin"`

## Tài khoản mặc định (seed)

| Email | Password | Role |
|-------|----------|------|
| admin@tarot.vn | Admin@123 | admin |
| admin2@tarot.vn | Anh12345 | admin |
| phungtuananh3333@gmail.com | Anh12345 | user |

## Trang Frontend liên quan

- `frontend/pages/login.html` — Đăng nhập
- `frontend/pages/register.html` — Đăng ký
- `frontend/pages/profile.html` — Đổi username, đổi mật khẩu
