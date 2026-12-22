"""REST API. Hanya menerjemahkan HTTP ke pemanggilan service."""
from fastapi import APIRouter, Depends
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool

from app.business_logic.exceptions import FotoTidakDitemukan
from app.business_logic.statistik import rekap_laporan
from app.presentation.dependencies import ContainerDep, wajib_admin
from app.presentation.schemas import (
    ArsipRequest, LaporanDibuat, LaporanRequest, SimulasiRequest, StatusRequest,
)

router = APIRouter(prefix="/api")


@router.post("/laporan", status_code=201, response_model=LaporanDibuat)
async def buat_laporan(data: LaporanRequest, c: ContainerDep):
    # Service dijalankan di thread agar jeda retry tidak memblokir server
    laporan = await run_in_threadpool(c.service.buat, **data.model_dump())
    c.logger.catat("laporan_dibuat", kategori=laporan.kategori, sumber=laporan.sumber_analisis)
    await c.hub.siarkan({"type": "laporan_baru", "kategori": laporan.kategori,
                         "prioritas": laporan.prioritas})
    await c.hub.siarkan({"type": "statistik", "data": rekap_laporan(c.service.daftar())})
    return laporan._asdict()


@router.get("/laporan/{kode}")
def lacak_laporan(kode: str, c: ContainerDep):
    laporan, riwayat = c.service.lacak(kode)
    # Nama dan kontak pelapor sengaja tidak dikirim
    publik = ("kode", "judul", "kategori", "prioritas", "instansi", "status", "dibuat")
    return {**{f: getattr(laporan, f) for f in publik},
            "riwayat": [r._asdict() for r in riwayat]}


@router.get("/statistik")
def statistik(c: ContainerDep):
    return rekap_laporan(c.service.daftar())


@router.get("/monitoring")
def monitoring(c: ContainerDep):
    return {**c.tracker.ringkasan(), "online": c.hub.jumlah,
            "mode_ai": c.simulasi.mode, "kejadian": list(c.logger.terakhir)[::-1]}


@router.get("/admin/laporan", dependencies=[Depends(wajib_admin)])
def admin_daftar(c: ContainerDep):
    arsip, berfoto = c.arsip.daftar_kode(), c.foto.kode_berfoto()
    return [{**l._asdict(), "diarsipkan": l.kode in arsip, "ada_foto": l.kode in berfoto}
            for l in c.service.daftar()]


@router.get("/admin/laporan/{kode}/foto", dependencies=[Depends(wajib_admin)])
def admin_foto(kode: str, c: ContainerDep):
    foto = c.foto.ambil_foto(kode)
    if foto is None:
        raise FotoTidakDitemukan("Laporan ini tidak memiliki foto.")
    return Response(foto.data, media_type=foto.mime,
                    headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"})


@router.patch("/admin/laporan/{kode}/arsip", dependencies=[Depends(wajib_admin)])
def admin_arsip(kode: str, data: ArsipRequest, c: ContainerDep):
    c.arsip.atur(kode, data.diarsipkan)
    c.logger.catat("arsip_diubah", diarsipkan=data.diarsipkan)
    return {"kode": kode, "diarsipkan": data.diarsipkan}


@router.patch("/admin/laporan/{kode}", dependencies=[Depends(wajib_admin)])
async def admin_ubah_status(kode: str, data: StatusRequest, c: ContainerDep):
    laporan = await run_in_threadpool(c.service.ubah_status, kode, data.status, data.catatan)
    c.logger.catat("status_diubah", status=laporan.status)
    await c.hub.siarkan({"type": "statistik", "data": rekap_laporan(c.service.daftar())})
    return {"kode": laporan.kode, "status": laporan.status}


@router.post("/admin/simulasi-ai", dependencies=[Depends(wajib_admin)])
def admin_simulasi(data: SimulasiRequest, c: ContainerDep):
    c.simulasi.atur(data.mode)
    c.logger.catat("mode_simulasi_diubah", mode=data.mode)
    return {"mode": c.simulasi.mode}
