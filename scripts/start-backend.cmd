@echo off
REM Script khởi động Backend FastAPI cho môi trường DEV
REM Load .env.dev và chạy uvicorn

cd /d "%~dp0"

echo [DEV] Coping .env.dev to backend/.env.local ...
copy /Y .env.dev backend\.env.local >nul

echo [DEV] Installing Python dependencies ...
cd backend
pip install -r requirements.txt -q

echo [DEV] Starting FastAPI backend on http://localhost:8000 ...
uvicorn main:app --host 0.0.0.0 --port 8000 --reload --env-file .env.local
