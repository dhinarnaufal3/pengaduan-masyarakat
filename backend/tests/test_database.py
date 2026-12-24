"""Materi 5: CRUD, Foreign Key, data tidak ditemukan/tidak valid, migrasi, impor."""
import base64
import sqlite3

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import func, inspect, select
from sqlalchemy.exc import IntegrityError

from backend.business_logic.exceptions import LaporanTidakDitemukan, LaporanTidakValid
from backend.business_logic.foto import MAKS_BYTE, baca_foto
from backend.data_access.database import Database
from backend.models import Base, FotoModel, KategoriModel, LaporanModel, RiwayatModel
from backend.scripts.impor_sqlite import impor
from backend.tests.conftest import DATA

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20


def jumlah(container, model):
    with container.db.sesi() as s:
        return s.scalar(select(func.count()).select_from(model))


def test_simpan_ambil_ubah_hapus(container):
    service = container.service
    laporan = service.buat(**DATA, foto=base64.b64encode(PNG).decode())
    assert service.cari(laporan.kode.lower()).judul == DATA["judul"]
    assert service.ubah_status(laporan.kode, "DIPROSES", "dikerjakan").status == "DIPROSES"
    assert container.foto.ambil_foto(laporan.kode).data == PNG
    service.hapus(laporan.kode)
    assert jumlah(container, LaporanModel) == 0
    assert jumlah(container, RiwayatModel) == 0 and jumlah(container, FotoModel) == 0


def test_foreign_key(container):
    with pytest.raises(IntegrityError), container.db.sesi() as s:
        s.add(FotoModel(kode="LPR-TIDAKADA", mime="image/png", data=PNG))
    container.service.buat(**DATA)
    with pytest.raises(IntegrityError), container.db.sesi() as s:  # RESTRICT
        s.delete(s.scalar(select(KategoriModel).where(KategoriModel.kode == "KEBERSIHAN")))


def test_tidak_ditemukan(container):
    with pytest.raises(LaporanTidakDitemukan):
        container.service.hapus("LPR-TIDAKADA")


@pytest.mark.parametrize("ubah", [{"judul": "abc"}, {"isi": "pendek"}])
def test_tidak_valid(container, ubah):
    with pytest.raises(LaporanTidakValid):
        container.service.buat(**{**DATA, **ubah})
    assert jumlah(container, LaporanModel) == 0


@pytest.mark.parametrize("teks", [
    "bukan base64!!", base64.b64encode(b"<svg></svg>").decode(),
    base64.b64encode(PNG + b"0" * MAKS_BYTE).decode(),
])
def test_foto_ditolak(teks):
    with pytest.raises(LaporanTidakValid):
        baca_foto(teks)


def test_migrasi_alembic(tmp_path):
    url = f"sqlite:///{tmp_path}/migrasi.db"
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url)
    command.upgrade(cfg, "head")
    tabel = set(inspect(Database(url).engine).get_table_names())
    assert set(Base.metadata.tables) <= tabel
    command.check(cfg)  # model dan migrasi harus sama
    command.downgrade(cfg, "base")


def test_impor_data_versi_lama(container, tmp_path):
    lama = tmp_path / "lama.db"
    k = sqlite3.connect(lama)
    k.executescript("""
    CREATE TABLE laporan (kode TEXT PRIMARY KEY, nama, kontak, judul, isi, lokasi, kategori,
      prioritas, instansi, ringkasan, sumber_analisis, status, dibuat, diubah);
    CREATE TABLE riwayat (id INTEGER PRIMARY KEY, kode, status, catatan, waktu);
    CREATE TABLE foto (kode TEXT PRIMARY KEY, mime, data);
    CREATE TABLE arsip (kode TEXT PRIMARY KEY, waktu);
    """)
    t = "2026-12-01T01:00:00+00:00"
    k.execute("INSERT INTO laporan VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
        "LPR-LAMA", "Ani", "081200000000", "Judul lama", "Isi laporan lama yang panjang",
        "Jl. Lama 1", "KEAMANAN", "RENDAH", "x", "Judul lama", "aturan-lokal", "SELESAI", t, t))
    k.execute("INSERT INTO riwayat VALUES (1,'LPR-LAMA','DITERIMA','masuk',?)", (t,))
    k.execute("INSERT INTO foto VALUES ('LPR-LAMA','image/png',?)", (PNG,))
    k.execute("INSERT INTO arsip VALUES ('LPR-LAMA',?)", (t,))
    k.commit()
    k.close()
    assert impor(str(lama), container.db) == 1
    assert impor(str(lama), container.db) == 0  # tidak dobel
    assert container.foto.ambil_foto("LPR-LAMA").data == PNG
    assert container.arsip.daftar_kode() == {"LPR-LAMA"}
    assert container.service.cari("LPR-LAMA").dibuat == t
    assert impor("", container.db) == 0
