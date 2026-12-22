"""Uji HTTP dan WebSocket dengan TestClient."""
import os
import tempfile

import pytest

# Supaya 'app = create_app()' saat import tidak menyentuh database asli
os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "impor.db")

from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

DATA = dict(nama="Budi", kontak="081234567890", judul="Sampah menumpuk",
            isi="Sampah menumpuk di pinggir jalan sudah satu minggu dan bau",
            lokasi="Jl. Melati 5")
ADMIN = {"X-Admin-Token": "token-uji"}


@pytest.fixture
def client(tmp_path):
    s = Settings(str(tmp_path / "api.db"), "token-uji", "", "", "", 0.0)
    with TestClient(create_app(s)) as c:
        yield c


def test_buat_201(client):
    r = client.post("/api/laporan", json=DATA)
    assert r.status_code == 201 and r.json()["kategori"] == "KEBERSIHAN"


@pytest.mark.parametrize("ubah", [{"kontak": "123"}, {"nama": "a"}, {"isi": " " * 30}])
def test_422(client, ubah):
    assert client.post("/api/laporan", json={**DATA, **ubah}).status_code == 422


def test_duplikat_409_dan_tidak_ada_404(client):
    client.post("/api/laporan", json=DATA)
    assert client.post("/api/laporan", json=DATA).status_code == 409
    assert client.get("/api/laporan/LPR-XXXX").status_code == 404


def test_lacak_tidak_bocorkan_identitas(client):
    kode = client.post("/api/laporan", json=DATA).json()["kode"]
    body = client.get(f"/api/laporan/{kode}").json()
    assert "nama" not in body and "kontak" not in body


def test_admin(client):
    kode = client.post("/api/laporan", json=DATA).json()["kode"]
    assert client.get("/api/admin/laporan").status_code == 401
    assert client.get("/api/admin/laporan", headers=ADMIN).status_code == 200
    r = client.patch(f"/api/admin/laporan/{kode}", headers=ADMIN,
                     json={"status": "DIPROSES", "catatan": "petugas menuju lokasi"})
    assert r.json()["status"] == "DIPROSES"


@pytest.mark.parametrize("url", ["/", "/lacak", "/ssr", "/csr", "/monitoring", "/admin"])
def test_halaman(client, url):
    assert client.get(url).status_code == 200


def test_beda_ssr_csr_dan_xss(client):
    # Judul tidak tampil di halaman publik, jadi kategori dipakai sebagai penanda
    client.post("/api/laporan", json={**DATA, "judul": "<script>alert(1)</script>"})
    assert "KEBERSIHAN" in client.get("/ssr").text
    assert "KEBERSIHAN" not in client.get("/csr").text
    assert "<script>alert" not in client.get("/ssr").text


def test_websocket(client):
    with client.websocket_connect("/ws") as ws:
        assert ws.receive_json() == {"type": "online", "jumlah": 1}
        assert ws.receive_json()["type"] == "statistik"
        client.post("/api/laporan", json=DATA)
        assert ws.receive_json()["type"] == "laporan_baru"
        assert ws.receive_json()["data"]["total"] == 1
