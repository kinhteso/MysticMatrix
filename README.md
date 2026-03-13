# Tư Vấn Tương Lai 🔮

> **Nền tảng tư vấn tâm linh trực tuyến** bằng tiếng Việt — Tarot · Chiêm Tinh · Thần Số Học · AI

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)](https://fastapi.tiangolo.com)
[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python)](https://python.org)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000?logo=vercel)](https://vercel.com)
[![NeonTech](https://img.shields.io/badge/Database-NeonTech-00E599?logo=postgresql)](https://neon.tech)

---

## Mục lục

1. [Tính năng chính](#tính-năng-chính)
2. [Công nghệ](#công-nghệ)
3. [Cấu trúc dự án](#cấu-trúc-dự-án)
4. [Khởi động DEV (1 lệnh)](#khởi-động-dev-1-lệnh)
5. [Cấu hình môi trường](#cấu-hình-môi-trường)
6. [Seed dữ liệu & tài khoản mặc định](#seed-dữ-liệu--tài-khoản-mặc-định)
7. [Hướng dẫn sử dụng](#hướng-dẫn-sử-dụng)
8. [API Reference](#api-reference)
9. [Deploy Production (Vercel + NeonTech)](#deploy-production-vercel--neontech)
10. [Tài liệu PRD](#tài-liệu-prd)

---

## Tính năng chính

| Module | Tính năng | Token |
|--------|-----------|-------|
| 🃏 **Tarot** | Rút 1 / 3 / 10 lá bài, lá thuận/ngược ngẫu nhiên | 5 / 10 / 30 |
| ⭐ **Chiêm Tinh** | Dự đoán theo 12 cung hoàng đạo từ ngày sinh | 15 |
| 🔢 **Thần Số Học** | Tính Số Chủ Đạo & Số Biểu Đạt từ họ tên + ngày sinh | 10 |
| 🤖 **AI Phân Tích** | Phân tích sâu mỗi lần xem bằng OpenAI / Gemini | +20 |
| 🪙 **Token System** | Hệ thống token nội tệ, theo dõi lịch sử giao dịch | — |
| 👤 **Profile** | Quản lý tài khoản, đổi username / mật khẩu | — |
| ⚙️ **Admin Panel** | Quản lý user, cấp token, cấu hình AI runtime | — |

---

## Công nghệ

| Lớp | Dev | Production |
|-----|-----|-----------|
| Backend | FastAPI + Python 3.12+ | Vercel Serverless Functions |
| Database | PostgreSQL (Docker) | NeonTech (serverless, free) |
| Cache | Redis (Docker) | Upstash Redis (free) |
| Frontend | Python http.server | Vercel Static Hosting |
| Auth | JWT (HS256) + bcrypt + SHA-256 | — |

---

## Cấu trúc dự án

```
Tu van tuong lai/
├── backend/
│   ├── core/           # config, database, security, dependencies
│   ├── models/         # SQLAlchemy ORM models
│   ├── routers/        # API: auth, tarot, astrology, numerology, readings, tokens, admin
│   ├── schemas/        # Pydantic request/response
│   ├── services/       # token_service, ai_service
│   ├── seed_data.py    # Seed dữ liệu idempotent
│   ├── main.py         # FastAPI app entry point
│   └── requirements.txt
│
├── frontend/
│   ├── index.html      # Landing page
│   ├── css/style.css   # Global design system
│   ├── js/api.js       # API client + auth helpers
│   └── pages/          # 10 trang: login, register, dashboard, tarot,
│                       #     astrology, numerology, history, profile, tokens, admin
│
├── api/
│   └── index.py        # Vercel serverless entry point
│
├── docs/               # Tài liệu PRD + Hướng dẫn deploy
├── vercel.json         # Vercel routing config
├── docker-compose.dev.yml  # Dev: PostgreSQL:5433 + Redis:6379
├── package.json        # npm scripts
├── dev.py              # Script khởi động DEV
└── .env.dev            # Env vars DEV (template)
```

---

## Khởi động DEV (1 lệnh)

**Yêu cầu:** Python 3.12+, Docker Desktop đang chạy, Node.js (cho npm)

```bash
npm run dev
```

Hoặc dùng Python trực tiếp:

```bash
python dev.py
```

Script tự động:
1. ✅ Khởi động Docker Compose (PostgreSQL:5433 + Redis:6379)
2. ✅ Cài pip dependencies (`--prefer-binary`)
3. ✅ Khởi động FastAPI uvicorn (`http://localhost:8000`)
4. ✅ Khởi động Frontend server (`http://localhost:5500`)

Sau khi khởi động xong, **seed dữ liệu**:

```bash
# Mở terminal mới
npm run seed
# hoặc: cd backend && python seed_data.py
```

| Service | URL |
|---------|-----|
| 🌐 Frontend | http://localhost:5500 |
| ⚡ Backend API | http://localhost:8000 |
| 📖 API Docs | http://localhost:8000/docs |

> **Dừng:** Nhấn `Ctrl+C` trong terminal `dev.py`, tự động `docker compose down`.

---

## Cấu hình môi trường

File `.env.dev` (tự động copy → `backend/.env.local` khi `dev.py` chạy):

```env
DATABASE_URL=postgresql://tuvan_user:tuvan_pass_2024@localhost:5433/tuvan_db
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=tuvan-tuong-lai-secret-key-2024-change-in-production
FREE_TOKENS_ON_REGISTER=100
AI_ENABLED=false
AI_PROVIDER=openai
AI_API_KEY=       # Để trống nếu không dùng AI
```

### Bật AI
Đặt `AI_ENABLED=true` + điền `AI_API_KEY`, hoặc cấu hình runtime qua Admin Panel (không cần restart).

---

## Seed dữ liệu & Tài khoản mặc định

| Email | Password | Role | Token |
|-------|----------|------|-------|
| admin@tarot.vn | Admin@123 | admin | 999,999 |
| admin2@tarot.vn | Anh12345 | admin | 999,999 |
| phungtuananh3333@gmail.com | Anh12345 | user | 100 |

**Seed bao gồm:** 78 lá Tarot · 12 cung hoàng đạo · 13 con số thần số học · 4 gói dịch vụ · system config

---

## Hướng dẫn sử dụng

### Người dùng cuối

| Trang | URL | Chức năng |
|-------|-----|-----------|
| Đăng ký | `/pages/register.html` | Nhận 100 token miễn phí |
| Tarot | `/pages/tarot.html` | Rút 1/3/10 lá + AI phân tích |
| Chiêm Tinh | `/pages/astrology.html` | Dự đoán theo ngày sinh |
| Thần Số Học | `/pages/numerology.html` | Tính số chủ đạo + biểu đạt |
| Lịch sử | `/pages/history.html` | Xem lại các lần tư vấn |
| Token | `/pages/tokens.html` | Số dư + lịch sử giao dịch |
| Hồ sơ | `/pages/profile.html` | Đổi username / mật khẩu |

### Admin

Truy cập `/pages/admin.html` (chỉ hiển thị với `role=admin`):
- Thống kê tổng quan, quản lý user, cấp token thủ công
- Cấu hình AI runtime — hiệu lực ngay, không cần restart

---

## API Reference

Base URL: `http://localhost:8000/api` (dev) · `/api` (production)

| Module | Endpoints |
|--------|-----------|
| Auth | `POST /auth/register` · `POST /auth/login` · `GET /auth/me` · `PUT /auth/profile` |
| Tarot | `GET /tarot/cards` · `POST /tarot/draw` · `POST /tarot/ai-reading/{id}` |
| Chiêm Tinh | `GET /astrology/signs` · `POST /astrology/predict` |
| Thần Số Học | `GET /numerology/meanings` · `POST /numerology/calculate` |
| Token | `GET /tokens/balance` · `GET /tokens/transactions` |
| Readings | `GET /readings/history` · `GET /readings/history/{id}` |
| Admin | `GET /admin/stats` · `GET /admin/users` · `PUT /admin/config/{key}` |

> 📖 Interactive Docs: `http://localhost:8000/docs`

---

## Deploy Production (Vercel + NeonTech)

```
Browser → Vercel (frontend + API serverless) → NeonTech PostgreSQL
                                             → Upstash Redis (optional)
```

**Chi phí: $0/tháng** (free tier tất cả)

### Nhanh nhất (5 bước)

```bash
# 1. Push lên GitHub
git init && git add . && git commit -m "init" && git push

# 2. Import vào vercel.com → New Project → Other framework

# 3. Thêm env vars trong Vercel Dashboard:
#    DATABASE_URL = postgresql://...@xxx.neon.tech/neondb?sslmode=require
#    JWT_SECRET_KEY = <chuỗi ngẫu nhiên 64 ký tự>
#    ADMIN_PASSWORD = <mật khẩu admin>

# 4. Redeploy

# 5. Seed database
set DATABASE_URL=postgresql://...neon.tech/...
cd backend && python seed_data.py
```

> 📄 Xem hướng dẫn chi tiết: [docs/DEPLOY.md](docs/DEPLOY.md)

---

## Tài liệu PRD

| File | Nội dung |
|------|----------|
| [PRD-01_Overview.md](docs/PRD-01_Overview.md) | Tổng quan, kiến trúc, schema DB |
| [PRD-02_Auth.md](docs/PRD-02_Auth.md) | Xác thực — JWT, bcrypt, profile |
| [PRD-03_Tarot.md](docs/PRD-03_Tarot.md) | Module Tarot — 78 lá bài, AI |
| [PRD-04_Astrology.md](docs/PRD-04_Astrology.md) | Module Chiêm Tinh |
| [PRD-05_Numerology.md](docs/PRD-05_Numerology.md) | Module Thần Số Học |
| [PRD-06_Tokens.md](docs/PRD-06_Tokens.md) | Hệ thống Token |
| [PRD-07_Admin.md](docs/PRD-07_Admin.md) | Module Admin |
| [PRD-08_UserProfile.md](docs/PRD-08_UserProfile.md) | Profile & Tokens UI |
| [DEPLOY.md](docs/DEPLOY.md) | **Hướng dẫn deploy Vercel + NeonTech** |

---

## Khắc phục sự cố thường gặp

| Lỗi | Nguyên nhân | Fix |
|-----|-------------|-----|
| `ERR_EMPTY_RESPONSE` ở localhost:5500 | Frontend server chưa chạy | Chạy `npm run dev` |
| `password auth failed` cho PostgreSQL | Sai port (5432 vs 5433) | Dùng port 5433 cho dev |
| `pydantic-core` compile error | Python 3.14, chưa có wheel | Đã fix: `pip --prefer-binary` |
| `psycopg2-binary` compile error | Python 3.14 | Đã fix: dùng `psycopg[binary]>=3.1` |
| Trang trắng sau đăng nhập | Token cũ không hợp lệ | Chạy `localStorage.clear()` trong F12 Console |
| `failed to resolve host 'postgres'` | Seed chạy không có env | Chạy `npm run seed` (tự copy .env) |

---

*© 2026 Tư Vấn Tương Lai · Mọi tư vấn chỉ mang tính giải trí và tham khảo.*
