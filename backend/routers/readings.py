from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_user
from models.user import User
from models.reading_history import ReadingHistory
from schemas.reading import ReadingListResponse, ReadingResponse
from typing import List

router = APIRouter(prefix="/readings", tags=["Lịch sử xem bài"])


@router.get("/history", response_model=ReadingListResponse)
def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    reading_type: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(ReadingHistory).filter(ReadingHistory.user_id == current_user.id)
    if reading_type:
        query = query.filter(ReadingHistory.reading_type == reading_type)

    total = query.count()
    items = query.order_by(ReadingHistory.created_at.desc()) \
                 .offset((page - 1) * page_size).limit(page_size).all()

    return ReadingListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/history/{reading_id}", response_model=ReadingResponse)
def get_reading_detail(
    reading_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    reading = db.query(ReadingHistory).filter(
        ReadingHistory.id == reading_id,
        ReadingHistory.user_id == current_user.id,
    ).first()
    if not reading:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử xem bài")
    return reading
