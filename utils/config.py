from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    SECRET_KEY: str = Field(default="")
    ALGORITHM: str = Field(default="")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    MYSQL_HOST: str = Field(default="")
    MYSQL_PORT: int = Field(default=3306)
    MYSQL_USER: str = Field(default="")
    MYSQL_PASSWORD: str = Field(default="")
    MYSQL_DATABASE: str = Field(default="")
    GOOGLE_CLIENT_ID: str = Field(default="")
    GOOGLE_CLIENT_SECRET: str = Field(default="")

    model_config = SettingsConfigDict(env_file=".env")


# _settings = None


# def get_settings() -> Settings:
#     global _settings
#     if _settings is None:
#         _settings = Settings()
#     return _settings


# def _print_settings():
#     try:
#         print(get_settings().model_dump())
#     except Exception as e:
#         print(f"Error loading settings: {e}")
