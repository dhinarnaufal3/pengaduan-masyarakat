"""Keluaran AI wajib lolos skema Pydantic."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class GradingSummary(BaseModel):
    """Penilaian kelengkapan laporan."""

    model_config = ConfigDict(extra="forbid")

    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(ge=0.0, le=1.0)
    notes: str = Field(min_length=1, max_length=500)


class HasilAnalisis(BaseModel):
    """Klasifikasi laporan saat pertama dikirim."""

    model_config = ConfigDict(extra="forbid")

    kategori: Literal["INFRASTRUKTUR", "KEBERSIHAN", "KEAMANAN", "PELAYANAN", "LAINNYA"]
    prioritas: Literal["RENDAH", "SEDANG", "TINGGI"]
    ringkasan: str = Field(min_length=1, max_length=200)
    keyakinan: float = Field(ge=0.0, le=1.0)
    sumber: str = "ai"
