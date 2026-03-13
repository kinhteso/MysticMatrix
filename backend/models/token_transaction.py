from sqlalchemy import Column, Integer, String, BigInteger, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from core.database import Base


class TokenTransaction(Base):
    __tablename__ = "token_transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    amount = Column(BigInteger, nullable=False)         # positive = add, negative = deduct
    transaction_type = Column(String(30), nullable=False)  # deduct | topup | admin_grant | register_bonus
    reason = Column(String(255), nullable=True)
    balance_after = Column(BigInteger, nullable=False)
    payment_method = Column(String(50), nullable=True)  # bank_transfer | momo | vnpay | admin
    payment_ref = Column(String(100), nullable=True)    # external payment reference
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="transactions")
