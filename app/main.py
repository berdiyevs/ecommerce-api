from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import Base, engine
from app.routers import auth, products, orders

# Diqqat: bu yondashuv (create_all) faqat demo/o'quv loyihalar uchun qulay.
# Production'da schema o'zgarishlarini Alembic migratsiyalari orqali boshqarish kerak,
# aks holda mavjud ma'lumotlar bazasidagi ma'lumotlarni yo'qotish xavfi bor.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="E-commerce API",
    description="Backend intervyu uchun namunaviy loyiha: FastAPI + PostgreSQL + JWT",
    version="1.0.0",
)

# CORS: frontend boshqa origin'dan (masalan, browserda ochilgan lokal HTML fayl
# yoki boshqa portdagi dev server) so'rov yuborganda brauzer uni bloklamasligi uchun.
# Production'da allow_origins ni aniq domenlar bilan cheklash kerak - "*" faqat
# lokal/demo muhit uchun qulay.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)


@app.get("/health", tags=["Health"])
def health_check():
    """Docker/monitoring uchun oddiy health-check endpoint."""
    return {"status": "ok"}
