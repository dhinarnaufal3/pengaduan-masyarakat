"""Skema dan koneksi SQLite."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

SKEMA = """
CREATE TABLE IF NOT EXISTS laporan (
    kode            TEXT PRIMARY KEY,
    nama            TEXT NOT NULL,
    kontak          TEXT NOT NULL,
    judul           TEXT NOT NULL,
    isi             TEXT NOT NULL,
    lokasi          TEXT NOT NULL,
    kategori        TEXT NOT NULL,
    prioritas       TEXT NOT NULL CHECK (prioritas IN ('RENDAH','SEDANG','TINGGI')),
    instansi        TEXT NOT NULL,
    ringkasan       TEXT NOT NULL,
    sumber_analisis TEXT NOT NULL,
    status          TEXT NOT NULL CHECK (status IN ('DITERIMA','DIPROSES','SELESAI','DITOLAK')),
    dibuat          TEXT NOT NULL,
    diubah          TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS riwayat (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    kode    TEXT NOT NULL REFERENCES laporan(kode) ON DELETE CASCADE,
    status  TEXT NOT NULL,
    catatan TEXT NOT NULL,
    waktu   TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_riwayat_kode ON riwayat(kode);
CREATE TABLE IF NOT EXISTS foto (
    kode TEXT PRIMARY KEY REFERENCES laporan(kode) ON DELETE CASCADE,
    mime TEXT NOT NULL,
    data BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS arsip (
    kode  TEXT PRIMARY KEY REFERENCES laporan(kode) ON DELETE CASCADE,
    waktu TEXT NOT NULL
);
"""


class Database:
    def __init__(self, path: str):
        self._path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.koneksi() as k:
            k.executescript(SKEMA)

    @contextmanager
    def koneksi(self):
        k = sqlite3.connect(self._path, timeout=10)
        k.row_factory = sqlite3.Row
        k.execute("PRAGMA foreign_keys = ON")
        try:
            with k:  # commit bila sukses, rollback bila error
                yield k
        finally:
            k.close()
