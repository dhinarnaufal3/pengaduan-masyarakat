"""Aturan bisnis pengaduan. Tidak mengimpor FastAPI maupun SQLAlchemy."""
import uuid
from datetime import datetime, timezone

from backend.ai_evaluator.interfaces import IKlasifikasi
from backend.ai_evaluator.teks import kemiripan
from backend.business_logic.exceptions import (
    AturanDilanggar,
    LaporanDuplikat,
    LaporanTidakDitemukan,
    LaporanTidakValid,
    TransisiStatusTidakSah,
)
from backend.business_logic.foto import baca_foto
from backend.business_logic.interfaces import IKategoriRepository, ILaporanReader, ILaporanWriter
from backend.models.entities import KATEGORI_BAWAAN, TRANSISI, Laporan, Riwayat

MIN_JUDUL = 5
MIN_ISI = 20
AMBANG_MIRIP = 0.8


def sekarang() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class PengaduanService:
    def __init__(self, reader: ILaporanReader, writer: ILaporanWriter,
                 klasifikasi: IKlasifikasi, kategori: IKategoriRepository):
        self._reader = reader
        self._writer = writer
        self._klasifikasi = klasifikasi
        self._kategori = kategori

    def buat(self, nama: str, kontak: str, judul: str, isi: str, lokasi: str,
             foto: str | None = None) -> Laporan:
        nama, kontak, judul, isi, lokasi = (s.strip() for s in (nama, kontak, judul, isi, lokasi))
        self._periksa_panjang(judul, isi)
        bukti = baca_foto(foto) if foto else None
        self._tolak_duplikat(isi, lokasi)

        hasil = self._klasifikasi.analisis(judul, isi)
        waktu = sekarang()
        laporan = Laporan(
            kode=f"LPR-{uuid.uuid4().hex[:12].upper()}",
            nama=nama, kontak=kontak, judul=judul, isi=isi, lokasi=lokasi,
            kategori=hasil.kategori, prioritas=hasil.prioritas,
            instansi=KATEGORI_BAWAAN[hasil.kategori], ringkasan=hasil.ringkasan,
            sumber_analisis=hasil.sumber, status="DITERIMA", dibuat=waktu, diubah=waktu,
        )
        self._writer.simpan(laporan, bukti)
        return self.cari(laporan.kode)

    @staticmethod
    def _periksa_panjang(judul: str, isi: str) -> None:
        if len(judul) < MIN_JUDUL:
            raise LaporanTidakValid(f"Judul minimal {MIN_JUDUL} karakter.")
        if len(isi) < MIN_ISI:
            raise LaporanTidakValid(f"Isi laporan minimal {MIN_ISI} karakter.")

    def _tolak_duplikat(self, isi: str, lokasi: str) -> None:
        for lama in self._reader.semua():
            if (lama.status in ("DITERIMA", "DIPROSES")
                    and lama.lokasi.lower() == lokasi.lower()
                    and kemiripan(lama.isi, isi) >= AMBANG_MIRIP):
                raise LaporanDuplikat("Laporan serupa di lokasi ini sedang ditangani.")

    def cari(self, kode: str) -> Laporan:
        laporan = self._reader.cari(kode.strip().upper())
        if laporan is None:
            raise LaporanTidakDitemukan("Kode tiket tidak ditemukan.")
        return laporan

    def lacak(self, kode: str) -> tuple[Laporan, list[Riwayat]]:
        laporan = self.cari(kode)
        return laporan, self._reader.riwayat(laporan.kode)

    def daftar(self) -> list[Laporan]:
        return self._reader.semua()

    def ubah_status(self, kode: str, status_baru: str, catatan: str,
                    user_id: int | None = None) -> Laporan:
        laporan = self.cari(kode)
        if status_baru not in TRANSISI[laporan.status]:
            raise TransisiStatusTidakSah(
                f"Status {laporan.status} tidak bisa diubah ke {status_baru}.")
        self._writer.ubah_status(laporan.kode, status_baru, catatan.strip(), sekarang(), user_id)
        return self.cari(laporan.kode)

    def ubah(self, kode: str, data: dict) -> Laporan:
        laporan = self.cari(kode)
        if laporan.status in ("SELESAI", "DITOLAK"):
            raise AturanDilanggar("Laporan yang sudah berakhir tidak bisa diubah.")
        self._periksa_panjang(data["judul"].strip(), data["isi"].strip())
        if data["kategori"] not in {k.kode for k in self._kategori.semua_kategori()}:
            raise LaporanTidakValid("Kategori tidak dikenal.")
        self._writer.ubah(laporan.kode, {**data, "diubah": sekarang()})
        return self.cari(laporan.kode)

    def hapus(self, kode: str) -> None:
        self._writer.hapus(self.cari(kode).kode)
