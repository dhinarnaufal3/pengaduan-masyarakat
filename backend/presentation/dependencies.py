"""Dependency injection gaya FastAPI, termasuk pemeriksaan login dan peran."""
from typing import Annotated

from fastapi import Depends, HTTPException, Request

from backend.container import Container
from backend.models.entities import ADMIN, Pengguna

COOKIE = "sesi"


def get_container(request: Request) -> Container:
    return request.app.state.container


ContainerDep = Annotated[Container, Depends(get_container)]


def wajib_login(request: Request, c: ContainerDep) -> Pengguna:
    user = c.auth.pemilik(request.cookies.get(COOKIE, ""))
    if user is None:
        raise HTTPException(401, "Silakan login terlebih dahulu.")
    request.state.user_id = user.id  # dipakai audit log
    return user


Petugas = Annotated[Pengguna, Depends(wajib_login)]


def wajib_admin(user: Petugas) -> Pengguna:
    if user.role != ADMIN:
        raise HTTPException(403, "Hanya admin yang boleh melakukan ini.")
    return user


Admin = Annotated[Pengguna, Depends(wajib_admin)]
