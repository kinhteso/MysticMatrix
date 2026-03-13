from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from datetime import datetime
from core.database import Base


class TarotCard(Base):
    __tablename__ = "tarot_cards"

    id = Column(Integer, primary_key=True, index=True)
    name_vi = Column(String(100), nullable=False)
    name_en = Column(String(100), nullable=False)
    arcana_type = Column(String(20), nullable=False)    # major | minor
    card_number = Column(Integer, nullable=True)
    suit = Column(String(30), nullable=True)            # wands | cups | swords | pentacles
    meaning_upright = Column(Text, nullable=False)
    meaning_reversed = Column(Text, nullable=False)
    keywords_upright = Column(String(255), nullable=True)
    keywords_reversed = Column(String(255), nullable=True)
    image_emoji = Column(String(10), nullable=True)
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ZodiacSign(Base):
    __tablename__ = "zodiac_signs"

    id = Column(Integer, primary_key=True, index=True)
    name_vi = Column(String(50), nullable=False)
    name_en = Column(String(50), nullable=False)
    symbol = Column(String(10), nullable=False)
    date_range = Column(String(50), nullable=False)
    element = Column(String(20), nullable=False)        # fire | earth | air | water
    ruling_planet = Column(String(50), nullable=False)
    personality = Column(Text, nullable=False)
    strengths = Column(Text, nullable=True)
    weaknesses = Column(Text, nullable=True)
    love_compatibility = Column(String(255), nullable=True)
    weekly_prediction = Column(Text, nullable=True)
    monthly_prediction = Column(Text, nullable=True)
    lucky_number = Column(String(20), nullable=True)
    lucky_color = Column(String(50), nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class NumerologyMeaning(Base):
    __tablename__ = "numerology_meanings"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(Integer, unique=True, nullable=False)   # 1-9, 11, 22, 33
    name = Column(String(100), nullable=False)
    life_path_meaning = Column(Text, nullable=False)
    expression_meaning = Column(Text, nullable=False)
    soul_meaning = Column(Text, nullable=False)
    strengths = Column(Text, nullable=True)
    challenges = Column(Text, nullable=True)
    career_advice = Column(Text, nullable=True)
    love_advice = Column(Text, nullable=True)
    is_master_number = Column(Boolean, default=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
