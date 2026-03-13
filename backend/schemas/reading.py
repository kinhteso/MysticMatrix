from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import date, datetime


class TarotDrawRequest(BaseModel):
    num_cards: int = 1          # 1, 3, hoặc 10 (Celtic Cross)
    question: Optional[str] = None


class AstrologyRequest(BaseModel):
    birthdate: str              # "YYYY-MM-DD"
    question: Optional[str] = None


class NumerologyRequest(BaseModel):
    full_name: str
    birthdate: str              # "YYYY-MM-DD"


class AIReadingRequest(BaseModel):
    reading_id: int             # ID từ lịch sử đọc bài
    extra_question: Optional[str] = None


class ReadingResponse(BaseModel):
    id: int
    reading_type: str
    reading_subtype: Optional[str]
    result_data: Any
    ai_generated: int
    tokens_spent: int
    created_at: datetime

    class Config:
        from_attributes = True


class ReadingListResponse(BaseModel):
    items: List[ReadingResponse]
    total: int
    page: int
    page_size: int
