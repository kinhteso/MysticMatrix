from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # App
    app_name: str = "Tư Vấn Tương Lai"
    app_version: str = "1.0.0"
    debug: bool = False
    frontend_url: str = "http://localhost"

    # Database
    database_url: str = "postgresql://tuvan_user:tuvan_pass_2024@localhost:5433/tuvan_db"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # JWT
    jwt_secret_key: str = "tuvan-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440  # 24 hours

    # Admin default (primary)
    admin_email: str = "admin@tarot.vn"
    admin_password: str = "Admin@123"
    admin_username: str = "Administrator"

    # Admin secondary
    admin2_email: str = "admin2@tarot.vn"
    admin2_password: str = "Anh12345"
    admin2_username: str = "Admin"

    # Seeded Google user (Phương án B — đăng nhập bằng form thường)
    google_user_email: str = "phungtuananh3333@gmail.com"
    google_user_password: str = "Anh12345"
    google_user_username: str = "PhungTuanAnh"

    # Tokens
    free_tokens_on_register: int = 100

    # AI defaults (can be overridden via DB config)
    ai_enabled: bool = False
    ai_provider: str = "openai"
    ai_model: str = "gpt-4o"
    ai_api_key: str = ""
    ai_max_tokens: int = 1000
    ai_temperature: float = 0.7

    model_config = {
        "env_file": (".env.local", ".env.dev", ".env"),
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


settings = Settings()
