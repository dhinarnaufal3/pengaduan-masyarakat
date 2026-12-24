"""Konfigurasi dibaca dari environment (.env), tidak ditulis di kode."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv


def normalkan_url(url: str) -> str:
    """Railway memberi 'postgresql://', SQLAlchemy perlu nama driver psycopg."""
    for awalan in ("postgres://", "postgresql://"):
        if url.startswith(awalan):
            return "postgresql+psycopg://" + url[len(awalan):]
    return url


@dataclass(frozen=True)
class Settings:
    database_url: str
    admin_username: str = "admin"
    admin_password: str = ""
    internal_key: str = ""
    notify_url: str = ""
    cors_origins: tuple[str, ...] = ()
    cookie_secure: bool = False
    log_dir: str = "logs"
    ai_api_url: str = ""
    ai_api_key: str = ""
    ai_model: str = ""
    ai_evaluator: str = "mock"
    retry_delay: float = 0.5

    @staticmethod
    def from_env() -> "Settings":
        load_dotenv()
        asal = os.getenv("CORS_ORIGINS", "")
        return Settings(
            database_url=normalkan_url(os.getenv(
                "DATABASE_URL",
                "postgresql+psycopg://suara:suara@localhost:5432/suarawarga")),
            admin_username=os.getenv("ADMIN_USERNAME", "admin"),
            admin_password=os.getenv("ADMIN_PASSWORD", ""),
            internal_key=os.getenv("INTERNAL_KEY", ""),
            notify_url=os.getenv("NOTIFY_URL", ""),
            cors_origins=tuple(o.strip() for o in asal.split(",") if o.strip()),
            cookie_secure=os.getenv("COOKIE_SECURE", "0") == "1",
            log_dir=os.getenv("LOG_DIR", "logs"),
            ai_api_url=os.getenv("AI_API_URL", ""),
            ai_api_key=os.getenv("AI_API_KEY", ""),
            ai_model=os.getenv("AI_MODEL", ""),
            ai_evaluator=os.getenv("AI_EVALUATOR", "mock"),
            retry_delay=float(os.getenv("AI_RETRY_DELAY", "0.5")),
        )


def samarkan(rahasia: str) -> str:
    """Menyamarkan rahasia agar aman ditampilkan."""
    if len(rahasia) <= 4:
        return "*" * len(rahasia)
    return rahasia[:2] + "*" * (len(rahasia) - 4) + rahasia[-2:]
