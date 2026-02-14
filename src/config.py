"""Application configuration."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment."""

    app_name: str = "Product Catalog Service"
    debug: bool = False

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/product_catalog"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
