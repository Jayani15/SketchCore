import os
from typing import List
from pathlib import Path

def load_env_file():
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

load_env_file()

DEFAULT_SECRET_KEY = "prepfaster-dev-secret-key-replace-in-prod-2026"
DEFAULT_CORS_ORIGINS = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://localhost:8000",
]

class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "PrepFaster")
    API_V1_STR: str = os.getenv("API_V1_STR", "/api")
    APP_ENV: str = os.getenv("APP_ENV", "development").lower()
    SECRET_KEY: str = os.getenv("SECRET_KEY", DEFAULT_SECRET_KEY)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))
    ALLOW_PUBLIC_REGISTRATION: bool = os.getenv("ALLOW_PUBLIC_REGISTRATION", "true").lower() == "true"
    REGISTRATION_LIMIT_PER_HOUR: int = int(os.getenv("REGISTRATION_LIMIT_PER_HOUR", "20"))
    TRUST_PROXY_HEADERS: bool = os.getenv("TRUST_PROXY_HEADERS", "false").lower() == "true"
    SEED_DEMO_USERS: bool = os.getenv("SEED_DEMO_USERS", "false").lower() == "true"
    BOOTSTRAP_ADMIN_EMAIL: str = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip()
    BOOTSTRAP_ADMIN_PASSWORD: str = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
    BOOTSTRAP_ADMIN_NAME: str = os.getenv("BOOTSTRAP_ADMIN_NAME", "PrepFaster Administrator").strip()
    PREPFASTER_DB_PATH: str = os.getenv("PREPFASTER_DB_PATH", "")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./prepfaster.db")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
    CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", ",".join(DEFAULT_CORS_ORIGINS)).split(",")
        if origin.strip()
    ]

settings = Settings()

if settings.APP_ENV == "production":
    if settings.SECRET_KEY == DEFAULT_SECRET_KEY or len(settings.SECRET_KEY) < 32:
        raise RuntimeError("Set a private SECRET_KEY of at least 32 characters in production.")
    if settings.REGISTRATION_LIMIT_PER_HOUR < 1:
        raise RuntimeError("REGISTRATION_LIMIT_PER_HOUR must be greater than zero.")
    if settings.SEED_DEMO_USERS:
        raise RuntimeError("SEED_DEMO_USERS must be disabled in production.")
