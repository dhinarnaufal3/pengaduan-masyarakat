"""REST API. Hanya menerjemahkan HTTP ke pemanggilan service."""
from fastapi import APIRouter, Query, Request
from fastapi.responses import Response

from backend.business_logic.exceptions import DataTidakDitemukan, FotoTidakDitemukan
from backend.business_logic.laporan import EKSPOR
from backend.presentation.dependencies import COOKIE, Admin, ContainerDep, Petugas
from backend.schemas.request import (
    ArsipRequest,
    KategoriRequest,
    KategoriUbahRequest,
    LaporanDibuat,
    LaporanRequest,
    LaporanUbahRequest,
    LoginRequest,
    SimulasiRequest,
    StatusRequest,
    UserRequest,
    UserUbahRequest,
)

router = APIRouter(prefix="/api")
# Fungsi sengaja 'def' biasa: FastAPI menjalankannya di thread terpisah,
# sehingga query database dan jeda retry tidak memblokir server.


def _siarkan_statistik(c) -> None:
    c.notifier.kirim({"type": "statistik", "data": c.rekap()})


# ---------- publik ----------
@router.post("/laporan", status_code=201, response_model=LaporanDibuat, tags=["Publik"])
def buat_laporan(data: LaporanRequest, c: ContainerDep):
    laporan = c.service.buat(**data.model_dump())
    c.notifier.kirim({"type": "laporan_baru", "kategori": laporan.kategori,
                      "prioritas": laporan.prioritas})
    _siarkan_statistik(c)
    return laporan._asdict()


@router.get("/laporan/{kode}", tags=["Publik"])
def lacak_laporan(kode: str, c: ContainerDep):
    laporan, riwayat = c.service.lacak(kode)
    publik = ("kode", "judul", "kategori", "prioritas", "instansi", "status", "dibuat")
    return {**{f: getattr(laporan, f) for f in publik},
            "riwayat": [r._asdict() for r in riwayat]}


@router.get("/statistik", tags=["Publik"])
def statistik(c: ContainerDep):
    return c.rekap()


@router.get("/monitoring", tags=["Publik"])
def monitoring(c: ContainerDep):
    return {**c.tracker.ringkasan(), "mode_ai": c.gangguan.mode,
            "kejadian": list(c.logger.terakhir)[::-1]}


# ---------- autentikasi ----------
def _profil(u):
    return {"id": u.id, "username": u.username, "nama": u.nama, "role": u.role, "aktif": u.aktif}


@router.post("/auth/login", tags=["Autentikasi"])
def login(data: LoginRequest, request: Request, response: Response, c: ContainerDep):
    ip = request.client.host if request.client else "-"
    token, user = c.auth.login(data.username, data.password, ip)
    request.state.user_id = user.id
    response.set_cookie(COOKIE, token, max_age=8 * 3600, httponly=True, samesite="strict",
                        secure=c.settings.cookie_secure, path="/")
    return _profil(user)


@router.post("/auth/logout", status_code=204, tags=["Autentikasi"])
def logout(request: Request, response: Response, c: ContainerDep, user: Petugas):
    c.auth.logout(request.cookies.get(COOKIE, ""))
    response.delete_cookie(COOKIE, path="/")


@router.get("/auth/me", tags=["Autentikasi"])
def saya(user: Petugas):
    return _profil(user)


# ---------- laporan (petugas dan admin) ----------
def _baris(laporan, arsip, berfoto):
    return {**laporan._asdict(), "diarsipkan": laporan.kode in arsip,
            "ada_foto": laporan.kode in berfoto}


@router.get("/admin/laporan", tags=["Petugas"])
def daftar_laporan(c: ContainerDep, user: Petugas):
    arsip, berfoto = c.arsip.daftar_kode(), c.foto.kode_berfoto()
    return [_baris(x, arsip, berfoto) for x in c.service.daftar()]


@router.get("/admin/laporan/{kode}", tags=["Petugas"])
def detail_laporan(kode: str, c: ContainerDep, user: Petugas):
    laporan, riwayat = c.service.lacak(kode)
    return {**_baris(laporan, c.arsip.daftar_kode(), c.foto.kode_berfoto()),
            "riwayat": [r._asdict() for r in riwayat],
            "evaluasi": [e._asdict() for e in c.evaluasi.untuk(laporan.kode)]}


@router.put("/admin/laporan/{kode}", tags=["Petugas"])
def ubah_laporan(kode: str, data: LaporanUbahRequest, c: ContainerDep, user: Petugas):
    laporan = c.service.ubah(kode, data.model_dump())
    _siarkan_statistik(c)
    return laporan._asdict()


@router.delete("/admin/laporan/{kode}", status_code=204, tags=["Admin"])
def hapus_laporan(kode: str, c: ContainerDep, user: Admin):
    c.service.hapus(kode)
    _siarkan_statistik(c)


@router.patch("/admin/laporan/{kode}", tags=["Petugas"])
def ubah_status(kode: str, data: StatusRequest, c: ContainerDep, user: Petugas):
    laporan = c.service.ubah_status(kode, data.status, data.catatan, user.id)
    _siarkan_statistik(c)
    return {"kode": laporan.kode, "status": laporan.status}


@router.patch("/admin/laporan/{kode}/arsip", tags=["Petugas"])
def arsipkan(kode: str, data: ArsipRequest, c: ContainerDep, user: Petugas):
    c.arsip.atur(kode, data.diarsipkan, user.id)
    return {"kode": kode, "diarsipkan": data.diarsipkan}


@router.get("/admin/laporan/{kode}/foto", tags=["Petugas"])
def foto_bukti(kode: str, c: ContainerDep, user: Petugas):
    foto = c.foto.ambil_foto(kode)
    if foto is None:
        raise FotoTidakDitemukan("Laporan ini tidak memiliki foto.")
    return Response(foto.data, media_type=foto.mime,
                    headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


@router.post("/admin/laporan/{kode}/evaluasi", status_code=201, tags=["Petugas"])
def evaluasi_ai(kode: str, c: ContainerDep, user: Petugas):
    return c.nilai_laporan(kode)._asdict()


@router.get("/admin/ekspor", tags=["Petugas"])
def ekspor(c: ContainerDep, user: Petugas, format: str = Query("csv", pattern="^(csv|json)$")):
    pengekspor = EKSPOR[format]
    baris = [{k: v for k, v in x._asdict().items() if k not in ("nama", "kontak")}
             for x in c.service.daftar()]
    return Response(pengekspor.ekspor(baris), media_type=pengekspor.mime, headers={
        "Content-Disposition": f"attachment; filename=laporan.{pengekspor.ekstensi}"})


@router.get("/admin/kategori", tags=["Petugas"])
def daftar_kategori(c: ContainerDep, user: Petugas):
    return [k._asdict() for k in c.kategori.daftar()]


# ---------- khusus admin ----------
@router.post("/admin/kategori", status_code=201, tags=["Admin"])
def buat_kategori(data: KategoriRequest, c: ContainerDep, user: Admin):
    return c.kategori.buat(data.kode, data.instansi)._asdict()


@router.put("/admin/kategori/{id_}", tags=["Admin"])
def ubah_kategori(id_: int, data: KategoriUbahRequest, c: ContainerDep, user: Admin):
    c.kategori.ubah(id_, data.instansi)
    return {"id": id_, "instansi": data.instansi}


@router.delete("/admin/kategori/{id_}", status_code=204, tags=["Admin"])
def hapus_kategori(id_: int, c: ContainerDep, user: Admin):
    c.kategori.hapus(id_)


@router.get("/admin/users", tags=["Admin"])
def daftar_user(c: ContainerDep, user: Admin):
    return [_profil(u) for u in c.auth.daftar()]


@router.get("/admin/users/{id_}", tags=["Admin"])
def detail_user(id_: int, c: ContainerDep, user: Admin):
    for u in c.auth.daftar():
        if u.id == id_:
            return _profil(u)
    raise DataTidakDitemukan("Akun tidak ditemukan.")


@router.post("/admin/users", status_code=201, tags=["Admin"])
def buat_user(data: UserRequest, c: ContainerDep, user: Admin):
    return _profil(c.auth.buat(**data.model_dump()))


@router.put("/admin/users/{id_}", tags=["Admin"])
def ubah_user(id_: int, data: UserUbahRequest, c: ContainerDep, user: Admin):
    return _profil(c.auth.ubah(id_, user, **data.model_dump()))


@router.delete("/admin/users/{id_}", status_code=204, tags=["Admin"])
def hapus_user(id_: int, c: ContainerDep, user: Admin):
    c.auth.hapus(id_, user)


@router.get("/admin/audit", tags=["Admin"])
def audit(c: ContainerDep, user: Admin, limit: int = Query(100, ge=1, le=500),
          status_code: int | None = Query(None, ge=100, le=599)):
    return {"ringkasan": c.audit_repo.ringkasan(),
            "riwayat": c.audit_repo.terbaru(limit, status_code)}


@router.post("/admin/simulasi-ai", tags=["Admin"])
def simulasi_ai(data: SimulasiRequest, c: ContainerDep, user: Admin):
    c.gangguan.atur(data.mode)
    return {"mode": c.gangguan.mode}
