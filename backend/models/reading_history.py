from sqlalchemy import Column, Integer, String, BigInteger, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base


class ReadingHistory(Base):
    __tablename__ = "reading_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    reading_type = Column(String(30), nullable=False)   # tarot | astrology | numerology
    reading_subtype = Column(String(50), nullable=True) # e.g. "one_card", "three_card", "celtic_cross"
    input_data = Column(JSON, nullable=True)            # User's input (birthdate, name, etc.)
    result_data = Column(JSON, nullable=True)           # Full result payload
    ai_generated = Column(Integer, default=0)           # 0=static, 1=AI
    tokens_spent = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="readings")
