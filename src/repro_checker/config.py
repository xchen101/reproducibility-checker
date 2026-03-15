from __future__ import annotations

import functools

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mailto_email: str = "xiaoli.chen@datacite.org"
    github_token: str = ""
    cache_dir: str = ".repro_cache"
    cache_ttl_seconds: int = 86400
    request_timeout: float = 30.0

    model_config = SettingsConfigDict(env_prefix="REPRO_")


@functools.lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
