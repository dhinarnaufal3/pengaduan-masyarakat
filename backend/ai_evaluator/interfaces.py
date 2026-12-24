"""Kontrak AI. Service tidak bergantung pada vendor mana pun."""
from abc import ABC, abstractmethod

from backend.ai_evaluator.schemas import GradingSummary, HasilAnalisis


class IAIEvaluator(ABC):
    nama: str = "evaluator"

    @abstractmethod
    def evaluate(self, judul: str, isi: str, lokasi: str,
                 pembanding: list[str]) -> GradingSummary:
        """Menilai laporan. Melempar LayananError bila gagal."""


class IKlasifikasi(ABC):
    @abstractmethod
    def analisis(self, judul: str, isi: str) -> HasilAnalisis:
        """Menentukan kategori dan prioritas. Melempar LayananError bila gagal."""
