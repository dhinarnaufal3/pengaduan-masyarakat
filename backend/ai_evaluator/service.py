"""Service evaluasi: bergantung pada IAIEvaluator, bukan vendor (DIP)."""
from pydantic import ValidationError

from backend.ai_evaluator.interfaces import IAIEvaluator
from backend.ai_evaluator.schemas import GradingSummary
from backend.retry_fallback.retry import KegagalanPermanen, RetryFallback


class EvaluationService:
    def __init__(self, utama: IAIEvaluator, cadangan: IAIEvaluator, retry: RetryFallback):
        self._utama, self._cadangan, self._retry = utama, cadangan, retry

    def nilai(self, judul: str, isi: str, lokasi: str, pembanding: list[str]):
        """Mengembalikan (GradingSummary, nama_sumber, dari_cadangan)."""
        data = (judul, isi, lokasi, pembanding)
        hasil, cadangan = self._retry.jalankan(
            "ai_evaluator",
            lambda: self._validasi(self._utama.evaluate(*data)),
            lambda: self._validasi(self._cadangan.evaluate(*data)))
        return hasil, (self._cadangan if cadangan else self._utama).nama, cadangan

    @staticmethod
    def _validasi(hasil) -> GradingSummary:
        """Hasil divalidasi ulang, evaluator tidak dipercaya begitu saja."""
        try:
            data = hasil.model_dump() if isinstance(hasil, GradingSummary) else hasil
            return GradingSummary.model_validate(data)
        except ValidationError as e:
            raise KegagalanPermanen("Keluaran evaluator tidak sesuai skema") from e
