# E-commerce API

FastAPI + PostgreSQL + JWT bilan yozilgan namunaviy backend loyiha.
Backend intervyu uchun tayyorlangan — arxitektura qarorlari va trade-off'lar
ataylab ochiq qoldirilgan (quyida tushuntirilgan), shunda ularni intervyuda
muhokama qilish mumkin.

## Stack

- **FastAPI** — async, avtomatik OpenAPI/Swagger docs, Pydantic validatsiya
- **PostgreSQL** — asosiy ma'lumotlar bazasi
- **SQLAlchemy 2.0** — ORM
- **JWT (python-jose)** — autentifikatsiya
- **Docker / docker-compose** — konteynerlash

## Loyiha strukturasi

```
app/
├── main.py              # Kirish nuqtasi, router'larni ulash
├── core/
│   ├── config.py        # Environment sozlamalari (pydantic-settings)
│   ├── database.py      # DB engine, session, Base
│   ├── security.py      # Parol hash, JWT yaratish/tekshirish
│   └── deps.py           # get_current_user dependency
├── models/               # SQLAlchemy modellari (DB jadvallari)
│   ├── user.py
│   ├── product.py
│   └── order.py          # Order + OrderItem
├── schemas/              # Pydantic modellari (request/response validatsiya)
│   ├── user.py
│   ├── product.py
│   └── order.py
└── routers/               # Endpoint'lar (biznes logika shu yerda)
    ├── auth.py
    ├── products.py
    └── orders.py
```

**Nega shunday tuzilgan:** Model (DB qatlami), Schema (validatsiya qatlami) va
Router (biznes logika + HTTP qatlami) alohida ajratilgan — bu "separation of
concerns" tamoyili. Har bir qatlam faqat o'z ishini qiladi, bu esa kodni test
qilish va o'zgartirishni osonlashtiradi.

## Muhim arxitektura qarorlari (intervyuda so'ralishi mumkin)

1. **`price_at_purchase` nega alohida saqlanadi?**
   Mahsulot narxi keyinchalik o'zgarishi mumkin, lekin eski buyurtmalarning
   narxi o'zgarmasligi kerak — shuning uchun `OrderItem` da narx "muzlatiladi".

2. **Nega `Base.metadata.create_all()` ishlatilgan, Alembic emas?**
   Bu demo loyiha uchun soddalik maqsadida. Production'da albatta Alembic
   migratsiyalari kerak, chunki `create_all()` mavjud jadvallarni
   o'zgartira olmaydi (masalan, yangi column qo'shish uchun ishlamaydi).

3. **Nega parol bcrypt bilan hashlangan?**
   Parolni hech qachon ochiq saqlamaslik kerak. Bcrypt — sekin ishlaydigan
   (intentionally slow) hash algoritmi, bu brute-force hujumlarni qiyinlashtiradi.

4. **Stock kamayishi va buyurtma yaratish nega bitta tranzaksiyada?**
   Agar stock kamaysa-yu, order saqlanmasa — ma'lumotlar bazasi
   nomuvofiq holatga tushadi. SQLAlchemy session bitta `commit()` gacha
   hammasini bitta tranzaksiya sifatida ushlab turadi (atomicity).

5. **Nima yetishmayapti (keyingi qadamlar sifatida aytish mumkin):**
   - Role-based access control (hozircha har qanday login qilgan user mahsulot qo'sha oladi)
   - Concurrency masalasi: bir vaqtda ikkita user bitta mahsulotni sotib olsa,
     race condition bo'lishi mumkin — buni hal qilish uchun `SELECT ... FOR UPDATE`
     yoki optimistic locking kerak bo'ladi
   - Pagination ko'proq qatlamlarga (masalan orders uchun ham) qo'shilishi kerak
   - Testlar (pytest) hali yozilmagan

## Ishga tushirish

```bash
docker-compose up --build
```

Keyin: http://localhost:8000/docs — Swagger UI orqali barcha endpoint'larni
sinab ko'rish mumkin.

### API oqimi (misol)

1. `POST /auth/register` — ro'yxatdan o'tish
2. `POST /auth/login` — JWT token olish
3. `POST /products/` — mahsulot yaratish (token kerak)
4. `POST /orders/` — buyurtma yaratish (token kerak, stock avtomatik kamayadi)
5. `GET /orders/` — o'z buyurtmalaringizni ko'rish
