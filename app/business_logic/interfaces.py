"""Kontrak (abc.ABC). Service hanya bergantung pada interface ini (DIP).

Pembaca dan penulis dipisah agar klien tidak dipaksa bergantung pada
metode yang tidak dipakai (ISP).
"""
from abc import ABC, abstractmethod

from app.ai.schemas import HasilAnalisis
from app.business_logic.entities import Foto, Laporan, Riwayat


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
    def ubah_status(self, kode: str, status: str, catatan: str, waktu: str) -> None: ...


class IFotoReader(ABC):
    @abstractmethod
    def ambil_foto(self, kode: str) -> Foto | None: ...

    @abstractmethod
    def kode_berfoto(self) -> set[str]: ...


class IArsip(ABC):
    @abstractmethod
    def kode_arsip(self) -> set[str]: ...

    @abstractmethod
    def atur_arsip(self, kode: str, diarsipkan: bool, waktu: str) -> None: ...


class IAIEvaluator(ABC):
    @abstractmethod
    def analisis(self, judul: str, isi: str) -> HasilAnalisis:
        """Mengembalikan HasilAnalisis yang sudah tervalidasi atau melempar AIError."""
