from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from core.database import Base


class SystemConfig(Base):
    __tablename__ = "system_config"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=True)
    description = Column(String(255), nullable=True)
    config_type = Column(String(20), default="string")  # string | bool | int | float | secret
    updated_by = Column(Integer, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Default config keys
DEFAULT_CONFIGS = [
    {"key": "ai_enabled", "value": "false", "description": "Bật/tắt tính năng AI", "config_type": "bool"},
    {"key": "ai_provider", "value": "openai", "description": "Nhà cung cấp AI (openai/gemini)", "config_type": "string"},
    {"key": "ai_model", "value": "gpt-4o", "description": "Model AI sử dụng", "config_type": "string"},
    {"key": "ai_api_key", "value": "", "description": "API Key cho nhà cung cấp AI", "config_type": "secret"},
    {"key": "ai_max_tokens", "value": "1000", "description": "Số token tối đa mỗi response AI", "config_type": "int"},
    {"key": "ai_temperature", "value": "0.7", "description": "Độ sáng tạo của AI (0.0-1.0)", "config_type": "float"},
    {"key": "ai_system_prompt_tarot", "value": "Bạn là chuyên gia đọc bài Tarot người Việt. Hãy giải nghĩa lá bài theo góc nhìn tâm linh phương Đông, dùng ngôn ngữ tiếng Việt thân thiện và sâu sắc.", "description": "System prompt cho AI Tarot", "config_type": "string"},
    {"key": "ai_system_prompt_astrology", "value": "Bạn là nhà chiêm tinh học người Việt. Hãy phân tích cung hoàng đạo và dự đoán vận mệnh bằng tiếng Việt, kết hợp cả phương Đông và phương Tây.", "description": "System prompt cho AI Chiêm Tinh", "config_type": "string"},
    {"key": "ai_system_prompt_numerology", "value": "Bạn là chuyên gia thần số học người Việt. Hãy giải nghĩa các con số vũ trụ theo học thuyết thần số học bằng tiếng Việt, rõ ràng và sâu sắc.", "description": "System prompt cho AI Thần Số", "config_type": "string"},
    {"key": "site_name", "value": "Tư Vấn Tương Lai", "description": "Tên website", "config_type": "string"},
    {"key": "maintenance_mode", "value": "false", "description": "Chế độ bảo trì", "config_type": "bool"},
]
