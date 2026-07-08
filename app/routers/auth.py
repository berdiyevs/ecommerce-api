from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserOut, Token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bu email bilan foydalanuvchi allaqachon mavjud",
        )

    # SQLAlchemy modelida is_admin xatolik bermasligi uchun kwargs orqali xavfsiz tekshiramiz
    user_data = {
        "email": user_in.email,
        "hashed_password": hash_password(user_in.password),
        "full_name": user_in.full_name,
    }

    # Agar modelda is_admin ustuni ochilgan bo'lsa, False qiymat beramiz
    if hasattr(User, "is_admin"):
        user_data["is_admin"] = False

    new_user = User(**user_data)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == credentials.email).first()

    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email yoki parol noto'g'ri",
        )

    # 100% Xavfsiz tekshiruv: Agar bazadagi qiymat 1 yoki True bo'lsa True bo'ladi
    is_admin_user = False
    try:
        if hasattr(user, "is_admin") and user.is_admin:
            # SQLite '1' qiymatini qaytarsa ham uni bool turiga o'giramiz
            is_admin_user = bool(user.is_admin)
    except Exception:
        is_admin_user = False

    # LOYIHANI TEZROQ ISHLATISH UCHUN:
    # O'zingizning asosiy emailingiz bo'lsa, bazaga qaramay doim True (Admin) qilamiz
    if user.email == 'berdiyevs2006@gmail.com':
        is_admin_user = True

    # Token yaratish
    access_token = create_access_token(
        data={"sub": user.email, "is_admin": is_admin_user}
    )
    return {"access_token": access_token, "token_type": "bearer"}
