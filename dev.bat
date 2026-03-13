@echo off
chcp 65001 >nul
title Tu Van Tuong Lai - DEV Mode
echo.
echo ====================================
echo   Tu Van Tuong Lai - DEV Mode
echo ====================================
echo.

REM Chạy dev.py bằng Python
python "%~dp0dev.py"

echo.
echo Press any key to close...
pause >nul
