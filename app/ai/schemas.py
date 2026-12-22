"""Keluaran AI wajib lolos skema ini (Modul 7)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Kategori = Literal["INFRASTRUKTUR", "KEBERSIHAN", "KEAMANAN", "PELAYANAN", "LAINNYA"]
Prioritas = Literal["RENDAH", "SEDANG", "TINGGI"]


class HasilAnalisis(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kategori: Kategori
    prioritas: Prioritas
    instansi: str = Field(min_length=3, max_length=100)
    ringkasan: str = Field(min_length=1, max_length=200)
    keyakinan: float = Field(ge=0.0, le=1.0)
    sumber: str = "ai"
