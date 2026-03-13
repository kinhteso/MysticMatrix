"""
Vercel entry point cho FastAPI backend.
Vercel gọi file này thông qua vercel.json routes.
"""
import sys
import os

# Thêm thư mục backend vào Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from main import app  # noqa: E402 — import sau khi set sys.path
