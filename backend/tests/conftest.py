"""Setiap tes memakai database kosong.

Default: SQLite sementara (cepat, tanpa instalasi). Di GitHub Actions dan untuk
bukti Materi 5, isi TEST_DATABASE_URL dengan alamat PostgreSQL KHUSUS UJI.
Isi database itu dihapus setiap tes.
"""
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert

from backend.config import Settings, normalkan_url
from backend.data_access.database import Database
from backend.main import create_app
from backend.models import Base, KategoriModel
from backend.models.entities import ADMIN, KATEGORI_BAWAAN, PETUGAS

DATA = dict(nama="Budi", kontak="081234567890", judul="Sampah menumpuk",
            isi="Sampah menumpuk di pinggir jalan sudah satu minggu dan bau",
            lokasi="Jl. Melati 5")
SANDI = "sandi-uji-123"


@pytest.fixture
def url_db(tmp_path):
    url = normalkan_url(os.getenv("TEST_DATABASE_URL", f"sqlite:///{tmp_path}/uji.db"))
    db = Database(url)
    Base.metadata.drop_all(db.engine)
    Base.metadata.create_all(db.engine)
    with db.sesi() as s:
        s.execute(insert(KategoriModel), [
            {"kode": k, "instansi": v} for k, v in KATEGORI_BAWAAN.items()])
    db.engine.dispose()
    return url


@pytest.fixture
def settings(url_db, tmp_path):
    return Settings(database_url=url_db, internal_key="kunci-uji", retry_delay=0.0,
                    log_dir=str(tmp_path / "logs"))


@pytest.fixture
def app(settings):
    aplikasi = create_app(settings)
    auth = aplikasi.state.container.auth
    auth.buat("admin", "Admin Uji", SANDI, ADMIN)
    auth.buat("petugas", "Petugas Uji", SANDI, PETUGAS)
    yield aplikasi
    aplikasi.state.container.db.engine.dispose()


@pytest.fixture
def container(app):
    return app.state.container


@pytest.fixture
def client(app):
    with TestClient(app) as c:
        yield c


def _login(app, nama):
    c = TestClient(app)
    assert c.post("/api/auth/login", json={"username": nama, "password": SANDI}).status_code == 200
    return c


@pytest.fixture
def admin(app):
    return _login(app, "admin")


@pytest.fixture
def petugas(app):
    return _login(app, "petugas")
