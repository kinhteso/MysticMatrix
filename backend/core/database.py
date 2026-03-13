from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import settings

def _get_db_url() -> str:
    """
    Đảm bảo DATABASE_URL dùng driver đúng.
    - Nếu URL bắt đầu bằng 'postgresql://' (psycopg2 cũ),
      tự động đổi sang 'postgresql+psycopg://' (psycopg3).
    - Nếu đã có driver suffix thì giữ nguyên.
    """
    url = settings.database_url
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url

def _get_connect_args() -> dict:
    """SSL connect args cho NeonTech (URL có sslmode=require)."""
    url = settings.database_url
    if "sslmode=require" in url or "neon.tech" in url:
        return {"sslmode": "require"}
    return {}

engine = create_engine(
    _get_db_url(),
    connect_args=_get_connect_args(),
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all tables in the database."""
    from models import user, package, token_transaction, reading_history, content, system_config  # noqa
    Base.metadata.create_all(bind=engine)
