"""Arsip dipisah dari PengaduanService (SRP). Arsip tidak menghapus data."""
from app.business_logic.entities import STATUS_AKHIR
from app.business_logic.exceptions import ArsipTidakSah, LaporanTidakDitemukan
from app.business_logic.interfaces import IArsip, ILaporanReader
from app.business_logic.services import sekarang


class ArsipService:
    def __init__(self, reader: ILaporanReader, arsip: IArsip):
        self._reader = reader
        self._arsip = arsip

    def atur(self, kode: str, diarsipkan: bool) -> None:
        laporan = self._reader.cari(kode.strip().upper())
        if laporan is None:
            raise LaporanTidakDitemukan("Kode tiket tidak ditemukan.")
        if diarsipkan and laporan.status not in STATUS_AKHIR:
            raise ArsipTidakSah("Hanya laporan SELESAI atau DITOLAK yang bisa diarsipkan.")
        self._arsip.atur_arsip(laporan.kode, diarsipkan, sekarang())

    def daftar_kode(self) -> set[str]:
        return self._arsip.kode_arsip()
