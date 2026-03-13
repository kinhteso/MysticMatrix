from sqlalchemy.orm import Session
from models.user import User
from models.token_transaction import TokenTransaction
from fastapi import HTTPException, status


def deduct_tokens(db: Session, user: User, amount: int, reason: str = "Sử dụng dịch vụ") -> User:
    """Trừ tokens từ tài khoản user. Raise HTTPException nếu không đủ token."""
    if user.token_balance < amount:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Không đủ token. Số dư: {user.token_balance}, cần: {amount}"
        )
    user.token_balance -= amount
    transaction = TokenTransaction(
        user_id=user.id,
        amount=-amount,
        transaction_type="deduct",
        reason=reason,
        balance_after=user.token_balance,
    )
    db.add(transaction)
    db.commit()
    db.refresh(user)
    return user


def add_tokens(
    db: Session,
    user: User,
    amount: int,
    reason: str = "Nạp token",
    transaction_type: str = "topup",
    payment_method: str = "admin",
    payment_ref: str = None,
) -> User:
    """Cộng tokens vào tài khoản user."""
    user.token_balance += amount
    transaction = TokenTransaction(
        user_id=user.id,
        amount=amount,
        transaction_type=transaction_type,
        reason=reason,
        balance_after=user.token_balance,
        payment_method=payment_method,
        payment_ref=payment_ref,
    )
    db.add(transaction)
    db.commit()
    db.refresh(user)
    return user
