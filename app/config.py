from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file = ".env")

    database_url: str = "postgresql+asyncpg://app:app@localhost:5432/str"
    secret_key: str = "e042f15c9737a576e01052b6ed91dc06c30f54714651882956d79e664edab6cf"
    access_token_expire_minutes: int = 60


settings = Settings()