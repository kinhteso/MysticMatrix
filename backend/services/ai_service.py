from sqlalchemy.orm import Session
from models.system_config import SystemConfig
from typing import Optional
import logging

logger = logging.getLogger(__name__)


def get_config(db: Session, key: str, default: str = "") -> str:
    """Lấy giá trị config từ DB theo key."""
    cfg = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    return cfg.value if cfg and cfg.value else default


async def generate_ai_reading(
    db: Session,
    system_prompt: str,
    user_prompt: str,
) -> Optional[str]:
    """
    Gọi AI (OpenAI hoặc Gemini) để tạo nội dung tư vấn.
    Trả về None nếu AI disabled hoặc có lỗi.
    """
    ai_enabled = get_config(db, "ai_enabled", "false").lower() == "true"
    if not ai_enabled:
        return None

    provider = get_config(db, "ai_provider", "openai")
    api_key = get_config(db, "ai_api_key", "")
    model = get_config(db, "ai_model", "gpt-4o")
    max_tokens = int(get_config(db, "ai_max_tokens", "1000"))
    temperature = float(get_config(db, "ai_temperature", "0.7"))

    if not api_key:
        logger.warning("AI enabled nhưng chưa cấu hình API Key")
        return None

    try:
        if provider == "openai":
            return await _call_openai(api_key, model, system_prompt, user_prompt, max_tokens, temperature)
        elif provider == "gemini":
            return await _call_gemini(api_key, model, system_prompt, user_prompt, max_tokens)
        else:
            logger.error(f"Provider không hợp lệ: {provider}")
            return None
    except Exception as e:
        logger.error(f"Lỗi AI: {e}")
        return None


async def _call_openai(api_key: str, model: str, system_prompt: str, user_prompt: str, max_tokens: int, temperature: float) -> str:
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=api_key)
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return response.choices[0].message.content.strip()


async def _call_gemini(api_key: str, model: str, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
    import google.generativeai as genai
    genai.configure(api_key=api_key)
    gemini_model = genai.GenerativeModel(
        model_name=model,
        system_instruction=system_prompt,
    )
    response = await gemini_model.generate_content_async(
        user_prompt,
        generation_config={"max_output_tokens": max_tokens},
    )
    return response.text.strip()
