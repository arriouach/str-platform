from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file = ".env")

    database_url: str = "postgresql+asyncpg://app:app@localhost:5432/str"

settings = Settings()