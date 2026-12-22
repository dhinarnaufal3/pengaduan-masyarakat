"""Titik masuk aplikasi."""
import asyncio
import re
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.business_logic.entities import LogEntry
from app.business_logic.exceptions import (
    ArsipTidakSah, DomainError, FotoTidakDitemukan, LaporanDuplikat, LaporanTidakDitemukan, TransisiStatusTidakSah,
)
from app.config import Settings
from app.container import Container
from app.presentation import api, realtime, web

KODE_HTTP = {LaporanDuplikat: 409, TransisiStatusTidakSah: 409, LaporanTidakDitemukan: 404,
             ArsipTidakSah: 409, FotoTidakDitemukan: 404}


async def ticker(c: Container):
    """Server push tiap 5 detik tanpa diminta klien."""
    while True:
        await asyncio.sleep(5)
        if c.hub.jumlah:
            await c.hub.siarkan({"type": "tick", "online": c.hub.jumlah,
                                 "waktu": datetime.now(timezone.utc).isoformat(timespec="seconds")})


def create_app(settings: Settings | None = None) -> FastAPI:
    container = Container(settings or Settings.from_env())

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        tugas = asyncio.create_task(ticker(container))
        yield
        tugas.cancel()

    app = FastAPI(title="SuaraWarga - API Pengaduan Masyarakat", version="1.0.0",
                  lifespan=lifespan)
    app.state.container = container

    @app.middleware("http")
    async def catat_akses(request: Request, call_next):
        response = await call_next(request)
        path = request.url.path
        if not path.startswith("/static") and path != "/api/monitoring":
            path = re.sub(r"LPR-[0-9A-Fa-f]+", "{kode}", path)  # kode tiket tidak ikut tercatat
            ip = request.client.host if request.client else "-"
            container.tracker.catat(LogEntry(ip, path[:80], response.status_code))
        return response

    @app.exception_handler(DomainError)
    async def tangani_domain_error(_: Request, e: DomainError):
        return JSONResponse(status_code=KODE_HTTP.get(type(e), 400), content={"detail": str(e)})

    app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
    app.include_router(api.router)
    app.include_router(web.router)
    app.include_router(realtime.router)
    return app


app = create_app()
