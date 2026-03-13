---
name: Tu Van Tuong Lai Dev
description: Hướng dẫn phát triển dự án Tư Vấn Tương Lai — nền tảng tư vấn tâm linh trực tuyến (Tarot, Chiêm Tinh, Thần Số Học) với FastAPI backend và HTML/JS frontend.
---

# Skill: Tu Van Tuong Lai Dev

## Tổng quan dự án

**Tư Vấn Tương Lai** là nền tảng tư vấn tâm linh thuần Việt.

- **Backend:** FastAPI (Python 3.12+), PostgreSQL, Redis, JWT auth
- **Frontend:** Vanilla HTML / JavaScript / CSS
- **AI:** OpenAI / Google Gemini (optional, toggle qua system_config)
- **Dev env:** Docker Compose (DB + Cache), Python http.server (Frontend)
- **Root dir:** `d:\D1\AnhPT\AnhPT GGDrive\Antigrativity\Tu van tuong lai\`

## Cấu trúc thư mục

```
backend/
  core/config.py          # Settings (pydantic-settings, đọc .env.local)
  core/database.py        # SQLAlchemy engine + SessionLocal
  core/security.py        # bcrypt+SHA256 hash, JWT create/decode
  core/dependencies.py    # get_current_user, get_current_admin
  models/                 # SQLAlchemy models
  routers/                # API endpoints (7 routers)
  schemas/                # Pydantic request/response schemas
  services/               # token_service.py, ai_service.py
  seed_data.py            # Idempotent seed script
  requirements.txt
  .env.local              # Env vars DEV (không commit)

frontend/
  index.html              # Landing page
  css/                    # Stylesheets
  js/api.js               # API client chúng
  pages/                  # 10 trang: login, register, dashboard, tarot,
                          #         astrology, numerology, history, admin,
                          #         profile, tokens

docs/                     # PRD tài liệu
  PRD-01_Overview.md
  PRD-02_Auth.md
  PRD-03_Tarot.md
  PRD-04_Astrology.md
  PRD-05_Numerology.md
  PRD-06_Tokens.md
  PRD-07_Admin.md
  PRD-08_UserProfile.md   # Profile & Tokens UI (thêm 2026-03-13)

docker-compose.dev.yml    # Dev: chỉ PostgreSQL:5433 + Redis:6379
docker-compose.yml        # Production full stack
dev.py                    # Khởi động toàn bộ môi trường dev
seed.bat                  # Seed accounts (Windows, chạy trực tiếp CMD)
```

## Môi trường dev

### Khởi động

```bash
# Yêu cầu: Docker Desktop đang chạy
python dev.py
```

Sẽ tự động:
1. Chạy `docker compose -f docker-compose.dev.yml up --wait`
2. Cài pip `-r requirements.txt`
3. Khởi động uvicorn (`:8000`) + http.server (`:5500`)

### Ports

| Service | DEV |
|---------|-----|
| Frontend | http://localhost:5500 |
| Backend | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| PostgreSQL | localhost:5433 |
| Redis | localhost:6379 |

### Env file

Backend đọc từ `backend/.env.local`. File `.env.dev` ở root sẽ được copy sang `backend/.env.local` khi chạy `dev.py`.

## Tài khoản mặc định (sau seed)

| Email | Password | Role |
|-------|----------|------|
| admin@tarot.vn | Admin@123 | admin |
| admin2@tarot.vn | Anh12345 | admin |
| phungtuananh3333@gmail.com | Anh12345 | user |

Seed bằng: `python seed_data.py` trong thư mục `backend/` (cần DB online), hoặc chạy `seed.bat`.

## API nhanh

| Module | Endpoint | Auth | Chi phí |
|--------|----------|------|---------|
| Auth | POST `/api/auth/register` | — | — |
| Auth | POST `/api/auth/login` | — | — |
| Auth | GET `/api/auth/me` | JWT | — |
| Tarot | GET `/api/tarot/cards` | — | 0 |
| Tarot | POST `/api/tarot/draw` | JWT | 5/10/30T |
| Tarot | POST `/api/tarot/ai-reading/{id}` | JWT | +20T |
| Chiêm Tinh | POST `/api/astrology/predict` | JWT | 15T |
| Thần Số | POST `/api/numerology/calculate` | JWT | 10T |
| Token | GET `/api/tokens/balance` | JWT | 0 |
| Admin | GET `/api/admin/stats` | Admin | 0 |
| Admin | PUT `/api/admin/users/{id}` | Admin | 0 |
| Admin | POST `/api/admin/users/{id}/tokens` | Admin | 0 |
| Admin | PUT `/api/admin/config/{key}` | Admin | 0 |

## Quy tắc khi code

### Thêm endpoint mới
1. Tạo/chỉnh sửa schema Pydantic trong `schemas/`
2. Thêm logic vào `routers/<module>.py`
3. Nếu có business logic phức tạp → tách vào `services/`
4. Đăng ký router trong `main.py` (nếu router mới)
5. Cập nhật PRD tương ứng trong `docs/`

### Thêm model DB mới
1. Tạo file trong `models/`
2. Import vào `core/database.py` để `create_tables()` nhận diện
3. Thêm seed vào `seed_data.py` nếu cần dữ liệu ban đầu

### Xử lý token
- Luôn dùng `services/token_service.py`: `deduct_tokens()` / `add_tokens()`
- Không trực tiếp update `user.token_balance` ngoài service
- Mọi thay đổi đều phải ghi `TokenTransaction`

### Security
- Route cần auth: `current_user: User = Depends(get_current_user)`
- Route admin: `_: User = Depends(get_current_admin)`
- Password: không bao giờ lưu plain text. Dùng `get_password_hash()` từ `core/security.py`

## AI Integration

AI được điều khiển hoàn toàn qua `system_config` trong DB:
- `ai_enabled`: `"true"` / `"false"`
- `ai_provider`: `"openai"` / `"gemini"`
- `ai_api_key`: key thực tế
- `ai_model`: model name

Thay đổi runtime qua `PUT /api/admin/config/{key}` — không cần restart server.

## Lưu ý đặc biệt Windows

- Lệnh terminal có thể bị ảnh hưởng bởi PowerShell profile restriction
- Dùng `-NoProfile` khi chạy PowerShell: `powershell -NoProfile -Command "..."`
- Hoặc dùng `.bat` files để bypass (chạy trực tiếp cmd.exe)
- Docker Desktop cần khởi động trước khi chạy bất kỳ lệnh Docker nào

## Python Version Compatibility

- Project chạy với Python 3.12+ (khà hơn) và Python 3.14 (beta)
- Python 3.14: dùng `pip install --prefer-binary` (tự đặng trong `dev.py`)
- `requirements.txt` dùng `>=` để cho phép pip resolve được wheel mới hơn cho Python 3.14

## File tài liệu

- [README.md](../../README.md) — tổng quan, quick start
- [docs/PRD-01_Overview.md](../../docs/PRD-01_Overview.md) — kiến trúc, schema, env vars
- [docs/PRD-02_Auth.md](../../docs/PRD-02_Auth.md) — xác thực, JWT, accounts
- [docs/PRD-03_Tarot.md](../../docs/PRD-03_Tarot.md) — module Tarot
- [docs/PRD-04_Astrology.md](../../docs/PRD-04_Astrology.md) — module Chiêm Tinh
- [docs/PRD-05_Numerology.md](../../docs/PRD-05_Numerology.md) — module Thần Số Học
- [docs/PRD-06_Tokens.md](../../docs/PRD-06_Tokens.md) — hệ thống Token
- [docs/PRD-07_Admin.md](../../docs/PRD-07_Admin.md) — module Admin
