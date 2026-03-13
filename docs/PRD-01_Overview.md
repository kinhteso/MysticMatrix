# PRD-01: Tổng Quan Hệ Thống — Tư Vấn Tương Lai

**Phiên bản:** 1.2.0 | **Cập nhật:** 2026-03-13

## Mô tả sản phẩm

**Tư Vấn Tương Lai** là nền tảng tư vấn tâm linh trực tuyến thuần Việt, cung cấp 3 dịch vụ cốt lõi:
1. **Tarot** — Rút bài ngẫu nhiên (1 / 3 / 10 lá), tích hợp AI phân tích sâu
2. **Chiêm Tinh** — Dự đoán theo cung hoàng đạo từ ngày sinh
3. **Thần Số Học** — Tính số chủ đạo & số biểu đạt từ tên + ngày sinh

Mô hình kinh doanh dựa trên **token**: mỗi lần sử dụng dịch vụ trừ một lượng token nhất định. Người dùng nhận token miễn phí khi đăng ký và có thể nạp thêm.

## Kiến trúc hệ thống

### Development (Local)

```
Browser (HTML/JS)
      │
      ▼ HTTP REST
FastAPI Backend (Port 8000)
      │
      ├─── PostgreSQL (Port 5433 — Docker)
      ├─── Redis (Port 6379 — Docker)
      └─── AI Provider (OpenAI / Gemini) — optional

Frontend: python http.server :5500 → frontend/
```

### Production (Vercel + NeonTech)

```
Browser
      │
      ▼ HTTPS
   Vercel CDN
      ├─── Static (index.html, /css, /js, /pages) → frontend/
      └─── Serverless Function (/api/*) → backend/main.py
                    │
                    ├─── NeonTech PostgreSQL (sslmode=require)
                    └─── Upstash Redis (rediss://)
```

**Frontend Pages (10 trang):**
`index.html`, `login`, `register`, `dashboard`,
`tarot`, `astrology`, `numerology`, `history`,
`profile`, `tokens`, `admin`

## Công nghệ

| Lớp | Dev | Production |
|-----|-----|------------|
| Backend | FastAPI 0.115+ | Vercel Serverless (Python 3.12) |
| ORM | SQLAlchemy 2.0+ | — |
| Database | PostgreSQL 16 (Docker) | NeonTech (serverless, free) |
| Cache | Redis 7 (Docker) | Upstash Redis (free) |
| Frontend | python http.server | Vercel Static Hosting |
| Auth | JWT HS256 + bcrypt + SHA-256 | — |
| AI | OpenAI / Google Gemini | — |

## Cấu hình môi trường

### Biến môi trường quan trọng (`backend/.env.local`)

| Biến | Mô tả | Ví dụ |
|------|-------|-------|
| `DATABASE_URL` | Chuỗi kết nối PostgreSQL | `postgresql://...@127.0.0.1:5433/tuvan_db` |
| `REDIS_URL` | URL Redis | `redis://localhost:6379` |
| `JWT_SECRET_KEY` | Khóa ký JWT | Chuỗi ngẫu nhiên dài |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Thời gian JWT (phút) | `1440` (24h) |
| `ADMIN_EMAIL` | Email admin mặc định | `admin@tarot.vn` |
| `ADMIN_PASSWORD` | Mật khẩu admin mặc định | `Admin@123` |
| `ADMIN2_EMAIL` | Email admin thứ hai | `admin2@tarot.vn` |
| `ADMIN2_PASSWORD` | Mật khẩu admin thứ hai | `Anh12345` |
| `GOOGLE_USER_EMAIL` | Email user Google seeded | `phungtuananh3333@gmail.com` |
| `GOOGLE_USER_PASSWORD` | Password user Google seeded | `Anh12345` |
| `FREE_TOKENS_ON_REGISTER` | Token tặng khi đăng ký | `100` |
| `AI_ENABLED` | Bật/tắt tích hợp AI | `false` |
| `AI_PROVIDER` | Nhà cung cấp AI | `openai` hoặc `gemini` |
| `AI_API_KEY` | API key của AI provider | — |

## Database Schema (tóm tắt)

```
users              — thông tin user, role, token_balance
packages           — gói dịch vụ (free/basic/pro/vip)
tarot_cards        — 78 lá bài (22 Major + 56 Minor Arcana)
zodiac_signs       — 12 cung hoàng đạo
numerology_meanings — ý nghĩa số 1-9, 11, 22, 33
reading_history    — lịch sử mỗi lần xem bài (JSON result_data)
token_transactions — lịch sử thu/chi token
system_config      — cấu hình hệ thống (quản lý qua admin API)
```

## Tài khoản mặc định (sau khi seed)

| Email | Password | Role | Token |
|-------|----------|------|-------|
| admin@tarot.vn | Admin@123 | admin | 999,999 |
| admin2@tarot.vn | Anh12345 | admin | 999,999 |
| phungtuananh3333@gmail.com | Anh12345 | user | 100 |

## Ports

| Service | Dev | Prod |
|---------|-----|------|
| Frontend | 5500 | 80/443 (Nginx) |
| Backend API | 8000 | 8000 (internal) |
| PostgreSQL | 5433 | 5432 (internal) |
| Redis | 6379 | 6379 (internal) |
