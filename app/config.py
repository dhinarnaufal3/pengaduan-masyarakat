"""Konfigurasi dibaca dari environment (.env), bukan ditulis di kode (Modul 4)."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    database_path: str
    admin_token: str
    ai_api_url: str
    ai_api_key: str
    ai_model: str
    retry_delay: float

    @staticmethod
    def from_env() -> "Settings":
        load_dotenv()
        return Settings(
            database_path=os.getenv("DATABASE_PATH", "data/pengaduan.db"),
            admin_token=os.getenv("ADMIN_TOKEN", ""),
            ai_api_url=os.getenv("AI_API_URL", ""),
            ai_api_key=os.getenv("AI_API_KEY", ""),
            ai_model=os.getenv("AI_MODEL", ""),
            retry_delay=float(os.getenv("AI_RETRY_DELAY", "0.5")),
        )


def samarkan(rahasia: str) -> str:
    """Menyamarkan rahasia agar aman ditampilkan di log."""
    if len(rahasia) <= 4:
        return "*" * len(rahasia)
    return rahasia[:2] + "*" * (len(rahasia) - 4) + rahasia[-2:]
