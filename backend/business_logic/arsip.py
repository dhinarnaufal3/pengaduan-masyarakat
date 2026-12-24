"""Arsip dipisah dari PengaduanService (SRP). Arsip tidak menghapus data."""
from backend.business_logic.exceptions import ArsipTidakSah, LaporanTidakDitemukan
from backend.business_logic.interfaces import IArsip, ILaporanReader
from backend.business_logic.service import sekarang
from backend.models.entities import STATUS_AKHIR


class ArsipService:
    def __init__(self, reader: ILaporanReader, arsip: IArsip):
        self._reader = reader
        self._arsip = arsip

    def atur(self, kode: str, diarsipkan: bool, user_id: int | None = None) -> None:
        laporan = self._reader.cari(kode.strip().upper())
        if laporan is None:
            raise LaporanTidakDitemukan("Kode tiket tidak ditemukan.")
        if diarsipkan and laporan.status not in STATUS_AKHIR:
            raise ArsipTidakSah("Hanya laporan SELESAI atau DITOLAK yang bisa diarsipkan.")
        self._arsip.atur_arsip(laporan.kode, diarsipkan, sekarang(), user_id)

    def daftar_kode(self) -> set[str]:
        return self._arsip.kode_arsip()
