"""Kontrak (abc.ABC). Service hanya bergantung pada interface ini (DIP).

Interface dipecah per tanggung jawab agar kelas tidak dipaksa memiliki
method yang tidak dipakai (ISP).
"""
from abc import ABC, abstractmethod
from datetime import datetime

from backend.models.entities import Evaluasi, Foto, Kategori, Laporan, Pengguna, Riwayat


class ILaporanReader(ABC):
    @abstractmethod
    def cari(self, kode: str) -> Laporan | None: ...

    @abstractmethod
    def semua(self) -> list[Laporan]: ...

    @abstractmethod
    def riwayat(self, kode: str) -> list[Riwayat]: ...


class ILaporanWriter(ABC):
    @abstractmethod
    def simpan(self, laporan: Laporan, foto: Foto | None = None) -> None: ...

    @abstractmethod
    def ubah_status(self, kode: str, status: str, catatan: str, waktu: str,
                    user_id: int | None) -> None: ...

    @abstractmethod
    def ubah(self, kode: str, data: dict) -> None: ...

    @abstractmethod
    def hapus(self, kode: str) -> None: ...


class IFotoReader(ABC):
    @abstractmethod
    def ambil_foto(self, kode: str) -> Foto | None: ...

    @abstractmethod
    def kode_berfoto(self) -> set[str]: ...


class IArsip(ABC):
    @abstractmethod
    def kode_arsip(self) -> set[str]: ...

    @abstractmethod
    def atur_arsip(self, kode: str, diarsipkan: bool, waktu: str,
                   user_id: int | None) -> None: ...


class IEvaluasiRepository(ABC):
    @abstractmethod
    def tambah(self, evaluasi: Evaluasi) -> None: ...

    @abstractmethod
    def untuk(self, kode: str) -> list[Evaluasi]: ...


class IKategoriRepository(ABC):
    @abstractmethod
    def semua_kategori(self) -> list[Kategori]: ...

    @abstractmethod
    def tambah_kategori(self, kode: str, instansi: str) -> Kategori: ...

    @abstractmethod
    def ubah_kategori(self, id_: int, instansi: str) -> None: ...

    @abstractmethod
    def hapus_kategori(self, id_: int) -> None: ...

    @abstractmethod
    def dipakai(self, id_: int) -> bool: ...


class IUserRepository(ABC):
    @abstractmethod
    def semua_user(self) -> list[Pengguna]: ...

    @abstractmethod
    def user_by_id(self, id_: int) -> Pengguna | None: ...

    @abstractmethod
    def user_by_username(self, username: str) -> Pengguna | None: ...

    @abstractmethod
    def tambah_user(self, username: str, nama: str, password_hash: str, role: str) -> Pengguna: ...

    @abstractmethod
    def ubah_user(self, id_: int, data: dict) -> None: ...

    @abstractmethod
    def hapus_user(self, id_: int) -> None: ...


class ISesiRepository(ABC):
    @abstractmethod
    def buat_sesi(self, token_hash: str, user_id: int, kedaluwarsa: datetime) -> None: ...

    @abstractmethod
    def pemilik(self, token_hash: str, sekarang: datetime) -> Pengguna | None: ...

    @abstractmethod
    def hapus_sesi(self, token_hash: str) -> None: ...

    @abstractmethod
    def hapus_sesi_user(self, user_id: int) -> None: ...


class INotifier(ABC):
    @abstractmethod
    def kirim(self, pesan: dict) -> None:
        """Memberi tahu server WebSocket. Tidak boleh melempar error."""


class IReportGenerator(ABC):
    @abstractmethod
    def buat(self, daftar: list[Laporan]) -> dict: ...


class IDataExporter(ABC):
    mime: str
    ekstensi: str

    @abstractmethod
    def ekspor(self, baris: list[dict]) -> bytes: ...
