#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dev.py - Script khởi động môi trường DEV local
Chạy: python dev.py

Sẽ khởi động:
  1. Docker Compose (PostgreSQL + Redis)
  2. FastAPI backend  (http://localhost:8000)
  3. Frontend server  (http://localhost:5500)

Nhấn Ctrl+C để dừng tất cả.
"""

import os
import sys
import io
import time
import shutil
import signal
import subprocess
import threading
from pathlib import Path

# Fix Unicode output on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

ROOT = Path(__file__).parent
BACKEND_DIR = ROOT / "backend"
FRONTEND_DIR = ROOT / "frontend"
ENV_DEV = ROOT / ".env.dev"
ENV_BACKEND = BACKEND_DIR / ".env.local"

# ─── Colors ──────────────────────────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
PURPLE = "\033[95m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

def log(prefix_color, prefix, msg):
    print(f"{prefix_color}{BOLD}[{prefix}]{RESET} {msg}", flush=True)

def log_db(msg):  log(CYAN,   "DB ", msg)
def log_api(msg): log(GREEN,  "API", msg)
def log_web(msg): log(PURPLE, "WEB", msg)
def log_err(msg): log(RED,    "ERR", msg)
def log_sys(msg): log(YELLOW, "SYS", msg)

# ─── Process tracking ────────────────────────────────────────────────────────
processes: list[subprocess.Popen] = []

def cleanup(sig=None, frame=None):
    log_sys("Đang dừng tất cả dịch vụ...")
    for p in processes:
        try:
            p.terminate()
        except Exception:
            pass
    time.sleep(1)
    log_sys("Dừng Docker Compose...")
    subprocess.run(
        ["docker", "compose", "-f", "docker-compose.dev.yml", "down"],
        cwd=ROOT,
        capture_output=True,
    )
    log_sys("✓ Đã dừng hết. Tạm biệt!")
    sys.exit(0)

signal.signal(signal.SIGINT,  cleanup)
signal.signal(signal.SIGTERM, cleanup)

# ─── Helpers ────────────────────────────────────────────────────────────────
def check_docker():
    if not shutil.which("docker"):
        log_err("Không tìm thấy 'docker'. Hãy cài Docker Desktop và đảm bảo daemon đang chạy.")
        sys.exit(1)

def copy_env():
    """Copy .env.dev → backend/.env.local để uvicorn load."""
    shutil.copy2(ENV_DEV, ENV_BACKEND)
    log_sys(f"Copied .env.dev → backend/.env.local")

def stream_output(proc: subprocess.Popen, prefix_fn):
    """Hiển thị output của subprocess theo thời gian thực."""
    for line in iter(proc.stdout.readline, b""):
        msg = line.decode("utf-8", errors="replace").rstrip()
        if msg:
            prefix_fn(msg)

# ─── Services ────────────────────────────────────────────────────────────────
def start_databases():
    log_db("Khởi động PostgreSQL + Redis ...")
    proc = subprocess.Popen(
        ["docker", "compose", "-f", "docker-compose.dev.yml", "up", "--wait"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    processes.append(proc)
    proc.wait()
    if proc.returncode == 0:
        log_db("✓ PostgreSQL + Redis đã sẵn sàng!")
    else:
        log_err(f"Docker Compose thất bại (exit {proc.returncode}). Kiểm tra Docker Desktop đang chạy.")
        sys.exit(1)

def start_backend():
    log_api("Cài Python dependencies ...")
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q", "--prefer-binary"],
        cwd=BACKEND_DIR,
        check=True,
    )
    log_api("Khởi động FastAPI trên http://localhost:8000 ...")
    proc = subprocess.Popen(
        [
            sys.executable, "-m", "uvicorn", "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
            "--env-file", str(ENV_BACKEND),
        ],
        cwd=BACKEND_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    processes.append(proc)
    threading.Thread(target=stream_output, args=(proc, log_api), daemon=True).start()
    return proc

def start_frontend():
    time.sleep(2)  # Đợi backend khởi động trước
    log_web("Khởi động Frontend server trên http://localhost:5500 ...")
    # Dùng Python http.server module (built-in, không cần cài thêm)
    proc = subprocess.Popen(
        [sys.executable, "-m", "http.server", "5500", "--directory", str(FRONTEND_DIR)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    processes.append(proc)
    threading.Thread(target=stream_output, args=(proc, log_web), daemon=True).start()
    return proc

# ─── Main ────────────────────────────────────────────────────────────────────
def main():
    print()
    print(f"{BOLD}{CYAN}==========================================={RESET}")
    print(f"{BOLD}{CYAN}   Tu Van Tuong Lai - DEV Mode            {RESET}")
    print(f"{BOLD}{CYAN}==========================================={RESET}")
    print()

    check_docker()
    copy_env()

    # 1. Khởi động DB (đồng bộ, đợi healthcheck xong)
    start_databases()

    # 2. Khởi động Backend
    api_proc = start_backend()
    # 3. Khởi động Frontend
    web_proc = start_frontend()

    print()
    log_sys(f"{GREEN}✓ Môi trường DEV đã sẵn sàng!{RESET}")
    log_sys(f"  Backend API : {CYAN}http://localhost:8000{RESET}")
    log_sys(f"  API Docs    : {CYAN}http://localhost:8000/docs{RESET}")
    log_sys(f"  Frontend    : {CYAN}http://localhost:5500{RESET}")
    print()
    log_sys("Nhấn Ctrl+C để dừng tất cả dịch vụ.\n")

    # Giữ chương trình chạy, monitor processes
    while True:
        if api_proc.poll() is not None:
            log_err(f"Backend đã thoát (exit {api_proc.returncode}). Kiểm tra lỗi ở trên.")
            break
        if web_proc.poll() is not None:
            log_err(f"Frontend server đã thoát (exit {web_proc.returncode}).")
            break
        time.sleep(2)

    cleanup()


if __name__ == "__main__":
    main()
