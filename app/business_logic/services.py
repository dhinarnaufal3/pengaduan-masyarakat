"""Aturan bisnis pengaduan. Tidak mengimpor FastAPI maupun sqlite3."""
import re
import uuid
from datetime import datetime, timezone

from app.business_logic.entities import TRANSISI, Laporan, Riwayat
from app.business_logic.exceptions import (
    LaporanDuplikat, LaporanTidakDitemukan, LaporanTidakValid, TransisiStatusTidakSah,
)
from app.business_logic.foto import baca_foto
from app.business_logic.interfaces import IAIEvaluator, ILaporanReader, ILaporanWriter

MIN_JUDUL = 5
MIN_ISI = 20
AMBANG_MIRIP = 0.8


def sekarang() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def himpunan_kata(teks: str) -> set[str]:
    """set membuang kata yang berulang sehingga mudah dibandingkan."""
    return set(re.findall(r"\w+", teks.lower()))


def kemiripan(a: str, b: str) -> float:
    x, y = himpunan_kata(a), himpunan_kata(b)
    return len(x & y) / len(x | y) if x | y else 0.0


class PengaduanService:
    def __init__(self, reader: ILaporanReader, writer: ILaporanWriter, evaluator: IAIEvaluator):
        # Dependency injection lewat constructor
        self._reader = reader
        self._writer = writer
        self._evaluator = evaluator

    def buat(self, nama: str, kontak: str, judul: str, isi: str, lokasi: str,
             foto: str | None = None) -> Laporan:
        nama, kontak, judul, isi, lokasi = (s.strip() for s in (nama, kontak, judul, isi, lokasi))
        if len(judul) < MIN_JUDUL:
            raise LaporanTidakValid(f"Judul minimal {MIN_JUDUL} karakter.")
        if len(isi) < MIN_ISI:
            raise LaporanTidakValid(f"Isi laporan minimal {MIN_ISI} karakter.")
        bukti = baca_foto(foto) if foto else None
        self._tolak_duplikat(isi, lokasi)

        hasil = self._evaluator.analisis(judul, isi)
        waktu = sekarang()
        laporan = Laporan(
            kode=f"LPR-{uuid.uuid4().hex[:12].upper()}",
            nama=nama, kontak=kontak, judul=judul, isi=isi, lokasi=lokasi,
            kategori=hasil.kategori, prioritas=hasil.prioritas, instansi=hasil.instansi,
            ringkasan=hasil.ringkasan, sumber_analisis=hasil.sumber,
            status="DITERIMA", dibuat=waktu, diubah=waktu,
        )
        self._writer.simpan(laporan, bukti)
        return laporan

    def _tolak_duplikat(self, isi: str, lokasi: str) -> None:
        for lama in self._reader.semua():
            if (lama.status in ("DITERIMA", "DIPROSES")
                    and lama.lokasi.lower() == lokasi.lower()
                    and kemiripan(lama.isi, isi) >= AMBANG_MIRIP):
                raise LaporanDuplikat("Laporan serupa di lokasi ini sedang ditangani.")

    def lacak(self, kode: str) -> tuple[Laporan, list[Riwayat]]:
        laporan = self._reader.cari(kode.strip().upper())
        if laporan is None:
            raise LaporanTidakDitemukan("Kode tiket tidak ditemukan.")
        return laporan, self._reader.riwayat(laporan.kode)

    def daftar(self) -> list[Laporan]:
        return self._reader.semua()

    def ubah_status(self, kode: str, status_baru: str, catatan: str) -> Laporan:
        laporan, _ = self.lacak(kode)
        if status_baru not in TRANSISI[laporan.status]:
            raise TransisiStatusTidakSah(
                f"Status {laporan.status} tidak bisa diubah ke {status_baru}."
            )
        self._writer.ubah_status(laporan.kode, status_baru, catatan.strip(), sekarang())
        return self.lacak(laporan.kode)[0]
