from sqlalchemy import Column, Integer, String, BigInteger, JSON
from core.database import Base


class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)          # Free, Basic, Pro, VIP
    display_name = Column(String(100), nullable=False)
    free_tokens = Column(BigInteger, default=100, nullable=False)
    price_per_100_tokens = Column(Integer, default=5000, nullable=False)  # VND
    features = Column(JSON, default=list)                           # ["tarot_1", "numerology", ...]
    is_unlimited = Column(Integer, default=0)                       # 1 = VIP unlimited
    sort_order = Column(Integer, default=0)
