"""Memindahkan data lama (SQLite versi 1.x) ke PostgreSQL, sekali saja."""
import os
import sqlite3
from datetime import datetime

from dotenv import load_dotenv
from sqlalchemy import func, select

from backend.config import Settings
from backend.data_access.database import Database
from backend.models import (
    ArsipModel,
    FotoModel,
    KategoriModel,
    LaporanModel,
    RiwayatModel,
)


def impor(path: str, db: Database) -> int:
    if not path or not os.path.isfile(path):
        print("Tidak ada data SQLite lama.")
        return 0
    lama = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    lama.row_factory = sqlite3.Row
    ada = {r[0] for r in lama.execute("SELECT name FROM sqlite_master WHERE type='table'")}

    def baca(tabel, urut="rowid"):
        return [dict(r) for r in lama.execute(f"SELECT * FROM {tabel} ORDER BY {urut}")] \
            if tabel in ada else []

    try:
        with db.sesi() as s:  # semua berhasil atau tidak sama sekali
            if s.scalar(select(func.count()).select_from(LaporanModel)):
                print("PostgreSQL sudah berisi laporan, impor dilewati.")
                return 0
            kategori = dict(s.execute(select(KategoriModel.kode, KategoriModel.id)).all())
            laporan = baca("laporan")
            for b in laporan:
                b["kategori_id"] = kategori.get(b.pop("kategori"), kategori["LAINNYA"])
                b.pop("instansi")
                b["dibuat"] = datetime.fromisoformat(b["dibuat"])
                b["diubah"] = datetime.fromisoformat(b["diubah"])
                s.add(LaporanModel(**b))
            s.flush()
            for b in baca("riwayat", "id"):
                b.pop("id")
                b["waktu"] = datetime.fromisoformat(b["waktu"])
                s.add(RiwayatModel(**b))
            for b in baca("foto"):
                s.add(FotoModel(**b))
            for b in baca("arsip"):
                s.add(ArsipModel(kode=b["kode"], waktu=datetime.fromisoformat(b["waktu"])))
        print(f"{len(laporan)} laporan lama dipindahkan.")
        return len(laporan)
    finally:
        lama.close()


if __name__ == "__main__":
    load_dotenv()
    impor(os.getenv("DATABASE_PATH", ""), Database(Settings.from_env().database_url))
