from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "production"
    port: int = 8010
    db_path: str = "./vitralina.db"
    default_tasa_cup: int = 350

    baileys_api_url: str = "http://localhost:3000"
    baileys_api_key: str = ""
    baileys_timeout_seconds: float = 180.0

    seller_phone: str = "5359253999"
    admin_api_key: str = "vitralina-admin-dev"
    allow_quick_admin_login: bool = True
    cors_origins: str = "https://vitro-arte.vercel.app,http://localhost:4321,http://127.0.0.1:4321"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_db_path(self) -> Path:
        p = Path(self.db_path)
        if not p.is_absolute():
            p = Path(__file__).resolve().parent.parent / p
        p.parent.mkdir(parents=True, exist_ok=True)
        return p


@lru_cache
def get_settings() -> Settings:
    return Settings()
