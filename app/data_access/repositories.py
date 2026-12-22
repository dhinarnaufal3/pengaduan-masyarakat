"""Satu-satunya tempat yang mengenal SQL. Parameter '?' mencegah SQL injection."""
from app.business_logic.entities import Foto, Laporan, Riwayat
from app.business_logic.interfaces import (
    IArsip, IFotoReader, ILaporanReader, ILaporanWriter,
)
from app.data_access.database import Database


class SqliteLaporanRepository(ILaporanReader, ILaporanWriter, IFotoReader, IArsip):
    def __init__(self, db: Database):
        self._db = db

    def simpan(self, laporan: Laporan, foto: Foto | None = None) -> None:
        kolom = ", ".join(Laporan._fields)
        tanda = ", ".join("?" * len(Laporan._fields))
        with self._db.koneksi() as k:
            k.execute(f"INSERT INTO laporan ({kolom}) VALUES ({tanda})", tuple(laporan))
            k.execute("INSERT INTO riwayat (kode, status, catatan, waktu) VALUES (?,?,?,?)",
                      (laporan.kode, laporan.status, "Laporan diterima sistem", laporan.dibuat))
            if foto:  # satu transaksi dengan laporannya
                k.execute("INSERT INTO foto (kode, mime, data) VALUES (?,?,?)",
                          (laporan.kode, foto.mime, foto.data))

    def ambil_foto(self, kode: str) -> Foto | None:
        with self._db.koneksi() as k:
            baris = k.execute("SELECT mime, data FROM foto WHERE kode = ?", (kode,)).fetchone()
        return Foto(**dict(baris)) if baris else None

    def kode_berfoto(self) -> set[str]:
        with self._db.koneksi() as k:
            return {b["kode"] for b in k.execute("SELECT kode FROM foto")}

    def kode_arsip(self) -> set[str]:
        with self._db.koneksi() as k:
            return {b["kode"] for b in k.execute("SELECT kode FROM arsip")}

    def atur_arsip(self, kode: str, diarsipkan: bool, waktu: str) -> None:
        with self._db.koneksi() as k:
            if diarsipkan:
                k.execute("INSERT OR IGNORE INTO arsip (kode, waktu) VALUES (?,?)", (kode, waktu))
            else:
                k.execute("DELETE FROM arsip WHERE kode = ?", (kode,))

    def cari(self, kode: str) -> Laporan | None:
        with self._db.koneksi() as k:
            baris = k.execute("SELECT * FROM laporan WHERE kode = ?", (kode,)).fetchone()
        return Laporan(**dict(baris)) if baris else None

    def semua(self) -> list[Laporan]:
        with self._db.koneksi() as k:
            baris = k.execute("SELECT * FROM laporan ORDER BY dibuat DESC, rowid DESC").fetchall()
        return [Laporan(**dict(b)) for b in baris]

    def riwayat(self, kode: str) -> list[Riwayat]:
        with self._db.koneksi() as k:
            baris = k.execute("SELECT status, catatan, waktu FROM riwayat WHERE kode = ? ORDER BY id",
                              (kode,)).fetchall()
        return [Riwayat(**dict(b)) for b in baris]

    def ubah_status(self, kode: str, status: str, catatan: str, waktu: str) -> None:
        with self._db.koneksi() as k:
            k.execute("UPDATE laporan SET status = ?, diubah = ? WHERE kode = ?",
                      (status, waktu, kode))
            k.execute("INSERT INTO riwayat (kode, status, catatan, waktu) VALUES (?,?,?,?)",
                      (kode, status, catatan, waktu))
