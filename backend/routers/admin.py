from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from core.database import get_db
from core.dependencies import get_current_user, get_current_admin
from models.user import User
from models.system_config import SystemConfig, DEFAULT_CONFIGS
from models.token_transaction import TokenTransaction
from models.reading_history import ReadingHistory
from services.token_service import add_tokens
from schemas.admin import (
    SystemConfigUpdate, SystemConfigResponse,
    UserAdminUpdate, TokenGrantRequest, AdminStatsResponse
)
from schemas.user import UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/stats", response_model=AdminStatsResponse)
def get_stats(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    total_users = db.query(func.count(User.id)).scalar()
    active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar()
    total_readings = db.query(func.count(ReadingHistory.id)).scalar()
    total_tokens_issued = db.query(func.coalesce(func.sum(TokenTransaction.amount), 0)).filter(
        TokenTransaction.amount > 0
    ).scalar()
    return AdminStatsResponse(
        total_users=total_users,
        active_users=active_users,
        total_readings=total_readings,
        total_tokens_issued=int(total_tokens_issued),
    )


@router.get("/users", response_model=List[UserResponse])
def list_users(
    skip: int = 0, limit: int = 50,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    return db.query(User).offset(skip).limit(limit).all()


@router.put("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    data: UserAdminUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")
    if data.is_active is not None:
        user.is_active = data.is_active
    if data.role:
        user.role = data.role
    if data.package_id is not None:
        user.package_id = data.package_id
    db.commit()
    db.refresh(user)
    return user


@router.post("/users/{user_id}/tokens", response_model=UserResponse)
def grant_tokens(
    user_id: int,
    data: TokenGrantRequest,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng")
    add_tokens(db, user, data.amount, data.reason, transaction_type="admin_grant")
    return user


@router.get("/config", response_model=List[SystemConfigResponse])
def get_all_config(db: Session = Depends(get_db), _: User = Depends(get_current_admin)):
    return db.query(SystemConfig).order_by(SystemConfig.key).all()


@router.put("/config/{key}", response_model=SystemConfigResponse)
def update_config(
    key: str,
    data: SystemConfigUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_current_admin),
):
    cfg = db.query(SystemConfig).filter(SystemConfig.key == key).first()
    if not cfg:
        raise HTTPException(status_code=404, detail=f"Config key '{key}' không tồn tại")
    cfg.value = data.value
    cfg.updated_by = admin.id
    db.commit()
    db.refresh(cfg)
    return cfg
