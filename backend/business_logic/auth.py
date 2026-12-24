"""Login, sesi, dan pengelolaan akun."""
import hashlib
import hmac
import secrets
import time
from abc import ABC, abstractmethod
from datetime import datetime, timedelta, timezone

from backend.business_logic.exceptions import (
    AturanDilanggar,
    DataBentrok,
    DataTidakDitemukan,
    LoginGagal,
    TerlaluBanyakPercobaan,
)
from backend.business_logic.interfaces import ISesiRepository, IUserRepository
from backend.models.entities import ADMIN, Pengguna

LAMA_SESI = timedelta(hours=8)
MAKS_GAGAL, JENDELA_DETIK = 5, 300


class IPasswordHasher(ABC):
    @abstractmethod
    def hash(self, password: str) -> str: ...

    @abstractmethod
    def cocok(self, password: str, tersimpan: str) -> bool: ...


class ScryptHasher(IPasswordHasher):
    """scrypt bawaan Python, dengan salt acak per akun."""

    def hash(self, password, salt: bytes | None = None):
        salt = salt or secrets.token_bytes(16)
        kunci = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
        return f"{salt.hex()}${kunci.hex()}"

    def cocok(self, password, tersimpan):
        salt = bytes.fromhex(tersimpan.partition("$")[0])
        return hmac.compare_digest(self.hash(password, salt), tersimpan)


def _sidik(token: str) -> str:
    """Database hanya menyimpan hash token, bukan token asli."""
    return hashlib.sha256(token.encode()).hexdigest()


class AuthService:
    def __init__(self, users: IUserRepository, sesi: ISesiRepository, hasher: IPasswordHasher):
        self._users, self._sesi, self._hasher = users, sesi, hasher
        self._gagal: dict[str, list[float]] = {}
        self._umpan = hasher.hash(secrets.token_hex(8))

    def login(self, username: str, password: str, ip: str) -> tuple[str, Pengguna]:
        kunci, kini = f"{ip}|{username.lower()}", time.monotonic()
        riwayat = [t for t in self._gagal.get(kunci, []) if kini - t < JENDELA_DETIK]
        if len(riwayat) >= MAKS_GAGAL:
            raise TerlaluBanyakPercobaan("Terlalu banyak percobaan. Coba lagi 5 menit lagi.")
        user = self._users.user_by_username(username.lower())
        # Hash tetap dihitung walau akun tidak ada, agar lama respons tidak membocorkan akun
        cocok = self._hasher.cocok(password, user.password_hash if user else self._umpan)
        if not (user and cocok and user.aktif):
            self._gagal[kunci] = riwayat + [kini]
            raise LoginGagal("Username atau password salah.")
        self._gagal.pop(kunci, None)
        token = secrets.token_urlsafe(32)
        self._sesi.buat_sesi(_sidik(token), user.id, datetime.now(timezone.utc) + LAMA_SESI)
        return token, user

    def pemilik(self, token: str) -> Pengguna | None:
        return self._sesi.pemilik(_sidik(token), datetime.now(timezone.utc)) if token else None

    def logout(self, token: str) -> None:
        self._sesi.hapus_sesi(_sidik(token))

    # ----- kelola akun (khusus admin) -----
    def daftar(self) -> list[Pengguna]:
        return self._users.semua_user()

    def buat(self, username: str, nama: str, password: str, role: str) -> Pengguna:
        username = username.lower()
        if self._users.user_by_username(username):
            raise DataBentrok("Username sudah dipakai.")
        return self._users.tambah_user(username, nama, self._hasher.hash(password), role)

    def ubah(self, id_: int, pelaku: Pengguna, nama: str, role: str, aktif: bool,
             password: str | None = None) -> Pengguna:
        self._ada(id_)
        if id_ == pelaku.id and (role != ADMIN or not aktif):
            raise AturanDilanggar("Admin tidak bisa menurunkan atau menonaktifkan diri sendiri.")
        data = {"nama": nama, "role": role, "aktif": aktif}
        if password:
            data["password_hash"] = self._hasher.hash(password)
        self._users.ubah_user(id_, data)
        if password or not aktif:
            self._sesi.hapus_sesi_user(id_)
        return self._ada(id_)

    def hapus(self, id_: int, pelaku: Pengguna) -> None:
        self._ada(id_)
        if id_ == pelaku.id:
            raise AturanDilanggar("Tidak bisa menghapus akun sendiri.")
        self._users.hapus_user(id_)

    def _ada(self, id_: int) -> Pengguna:
        user = self._users.user_by_id(id_)
        if user is None:
            raise DataTidakDitemukan("Akun tidak ditemukan.")
        return user
