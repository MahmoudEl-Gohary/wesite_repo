from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/radiology_ai"
    SECRET_KEY: str = "change-me-to-a-random-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours
    HF_API_TOKEN: str = ""
    UPLOAD_DIR: str = "uploads"
    CORS_ORIGINS: str = "http://localhost:5173"
    USE_MOCK_MODEL: bool = True

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
