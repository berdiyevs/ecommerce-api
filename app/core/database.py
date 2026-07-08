from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

# SQLite lokal test uchun ishlatilganda, bir nechta thread bir xil connection'dan
# foydalanishi mumkinligini ruxsat berish kerak (FastAPI har so'rovni alohida
# threadpool'da ishga tushiradi). PostgreSQL uchun bu parametr kerak emas.
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Har bir so'rov (request) uchun alohida DB session ochadi va
    ish tugagach avtomatik yopadi. FastAPI'ning Depends() orqali
    router'larda ishlatiladi.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
