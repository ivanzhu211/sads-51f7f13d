from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SpecLab"
    database_url: str = Field(default="sqlite:///./data/speclab.db")
    data_dir: Path = Field(default=Path("./data"))
    session_header: str = Field(default="X-Session-Token")
    bcrypt_rounds: int = Field(default=12)
    cache_ttl_seconds: int = Field(default=300)
    rate_limit_per_minute: int = Field(default=120)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir = Path(settings.data_dir)
    return settings

