"""Validasi request di pintu masuk."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class _Ketat(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class LaporanRequest(_Ketat):
    nama: str = Field(min_length=3, max_length=80)
    kontak: str = Field(pattern=r"^08\d{8,11}$", description="Nomor HP, contoh 081234567890")
    judul: str = Field(min_length=5, max_length=120)
    isi: str = Field(min_length=20, max_length=2000)
    lokasi: str = Field(min_length=5, max_length=150)
    foto: str | None = Field(default=None, max_length=2_900_000,
                             description="Opsional: gambar base64, maksimal 2 MB")


class LaporanUbahRequest(_Ketat):
    judul: str = Field(min_length=5, max_length=120)
    isi: str = Field(min_length=20, max_length=2000)
    lokasi: str = Field(min_length=5, max_length=150)
    kategori: str = Field(min_length=3, max_length=30)
    prioritas: Literal["RENDAH", "SEDANG", "TINGGI"]


class LaporanDibuat(BaseModel):
    kode: str
    kategori: str
    prioritas: str
    instansi: str
    status: str
    sumber_analisis: str


class StatusRequest(_Ketat):
    status: Literal["DIPROSES", "SELESAI", "DITOLAK"]
    catatan: str = Field(min_length=3, max_length=300)


class ArsipRequest(_Ketat):
    diarsipkan: bool


class SimulasiRequest(_Ketat):
    mode: Literal["normal", "tidak_stabil", "mati", "json_rusak"]


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=1, max_length=128)


class UserRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(pattern=r"^[A-Za-z0-9_.]{3,40}$")
    nama: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=8, max_length=128)
    role: Literal["ADMIN", "PETUGAS"]


class UserUbahRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    nama: str = Field(min_length=3, max_length=80)
    role: Literal["ADMIN", "PETUGAS"]
    aktif: bool
    password: str | None = Field(default=None, min_length=8, max_length=128)


class KategoriRequest(_Ketat):
    kode: str = Field(pattern=r"^[A-Z_]{3,30}$")
    instansi: str = Field(min_length=3, max_length=100)


class KategoriUbahRequest(_Ketat):
    instansi: str = Field(min_length=3, max_length=100)
