"""Titik masuk REST API."""
import re
import secrets
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.concurrency import run_in_threadpool

from backend.audit_log.entry import LogEntry
from backend.config import Settings
from backend.container import Container
from backend.presentation import handlers
from backend.presentation.routes import router


def create_app(settings: Settings | None = None) -> FastAPI:
    container = Container(settings or Settings.from_env())
    app = FastAPI(title="SuaraWarga - API Pengaduan Masyarakat", version="2.0.0")
    app.state.container = container

    @app.middleware("http")
    async def catat_akses(request: Request, call_next):
        try:
            response = await call_next(request)
        except Exception as e:  # kesalahan sistem tetap tercatat dan aplikasi tetap hidup
            response = handlers.galat_sistem(e)
        path = request.url.path
        kunci = container.settings.internal_key
        internal = bool(kunci) and secrets.compare_digest(
            request.headers.get("x-internal-key", "").encode(), kunci.encode())
        if not internal and path != "/api/monitoring":
            # Kode tiket tidak ikut tercatat
            path = re.sub(r"LPR-[0-9A-Za-z]+", "{kode}", path)[:80]
            ip = (request.client.host if request.client else "-")[:64]
            await run_in_threadpool(
                container.audit.catat, LogEntry(ip, path, response.status_code),
                waktu=datetime.now(timezone.utc), method=request.method[:8],
                user_id=getattr(request.state, "user_id", None))
        return response

    if container.settings.cors_origins:
        app.add_middleware(CORSMiddleware, allow_origins=list(container.settings.cors_origins),
                           allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    handlers.pasang(app)
    app.include_router(router)
    return app
