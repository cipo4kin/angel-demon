from pathlib import Path
from urllib.parse import urlsplit
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parent.parent / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    DEBUG: bool = False
    BOT_TOKEN: str = ""
    GROQ_API_KEY: str = ""
    GROQ_API_KEYS: str = ""
    GROQ_MODEL: str = "qwen/qwen3.8-27b"
    DB_PATH: Path = Path(__file__).resolve().parent / "database" / "angel_demon.db"
    FRONTEND_DIR: Path = Path(__file__).resolve().parent.parent.parent / "frontend"
    WEBAPP_URL: str = ""
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    INIT_DATA_TTL_SECONDS: int = 86400
    PRICE_SKIN_GOPNIK: int = 50
    PRICE_SKIN_OFFICE: int = 50
    PRICE_JUDGE_PACK_3: int = 25

    @property
    def cors_origins(self) -> list[str]:
        origins: list[str] = []
        for origin in self.CORS_ORIGINS.split(","):
            origin_clean = origin.strip().rstrip("/")
            if origin_clean and origin_clean not in origins:
                origins.append(origin_clean)
        if self.WEBAPP_URL:
            parsed = urlsplit(self.WEBAPP_URL.strip())
            if parsed.scheme and parsed.netloc:
                webapp_origin = f"{parsed.scheme}://{parsed.netloc}"
                if webapp_origin not in origins:
                    origins.append(webapp_origin)
        return origins

    @property
    def groq_keys(self) -> list[str]:
        keys: list[str] = []
        for src in (self.GROQ_API_KEYS, self.GROQ_API_KEY):
            if not src:
                continue
            for k in src.split(","):
                k_clean = k.strip()
                if k_clean and k_clean not in keys:
                    keys.append(k_clean)
        return keys


settings = Settings()