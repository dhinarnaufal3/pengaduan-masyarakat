"""Dependency injection gaya FastAPI."""
import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request

from app.container import Container


def get_container(request: Request) -> Container:
    return request.app.state.container


ContainerDep = Annotated[Container, Depends(get_container)]


def wajib_admin(c: ContainerDep, x_admin_token: Annotated[str, Header()] = "") -> None:
    token = c.settings.admin_token
    if not token or not secrets.compare_digest(x_admin_token.encode(), token.encode()):
        c.logger.catat("admin_ditolak")
        raise HTTPException(status_code=401, detail="Token admin salah atau belum diatur.")
