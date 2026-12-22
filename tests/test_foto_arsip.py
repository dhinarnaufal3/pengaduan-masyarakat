"""Uji foto bukti dan arsip."""
import base64
import os
import tempfile

import pytest

os.environ.setdefault("DATABASE_PATH", os.path.join(tempfile.mkdtemp(), "impor.db"))

from fastapi.testclient import TestClient

from app.business_logic.exceptions import LaporanTidakValid
from app.business_logic.foto import MAKS_BYTE, baca_foto
from app.config import Settings
from app.main import create_app

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 20
DATA = dict(nama="Budi", kontak="081234567890", judul="Lampu jalan mati",
            isi="Lampu jalan di depan gang sudah mati selama tiga hari", lokasi="Jl. Anggrek 2")
ADMIN = {"X-Admin-Token": "token-uji"}


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


@pytest.fixture
def client(tmp_path):
    s = Settings(str(tmp_path / "f.db"), "token-uji", "", "", "", 0.0)
    with TestClient(create_app(s)) as c:
        yield c


@pytest.mark.parametrize("teks", ["bukan base64!!", b64(b"<svg></svg>"), b64(PNG + b"0" * MAKS_BYTE)])
def test_foto_ditolak(teks):
    with pytest.raises(LaporanTidakValid):
        baca_foto(teks)


def test_foto_hanya_untuk_petugas(client):
    kode = client.post("/api/laporan", json={**DATA, "foto": b64(PNG)}).json()["kode"]
    url = f"/api/admin/laporan/{kode}/foto"
    assert client.get(url).status_code == 401
    r = client.get(url, headers=ADMIN)
    assert r.content == PNG and r.headers["content-type"] == "image/png"
    assert client.get("/api/admin/laporan", headers=ADMIN).json()[0]["ada_foto"] is True


def test_tanpa_foto_404(client):
    kode = client.post("/api/laporan", json=DATA).json()["kode"]
    assert client.get(f"/api/admin/laporan/{kode}/foto", headers=ADMIN).status_code == 404


def test_foto_salah_tidak_menyimpan_laporan(client):
    r = client.post("/api/laporan", json={**DATA, "foto": b64(b"teks biasa")})
    assert r.status_code == 400
    assert client.get("/api/statistik").json()["total"] == 0


def test_arsip_dan_pulihkan(client):
    kode = client.post("/api/laporan", json=DATA).json()["kode"]
    url = f"/api/admin/laporan/{kode}/arsip"
    assert client.patch(url, json={"diarsipkan": True}).status_code == 401
    assert client.patch(url, headers=ADMIN, json={"diarsipkan": True}).status_code == 409
    client.patch(f"/api/admin/laporan/{kode}", headers=ADMIN,
                 json={"status": "DITOLAK", "catatan": "di luar wewenang"})
    for nilai in (True, False):
        assert client.patch(url, headers=ADMIN, json={"diarsipkan": nilai}).status_code == 200
        assert client.get("/api/admin/laporan", headers=ADMIN).json()[0]["diarsipkan"] is nilai
    assert client.get(f"/api/laporan/{kode}").status_code == 200
