from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from core.database import get_db
from core.dependencies import get_current_user
from models.user import User
from models.content import ZodiacSign
from models.reading_history import ReadingHistory
from services.token_service import deduct_tokens
from services.ai_service import generate_ai_reading, get_config
from schemas.reading import AstrologyRequest, ReadingResponse

router = APIRouter(prefix="/astrology", tags=["Chiêm Tinh"])

# Ngày bắt đầu 12 cung (tính theo tháng/ngày)
ZODIAC_DATE_MAP = [
    (3, 21, 4, 19, "Bạch Dương"),
    (4, 20, 5, 20, "Kim Ngưu"),
    (5, 21, 6, 20, "Song Tử"),
    (6, 21, 7, 22, "Cự Giải"),
    (7, 23, 8, 22, "Sư Tử"),
    (8, 23, 9, 22, "Xử Nữ"),
    (9, 23, 10, 22, "Thiên Bình"),
    (10, 23, 11, 21, "Bọ Cạp"),
    (11, 22, 12, 21, "Nhân Mã"),
    (12, 22, 12, 31, "Ma Kết"),
    (1, 1, 1, 19, "Ma Kết"),
    (1, 20, 2, 18, "Bảo Bình"),
    (2, 19, 3, 20, "Song Ngư"),
]


def get_zodiac_name_from_date(birthdate_str: str) -> str:
    try:
        bd = datetime.strptime(birthdate_str, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Định dạng ngày sinh không hợp lệ (YYYY-MM-DD)")

    m, d = bd.month, bd.day
    for sm, sd, em, ed, name in ZODIAC_DATE_MAP:
        if (m == sm and d >= sd) or (m == em and d <= ed):
            return name
    return "Ma Kết"


@router.get("/signs")
def get_all_signs(db: Session = Depends(get_db)):
    """Lấy danh sách 12 cung hoàng đạo."""
    signs = db.query(ZodiacSign).all()
    return [
        {
            "id": s.id, "name_vi": s.name_vi, "name_en": s.name_en,
            "symbol": s.symbol, "date_range": s.date_range,
            "element": s.element, "ruling_planet": s.ruling_planet,
            "lucky_number": s.lucky_number, "lucky_color": s.lucky_color,
        }
        for s in signs
    ]


@router.get("/signs/{sign_id}")
def get_sign_detail(sign_id: int, db: Session = Depends(get_db)):
    sign = db.query(ZodiacSign).filter(ZodiacSign.id == sign_id).first()
    if not sign:
        raise HTTPException(status_code=404, detail="Không tìm thấy cung hoàng đạo")
    return sign


@router.post("/predict", response_model=ReadingResponse)
async def predict_astrology(
    data: AstrologyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Dự đoán chiêm tinh theo ngày sinh (trừ 15 token)."""
    deduct_tokens(db, current_user, 15, "Xem chiêm tinh cá nhân")

    zodiac_name = get_zodiac_name_from_date(data.birthdate)
    sign = db.query(ZodiacSign).filter(ZodiacSign.name_vi == zodiac_name).first()

    if not sign:
        raise HTTPException(status_code=500, detail="Không tìm thấy dữ liệu cung hoàng đạo")

    result_data = {
        "birthdate": data.birthdate,
        "question": data.question,
        "zodiac": {
            "name_vi": sign.name_vi, "name_en": sign.name_en,
            "symbol": sign.symbol, "date_range": sign.date_range,
            "element": sign.element, "ruling_planet": sign.ruling_planet,
            "personality": sign.personality, "strengths": sign.strengths,
            "weaknesses": sign.weaknesses,
            "love_compatibility": sign.love_compatibility,
            "weekly_prediction": sign.weekly_prediction,
            "monthly_prediction": sign.monthly_prediction,
            "lucky_number": sign.lucky_number, "lucky_color": sign.lucky_color,
        },
        "ai_interpretation": None,
    }

    # Thử gọi AI nếu được bật
    system_prompt = get_config(db, "ai_system_prompt_astrology",
        "Bạn là nhà chiêm tinh học người Việt.")
    question = data.question or "Vận mệnh tổng quan"
    user_prompt = f"Cung hoàng đạo: {sign.name_vi} ({sign.name_en})\nCâu hỏi: {question}\nNgày sinh: {data.birthdate}"
    ai_text = await generate_ai_reading(db, system_prompt, user_prompt)
    if ai_text:
        result_data["ai_interpretation"] = ai_text

    reading = ReadingHistory(
        user_id=current_user.id,
        reading_type="astrology",
        reading_subtype="zodiac_predict",
        input_data={"birthdate": data.birthdate, "question": data.question},
        result_data=result_data,
        ai_generated=1 if ai_text else 0,
        tokens_spent=15,
    )
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading
