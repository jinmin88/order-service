from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite+aiosqlite:///./orders.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    APP_NAME: str = "Order Management Service"
    DEBUG: bool = False

    model_config = {"env_file": ".env"}


settings = Settings()
