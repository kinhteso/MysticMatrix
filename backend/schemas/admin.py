from pydantic import BaseModel
from typing import Optional, Any, List


class SystemConfigUpdate(BaseModel):
    value: str


class SystemConfigResponse(BaseModel):
    id: int
    key: str
    value: Optional[str]
    description: Optional[str]
    config_type: str

    class Config:
        from_attributes = True


class UserAdminUpdate(BaseModel):
    is_active: Optional[bool] = None
    role: Optional[str] = None
    package_id: Optional[int] = None


class TokenGrantRequest(BaseModel):
    amount: int
    reason: Optional[str] = "Admin cấp token"


class AdminStatsResponse(BaseModel):
    total_users: int
    active_users: int
    total_readings: int
    total_tokens_issued: int
