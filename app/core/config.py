from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Barcha environment-ga bog'liq sozlamalar shu yerda.
    Hech qachon parol yoki secret key'ni to'g'ridan-to'g'ri kodga yozmaymiz —
    docker-compose orqali environment variable sifatida beramiz.
    """
    database_url: str = "postgresql://postgres:postgres@db:5432/ecommerce"
    secret_key: str = "change-this-secret-key-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"


settings = Settings()
