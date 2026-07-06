import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import (
    model_validator,
    PostgresDsn, 
    RedisDsn, 
    MongoDsn,
    SecretStr,
    Field
)
from typing import Optional


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Bot
    session_path: Path = Field(..., alias="SESSION_PATH")
    bot_session_name: str = Field(..., alias="BOT_SESSION_NAME")
    api_id: int = Field(..., alias="API_ID", repr=False)
    api_hash: SecretStr = Field(..., alias="API_HASH")
    bot_token: SecretStr = Field(..., alias="BOT_TOKEN")

    # Databases
    sql_dsn: Optional[PostgresDsn] = Field(None, alias="POSTGRES_DSN")
    redis_dsn: RedisDsn = Field(..., alias="REDIS_DSN")
    redis_worker_dsn: Optional[RedisDsn] = Field(..., alias="REDIS_WORKER_DSN")
    mongo_dsn: Optional[MongoDsn] = Field(None, alias="MONGO_DSN")

    # Info
    environment: str = Field("development", alias="ENVIRONMENT")
    log_level: str = Field("DEBUG", alias="LOG_LEVEL")
    owner_user_id: int = Field(..., alias="OWNER_USER_ID", repr=False)
    admins: list[int] = Field(default_factory=list, alias="ADMINS", repr=False)
    log_chat: Optional[int] = Field(None, alias="SUPPORT_CHAT", repr=False)
    locale_dir: Path = Field(Path("locales"), alias="I18N_PATH")
    default_lang: str = Field("fa", alias="DEFAULT_LANG")
    languages: list[str] = Field(default_factory=lambda: ["fa"], alias="LANGUAGES")

    # bot data
    default_referral_bonus: int = Field(5, alias="DEFAULT_REFERRAL_BONUS")
    default_start_bonus: int = Field(10, alias="DEFAULT_START_BONUS")
    static_path: Path = Field(r'./statics/', alias='STATIC_PATH')
    
    images_path: Optional[Path] = Field(default=None, exclude=True)
    
    @model_validator(mode="after")
    def set_image_path(self):
        self.images_path = self.static_path / 'images'
        return self

    @model_validator(mode="after")
    def check_database_config(self):
        if not self.sql_dsn and not self.mongo_dsn:
            raise ValueError(
                "You must provide at least one database DSN: POSTGRES_DSN or MONGO_DSN."
            )
        return self


settings = Settings()

os.makedirs(settings.session_path, exist_ok=True)
os.makedirs(settings.static_path, exist_ok=True)
os.makedirs(settings.images_path, exist_ok=True)
