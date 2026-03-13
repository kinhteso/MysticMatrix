@echo off
chcp 65001 >nul
echo ==========================================
echo   Tu Van Tuong Lai - Seed Default Accounts
echo ==========================================
echo.

cd /d "%~dp0backend"

echo [1/2] Copy .env.dev -> .env.local...
if exist "..\\.env.dev" (
    copy /Y "..\\.env.dev" ".env.local" >nul
    echo OK: .env.local updated
) else (
    echo WARN: .env.dev khong tim thay, dung .env.local hien tai
)

echo [2/2] Chay seed_data.py...
python seed_data.py
if %ERRORLEVEL% NEQ 0 (
    echo FAILED: seed_data.py that bai. Dam bao Docker dang chay va dev.py da chay truoc!
    pause
    exit /b 1
)

echo.
echo ==========================================
echo  Hoan tat! Tai khoan da duoc tao:
echo  - admin@tarot.vn      / Admin@123  (admin)
echo  - admin2@tarot.vn     / Anh12345   (admin)
echo  - phungtuananh3333... / Anh12345   (user)
echo ==========================================
pause

echo.
echo ==========================================
echo  Hoan tat! Tai khoan da duoc tao:
echo  - admin2@tarot.vn    / Anh12345  (admin)
echo  - phungtuananh3333@gmail.com / Anh12345 (user)
echo ==========================================
pause
