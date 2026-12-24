"""Membuat akun admin pertama dari environment variable."""
from backend.config import Settings
from backend.container import Container
from backend.models.entities import ADMIN


def main(settings: Settings | None = None) -> None:
    s = settings or Settings.from_env()
    c = Container(s)
    if any(u.role == ADMIN for u in c.auth.daftar()):
        print("Admin sudah ada.")
    elif len(s.admin_password) < 8:
        print("PERINGATAN: isi ADMIN_PASSWORD (minimal 8 karakter) untuk membuat admin.")
    else:
        c.auth.buat(s.admin_username, "Administrator", s.admin_password, ADMIN)
        print(f"Admin '{s.admin_username}' dibuat.")


if __name__ == "__main__":
    main()
