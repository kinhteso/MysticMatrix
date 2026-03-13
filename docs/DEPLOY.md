# Hướng Dẫn Deploy: Vercel + NeonTech

## Kết quả mong đợi

```
https://your-app.vercel.app        ← Frontend (HTML/JS/CSS)
https://your-app.vercel.app/api/*  ← Backend FastAPI
https://your-db.neon.tech          ← PostgreSQL
```

---

## Bước 1: Tạo database trên NeonTech (5 phút)

1. Vào [https://neon.tech](https://neon.tech) → **Sign up free** (dùng GitHub)
2. **New Project** → đặt tên → chọn region gần nhất (Asia/Singapore)
3. Sau khi tạo xong, copy **Connection string**:
   ```
   postgresql://user:password@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```
4. Lưu lại — sẽ dùng ở Bước 3

---

## Bước 2: Tạo Redis trên Upstash (tuỳ chọn, 3 phút)

> Redis được dùng cho caching — nếu không điền thì ứng dụng vẫn hoạt động, chỉ không có cache.

1. Vào [https://console.upstash.com](https://console.upstash.com) → **Create Database**
2. Chọn **Redis** → region gần nhất → chọn **TLS**
3. Copy **Redis URL** dạng: `rediss://default:TOKEN@xxx.upstash.io:6380`

---

## Bước 3: Triển khai lên Vercel (10 phút)

### 3a. Push code lên GitHub

```bash
# Lần đầu
git init
git add .
git commit -m "feat: initial deployment"
git remote add origin https://github.com/your-username/tu-van-tuong-lai.git
git push -u origin main
```

### 3b. Import vào Vercel

1. Vào [https://vercel.com](https://vercel.com) → **Add New Project**
2. **Import** repository GitHub vừa tạo
3. **Framework Preset**: chọn **Other** (không phải Next.js)
4. **Root Directory**: để trống (/)
5. Nhấn **Deploy** lần đầu (sẽ fail — bình thường, cần thêm env vars)

### 3c. Thêm Environment Variables

Vào Vercel Project → **Settings** → **Environment Variables**, thêm:

| Key | Value |
|-----|-------|
| `DATABASE_URL` | Connection string từ NeonTech (bước 1) |
| `JWT_SECRET_KEY` | Chuỗi ngẫu nhiên 64+ ký tự |
| `ADMIN_EMAIL` | admin@tarot.vn |
| `ADMIN_PASSWORD` | Mật khẩu admin |
| `FREE_TOKENS_ON_REGISTER` | 100 |
| `AI_ENABLED` | false |
| `REDIS_URL` | URL từ Upstash (tuỳ chọn) |

### 3d. Redeploy

Vào **Deployments** → chọn deployment mới nhất → **Redeploy**

---

## Bước 4: Seed database NeonTech (2 phút)

Sau khi Vercel deploy thành công, seed data vào NeonTech:

```bash
# Thêm DATABASE_URL NeonTech vào .env.local tạm thời
# rồi chạy seed từ máy local
cd backend
set DATABASE_URL=postgresql://user:pass@xxx.neon.tech/neondb?sslmode=require
set PYTHONUTF8=1
python seed_data.py
```

Hoặc dùng [Vercel CLI](https://vercel.com/docs/cli):
```bash
npx vercel env pull .env.production.local
# Sau đó chạy seed với env đó
```

---

## Kiểm tra sau deploy

```bash
# Test backend đang chạy
curl https://your-app.vercel.app/api/health

# Test frontend
# Vào https://your-app.vercel.app trong trình duyệt
```

---

## Lưu ý quan trọng

> [!WARNING]
> **Vercel Serverless Limitations:**
> - Timeout: 10 giây (free) / 60 giây (Pro)
> - Cold start: 1-3 giây lần đầu
> - Không có persistent file system

> [!NOTE]
> **NeonTech Autosuspend:**
> NeonTech tự tắt database sau 5 phút không dùng (free tier).
> Lần request đầu tiên sau khi suspend sẽ chậm 1-2 giây.
> Để tắt: Project Settings → Compute → uncheck "Autosuspend"

---

## Files đã tạo

| File | Mục đích |
|------|---------|
| `vercel.json` | Route config: /api/* → FastAPI, static → frontend |
| `api/index.py` | Vercel serverless entry point |
| `.env.production.template` | Template env vars cho production |
| `.gitignore` | Bảo vệ .env files khỏi commit |
| `package.json` | `npm run dev`, `npm run seed` |
