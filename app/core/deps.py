from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User

# HTTPBearer ishlatilgan (OAuth2PasswordBearer emas), chunki bizning /auth/login
# JSON qabul qiladi, forma (username/password) emas. HTTPBearer Swagger'da
# oddiy "token qiymatini kiriting" maydonini ko'rsatadi - bu bizning custom
# login oqimimizga mos keladi.
bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Har bir himoyalangan endpoint uchun ishlatiladi:
    Authorization: Bearer <token> headerini o'qib, foydalanuvchini topadi.
    Token yaroqsiz bo'lsa yoki foydalanuvchi topilmasa 401 qaytaradi.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token yaroqsiz yoki muddati tugagan",
        headers={"WWW-Authenticate": "Bearer"},
    )

    payload = decode_access_token(credentials.credentials)
    if payload is None:
        raise credentials_exception

    email: str | None = payload.get("sub")
    if email is None:
        raise credentials_exception

    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception

    return user
