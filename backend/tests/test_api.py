"""REST API: berhasil, gagal, validasi, login, dan hak akses."""
import pytest

from backend.tests.conftest import DATA, SANDI


def buat(client, **ubah):
    r = client.post("/api/laporan", json={**DATA, **ubah})
    assert r.status_code == 201, r.text
    return r.json()["kode"]


def test_post_201_dan_get_200(client):
    kode = buat(client)
    r = client.get(f"/api/laporan/{kode}")
    assert r.status_code == 200 and r.json()["kategori"] == "KEBERSIHAN"
    assert "nama" not in r.json() and "kontak" not in r.json()
    assert client.get("/api/statistik").json()["total"] == 1


@pytest.mark.parametrize("ubah", [
    {"kontak": "123"}, {"nama": ""}, {"isi": " " * 30}, {"judul": 123}, {"asing": "x"},
    {"judul": "a" * 121},
])
def test_422(client, ubah):
    assert client.post("/api/laporan", json={**DATA, **ubah}).status_code == 422


def test_duplikat_409_tidak_ada_404(client):
    buat(client)
    assert client.post("/api/laporan", json=DATA).status_code == 409
    assert client.get("/api/laporan/LPR-TIDAKADA").status_code == 404


@pytest.mark.parametrize("metode,url", [
    ("get", "/api/admin/laporan"), ("get", "/api/admin/users"), ("get", "/api/admin/audit"),
    ("delete", "/api/admin/laporan/LPR-X"), ("post", "/api/admin/kategori"),
])
def test_tanpa_login_401(client, metode, url):
    assert client.request(metode, url).status_code == 401


def test_petugas_tidak_boleh_fitur_admin(client, petugas):
    kode = buat(client)
    assert petugas.get("/api/admin/laporan").status_code == 200
    assert petugas.get("/api/admin/users").status_code == 403
    assert petugas.delete(f"/api/admin/laporan/{kode}").status_code == 403


def test_login_salah_dibatasi_dan_password_tidak_dipantulkan(client):
    salah = {"username": "admin", "password": "salah-sekali"}
    assert [client.post("/api/auth/login", json=salah).status_code for _ in range(6)] == [
        401] * 5 + [429]
    r = client.post("/api/auth/login", json={"username": "a", "password": "RAHASIA-SAYA"})
    assert r.status_code == 422 and "RAHASIA-SAYA" not in r.text


def test_cookie_aman_dan_logout(admin):
    r = admin.post("/api/auth/login", json={"username": "admin", "password": SANDI})
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=strict" in cookie
    lama = admin.cookies.get("sesi")
    assert admin.post("/api/auth/logout").status_code == 204
    admin.cookies.set("sesi", lama)
    assert admin.get("/api/auth/me").status_code == 401


def test_crud_laporan(client, petugas, admin):
    kode = buat(client)
    baru = dict(judul="Sampah di pasar", isi="Sampah di pasar belum diangkut sejak kemarin",
                lokasi="Pasar Lama 2", kategori="PELAYANAN", prioritas="TINGGI")
    r = petugas.put(f"/api/admin/laporan/{kode}", json=baru)
    assert r.status_code == 200 and r.json()["instansi"] == "Bagian Pelayanan Publik"
    assert petugas.get(f"/api/admin/laporan/{kode}").json()["judul"] == "Sampah di pasar"
    assert petugas.put(f"/api/admin/laporan/{kode}",
                       json={**baru, "kategori": "NGAWUR"}).status_code == 400
    assert admin.delete(f"/api/admin/laporan/{kode}").status_code == 204
    assert client.get(f"/api/laporan/{kode}").status_code == 404


def test_status_arsip_dan_evaluasi(client, petugas):
    kode = buat(client)
    url = f"/api/admin/laporan/{kode}"
    assert petugas.patch(f"{url}/arsip", json={"diarsipkan": True}).status_code == 409
    assert petugas.patch(url, json={"status": "SELESAI", "catatan": "lompat"}).status_code == 409
    tolak = {"status": "DITOLAK", "catatan": "bukan wewenang"}
    assert petugas.patch(url, json=tolak).status_code == 200
    assert petugas.patch(f"{url}/arsip", json={"diarsipkan": True}).status_code == 200
    r = petugas.post(f"{url}/evaluasi")
    assert r.status_code == 201 and r.json()["grade"] in "ABCD"
    d = petugas.get(url).json()
    assert d["diarsipkan"] and len(d["riwayat"]) == 2 and len(d["evaluasi"]) == 1


def test_crud_kategori(admin, client):
    r = admin.post("/api/admin/kategori", json={"kode": "KESEHATAN", "instansi": "Dinas Kesehatan"})
    assert r.status_code == 201
    id_ = r.json()["id"]
    r = admin.put(f"/api/admin/kategori/{id_}", json={"instansi": "Puskesmas"})
    assert r.status_code == 200
    assert admin.delete(f"/api/admin/kategori/{id_}").status_code == 204
    assert admin.delete("/api/admin/kategori/1").status_code == 409  # kategori bawaan
    assert admin.delete("/api/admin/kategori/999").status_code == 404


def test_crud_akun(admin):
    akun = {"username": "sari", "nama": "Sari", "password": SANDI, "role": "PETUGAS"}
    id_ = admin.post("/api/admin/users", json=akun).json()["id"]
    assert admin.post("/api/admin/users", json=akun).status_code == 409
    ubah = {"nama": "Sari Dewi", "role": "PETUGAS", "aktif": False}
    assert admin.put(f"/api/admin/users/{id_}", json=ubah).json()["aktif"] is False
    assert "password" not in admin.get(f"/api/admin/users/{id_}").text
    assert admin.post("/api/auth/login",
                      json={"username": "sari", "password": SANDI}).status_code == 401
    assert admin.delete(f"/api/admin/users/{id_}").status_code == 204
    assert admin.delete("/api/admin/users/1").status_code == 409  # diri sendiri


def test_ekspor_tanpa_identitas_dan_aman_dari_rumus(client, petugas):
    buat(client, judul="=HYPERLINK(1)")
    csv = petugas.get("/api/admin/ekspor?format=csv").text
    assert "'=HYPERLINK" in csv and "081234567890" not in csv
    assert petugas.get("/api/admin/ekspor?format=json").json()[0]["judul"] == "=HYPERLINK(1)"
    assert petugas.get("/api/admin/ekspor?format=xml").status_code == 422


def test_galat_sistem_500_tanpa_bocoran(client, container, monkeypatch):
    def rusak():
        raise RuntimeError("password database bocor")

    monkeypatch.setattr(container, "rekap", rusak)
    r = client.get("/api/statistik")
    assert r.status_code == 500 and "bocor" not in r.text
    assert 500 in container.tracker.get_frequency_by_status()
