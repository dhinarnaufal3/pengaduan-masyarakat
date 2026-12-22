"""Validasi request di pintu masuk (Modul 6)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LaporanRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    nama: str = Field(min_length=3, max_length=80)
    kontak: str = Field(pattern=r"^08\d{8,11}$", description="Nomor HP, contoh 081234567890")
    judul: str = Field(min_length=5, max_length=120)
    isi: str = Field(min_length=20, max_length=2000)
    lokasi: str = Field(min_length=5, max_length=150)
    foto: str | None = Field(default=None, max_length=2_900_000,
                             description="Opsional: gambar base64, maksimal 2 MB")


class LaporanDibuat(BaseModel):
    kode: str
    kategori: str
    prioritas: str
    instansi: str
    status: str
    sumber_analisis: str


class StatusRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    status: Literal["DIPROSES", "SELESAI", "DITOLAK"]
    catatan: str = Field(min_length=3, max_length=300)


class ArsipRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    diarsipkan: bool


class SimulasiRequest(BaseModel):
    mode: Literal["normal", "tidak_stabil", "mati", "json_rusak"]
