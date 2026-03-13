from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_user
from models.user import User
from models.content import NumerologyMeaning
from models.reading_history import ReadingHistory
from services.token_service import deduct_tokens
from services.ai_service import generate_ai_reading, get_config
from schemas.reading import NumerologyRequest, ReadingResponse

router = APIRouter(prefix="/numerology", tags=["Thần Số Học"])

MASTER_NUMBERS = {11, 22, 33}


def calculate_life_path_number(birthdate_str: str) -> int:
    """Tính số chủ đạo (Life Path Number) từ ngày sinh."""
    try:
        bd = datetime.strptime(birthdate_str, "%Y-%m-%d")
    except ValueError:
        raise HTTPException(status_code=400, detail="Định dạng ngày sinh không hợp lệ (YYYY-MM-DD)")

    digits = [int(d) for d in birthdate_str.replace("-", "") if d.isdigit()]
    total = sum(digits)

    # Reduce to single digit or master number
    while total > 9 and total not in MASTER_NUMBERS:
        total = sum(int(d) for d in str(total))
    return total


def calculate_expression_number(full_name: str) -> int:
    """Tính số biểu đạt (Expression Number) từ họ tên."""
    # Pythagorean numerology mapping
    mapping = {
        'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6, 'G': 7, 'H': 8, 'I': 9,
        'J': 1, 'K': 2, 'L': 3, 'M': 4, 'N': 5, 'O': 6, 'P': 7, 'Q': 8, 'R': 9,
        'S': 1, 'T': 2, 'U': 3, 'V': 4, 'W': 5, 'X': 6, 'Y': 7, 'Z': 8,
        # Thêm ký tự tiếng Việt phổ biến
        'Ă': 1, 'Â': 1, 'Đ': 4, 'Ê': 5, 'Ô': 6, 'Ơ': 6, 'Ư': 3,
    }
    total = sum(mapping.get(c.upper(), 0) for c in full_name if c.isalpha())
    while total > 9 and total not in MASTER_NUMBERS:
        total = sum(int(d) for d in str(total))
    return total if total > 0 else 1


@router.get("/meanings")
def get_all_meanings(db: Session = Depends(get_db)):
    """Lấy danh sách ý nghĩa các số."""
    meanings = db.query(NumerologyMeaning).order_by(NumerologyMeaning.number).all()
    return [
        {
            "id": m.id, "number": m.number, "name": m.name,
            "is_master_number": m.is_master_number,
            "life_path_meaning": m.life_path_meaning,
            "strengths": m.strengths, "challenges": m.challenges,
        }
        for m in meanings
    ]


@router.post("/calculate", response_model=ReadingResponse)
async def calculate_numerology(
    data: NumerologyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Tính thần số học từ tên và ngày sinh (trừ 10 token)."""
    deduct_tokens(db, current_user, 10, "Tính thần số học")

    life_path = calculate_life_path_number(data.birthdate)
    expression = calculate_expression_number(data.full_name)

    life_meaning = db.query(NumerologyMeaning).filter(NumerologyMeaning.number == life_path).first()
    expr_meaning = db.query(NumerologyMeaning).filter(NumerologyMeaning.number == expression).first()

    result_data = {
        "full_name": data.full_name,
        "birthdate": data.birthdate,
        "life_path_number": life_path,
        "expression_number": expression,
        "life_path_meaning": {
            "number": life_path,
            "name": life_meaning.name if life_meaning else f"Số {life_path}",
            "meaning": life_meaning.life_path_meaning if life_meaning else "",
            "strengths": life_meaning.strengths if life_meaning else "",
            "challenges": life_meaning.challenges if life_meaning else "",
            "career_advice": life_meaning.career_advice if life_meaning else "",
            "love_advice": life_meaning.love_advice if life_meaning else "",
        } if life_meaning else None,
        "expression_meaning": {
            "number": expression,
            "name": expr_meaning.name if expr_meaning else f"Số {expression}",
            "meaning": expr_meaning.expression_meaning if expr_meaning else "",
        } if expr_meaning else None,
        "ai_interpretation": None,
    }

    # AI interpretation
    system_prompt = get_config(db, "ai_system_prompt_numerology",
        "Bạn là chuyên gia thần số học người Việt.")
    user_prompt = (
        f"Họ tên: {data.full_name}\nNgày sinh: {data.birthdate}\n"
        f"Số chủ đạo: {life_path}, Số biểu đạt: {expression}\n"
        f"Hãy phân tích chi tiết ý nghĩa các con số này."
    )
    ai_text = await generate_ai_reading(db, system_prompt, user_prompt)
    if ai_text:
        result_data["ai_interpretation"] = ai_text

    reading = ReadingHistory(
        user_id=current_user.id,
        reading_type="numerology",
        reading_subtype="life_path",
        input_data={"full_name": data.full_name, "birthdate": data.birthdate},
        result_data=result_data,
        ai_generated=1 if ai_text else 0,
        tokens_spent=10,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading
