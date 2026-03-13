from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from core.database import get_db
from core.security import verify_password, get_password_hash, create_access_token
from core.dependencies import get_current_user
from core.config import settings
from models.user import User
from models.token_transaction import TokenTransaction
from services.token_service import add_tokens
from schemas.user import UserRegister, UserLogin, TokenResponse, UserResponse, ProfileUpdate

router = APIRouter(prefix="/auth", tags=["Xác thực"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(data: UserRegister, db: Session = Depends(get_db)):
    # Kiểm tra email và username đã tồn tại chưa
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email đã được sử dụng")
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail="Username đã được sử dụng")

    hashed = get_password_hash(data.password)
    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hashed,
        token_balance=settings.free_tokens_on_register,
    )
    db.add(user)
    db.flush()  # Lấy user.id

    # Ghi transaction tặng token đăng ký
    tx = TokenTransaction(
        user_id=user.id,
        amount=settings.free_tokens_on_register,
        transaction_type="register_bonus",
        reason=f"Token thưởng khi đăng ký ({settings.free_tokens_on_register} token)",
        balance_after=settings.free_tokens_on_register,
        payment_method="system",
    )
    db.add(tx)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        username=user.username,
        role=user.role,
    )


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email, User.is_active == True).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")

    access_token = create_access_token(data={"sub": str(user.id)})
    return TokenResponse(
        access_token=access_token,
        user_id=user.id,
        username=user.username,
        role=user.role,
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/profile", response_model=UserResponse)
def update_profile(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if data.username:
        existing = db.query(User).filter(User.username == data.username, User.id != current_user.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username đã được sử dụng")
        current_user.username = data.username
    if data.password:
        current_user.hashed_password = get_password_hash(data.password)
    db.commit()
    db.refresh(current_user)
    return current_user
