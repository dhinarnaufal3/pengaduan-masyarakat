"""Mengubah domain error menjadi respons HTTP tanpa membocorkan detail sistem."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from backend.business_logic import exceptions as ex

KODE_HTTP = {
    ex.LaporanTidakValid: 400, ex.LaporanDuplikat: 409, ex.TransisiStatusTidakSah: 409,
    ex.ArsipTidakSah: 409, ex.DataBentrok: 409, ex.AturanDilanggar: 409,
    ex.LaporanTidakDitemukan: 404, ex.FotoTidakDitemukan: 404, ex.DataTidakDitemukan: 404,
    ex.LoginGagal: 401, ex.TerlaluBanyakPercobaan: 429,
}


def galat_sistem(e: Exception) -> JSONResponse:
    logging.getLogger("pengaduan").error("kesalahan sistem: %s", type(e).__name__)
    return JSONResponse(status_code=500, content={"detail": "Terjadi kesalahan sistem."})


def pasang(app: FastAPI) -> None:
    @app.exception_handler(ex.DomainError)
    async def domain(_: Request, e: ex.DomainError):
        return JSONResponse(status_code=KODE_HTTP.get(type(e), 400), content={"detail": str(e)})

    @app.exception_handler(RequestValidationError)
    async def validasi(_: Request, e: RequestValidationError):
        # 'input' dibuang agar password atau data pribadi tidak dipantulkan kembali
        rinci = [{"loc": x["loc"], "msg": x["msg"], "type": x["type"]} for x in e.errors()]
        return JSONResponse(status_code=422, content={"detail": rinci})

    @app.exception_handler(IntegrityError)
    async def bentrok(_: Request, e: IntegrityError):
        return JSONResponse(status_code=409, content={"detail": "Data bentrok dengan data lain."})
