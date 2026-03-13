import random
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_user
from models.user import User
from models.content import TarotCard
from models.reading_history import ReadingHistory
from services.token_service import deduct_tokens
from services.ai_service import generate_ai_reading, get_config
from schemas.reading import TarotDrawRequest, ReadingResponse

router = APIRouter(prefix="/tarot", tags=["Tarot"])

# Token cost table
DRAW_COSTS = {1: 5, 3: 10, 10: 30}


@router.get("/cards")
def get_all_cards(db: Session = Depends(get_db)):
    """Lấy toàn bộ danh sách lá bài."""
    cards = db.query(TarotCard).filter(TarotCard.is_active == True).all()
    return [
        {
            "id": c.id, "name_vi": c.name_vi, "name_en": c.name_en,
            "arcana_type": c.arcana_type, "suit": c.suit,
            "card_number": c.card_number, "image_emoji": c.image_emoji,
            "keywords_upright": c.keywords_upright,
        }
        for c in cards
    ]


@router.post("/draw", response_model=ReadingResponse)
def draw_cards(
    data: TarotDrawRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Rút bài Tarot ngẫu nhiên và trừ token."""
    num = data.num_cards if data.num_cards in DRAW_COSTS else 1
    cost = DRAW_COSTS[num]

    deduct_tokens(db, current_user, cost, f"Rút {num} lá Tarot")

    all_cards = db.query(TarotCard).filter(TarotCard.is_active == True).all()
    if len(all_cards) < num:
        raise HTTPException(status_code=500, detail="Không đủ lá bài trong hệ thống")

    drawn = random.sample(all_cards, num)
    cards_result = []
    for card in drawn:
        reversed_card = random.choice([True, False])
        cards_result.append({
            "id": card.id,
            "name_vi": card.name_vi,
            "name_en": card.name_en,
            "image_emoji": card.image_emoji,
            "arcana_type": card.arcana_type,
            "suit": card.suit,
            "reversed": reversed_card,
            "meaning": card.meaning_reversed if reversed_card else card.meaning_upright,
            "keywords": card.keywords_reversed if reversed_card else card.keywords_upright,
        })

    result_data = {
        "question": data.question,
        "num_cards": num,
        "cards": cards_result,
        "ai_interpretation": None,
    }

    reading = ReadingHistory(
        user_id=current_user.id,
        reading_type="tarot",
        reading_subtype=f"{num}_card",
        input_data={"question": data.question, "num_cards": num},
        result_data=result_data,
        ai_generated=0,
        tokens_spent=cost,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading


@router.post("/ai-reading/{reading_id}", response_model=ReadingResponse)
async def get_ai_reading(
    reading_id: int,
    extra_question: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Gọi AI để phân tích sâu hơn kết quả rút bài."""
    reading = db.query(ReadingHistory).filter(
        ReadingHistory.id == reading_id,
        ReadingHistory.user_id == current_user.id,
        ReadingHistory.reading_type == "tarot",
    ).first()
    if not reading:
        raise HTTPException(status_code=404, detail="Không tìm thấy lịch sử xem bài")
    if reading.ai_generated == 1:
        raise HTTPException(status_code=400, detail="Lần xem này đã được AI phân tích rồi")

    # Trừ thêm 20 token cho AI
    deduct_tokens(db, current_user, 20, "AI phân tích Tarot")

    system_prompt = get_config(db, "ai_system_prompt_tarot",
        "Bạn là chuyên gia đọc bài Tarot người Việt. Hãy giải nghĩa lá bài theo góc nhìn tâm linh phương Đông, dùng ngôn ngữ tiếng Việt thân thiện và sâu sắc.")

    cards = reading.result_data.get("cards", [])
    card_names = ", ".join([f"{c['name_vi']} ({'ngược' if c['reversed'] else 'thuận'})" for c in cards])
    question = reading.result_data.get("question") or extra_question or "Tổng quan vận mệnh"

    user_prompt = f"Câu hỏi: {question}\nCác lá bài rút được: {card_names}\nHãy phân tích chi tiết và đưa ra lời khuyên."

    ai_text = await generate_ai_reading(db, system_prompt, user_prompt)

    updated_result = reading.result_data.copy()
    updated_result["ai_interpretation"] = ai_text or "AI hiện chưa được kích hoạt. Vui lòng liên hệ admin."

    reading.result_data = updated_result
    reading.ai_generated = 1
    reading.tokens_spent += 20
    db.commit()
    db.refresh(reading)
    return reading
