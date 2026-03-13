from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from core.database import get_db
from core.dependencies import get_current_user
from models.user import User
from models.token_transaction import TokenTransaction

router = APIRouter(prefix="/tokens", tags=["Token"])


@router.get("/balance")
def get_balance(current_user: User = Depends(get_current_user)):
    return {"token_balance": current_user.token_balance, "free_tokens_used": current_user.free_tokens_used}


@router.get("/transactions")
def get_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(TokenTransaction).filter(TokenTransaction.user_id == current_user.id)
    total = query.count()
    items = query.order_by(TokenTransaction.created_at.desc()) \
                 .offset((page - 1) * page_size).limit(page_size).all()
    return {
        "items": [
            {
                "id": t.id,
                "amount": t.amount,
                "transaction_type": t.transaction_type,
                "reason": t.reason,
                "balance_after": t.balance_after,
                "payment_method": t.payment_method,
                "created_at": t.created_at.isoformat(),
            }
            for t in items
        ],
        "total": total,
        "page": page,
        "page_size": page_size,
    }
