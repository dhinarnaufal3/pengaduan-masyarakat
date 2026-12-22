"""Halaman HTML. /ssr dirakit server, /csr dirakit browser (Modul 10)."""
from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.business_logic.statistik import rekap_laporan
from app.presentation.dependencies import ContainerDep

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory=Path(__file__).parent.parent / "templates")


def halaman(nama: str):
    def tampil(request: Request):
        return templates.TemplateResponse(request, f"{nama}.html", {"aktif": nama})
    return tampil


router.get("/", response_class=HTMLResponse)(halaman("beranda"))
router.get("/lacak", response_class=HTMLResponse)(halaman("lacak"))
router.get("/csr", response_class=HTMLResponse)(halaman("csr"))
router.get("/monitoring", response_class=HTMLResponse)(halaman("monitoring"))
router.get("/admin", response_class=HTMLResponse)(halaman("admin"))


@router.get("/ssr", response_class=HTMLResponse)
def ssr(request: Request, c: ContainerDep):
    return templates.TemplateResponse(
        request, "ssr.html", {"aktif": "ssr", "rekap": rekap_laporan(c.service.daftar())})
