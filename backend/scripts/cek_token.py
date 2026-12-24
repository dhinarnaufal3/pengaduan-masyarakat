"""Membaca SECRET_TOKEN dengan python-dotenv tanpa menampilkan isinya (Materi 3)."""
import os

from dotenv import load_dotenv

from backend.config import samarkan


def main() -> None:
    load_dotenv()
    token = os.getenv("SECRET_TOKEN", "")
    if not token:
        print("SECRET_TOKEN belum diisi di .env")
        return
    print(f"SECRET_TOKEN terbaca: {samarkan(token)} ({len(token)} karakter)")


if __name__ == "__main__":
    main()
