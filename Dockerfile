FROM python:3.12-slim

WORKDIR /code

# Avval faqat requirements.txt'ni ko'chiramiz - shunda kod o'zgarganda
# ham Docker "pip install" qatlamini qayta ishlamaydi (layer caching).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
