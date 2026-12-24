"""Implementasi IAIEvaluator (simulasi, tanpa internet)."""
from backend.ai_evaluator.interfaces import IAIEvaluator
from backend.ai_evaluator.schemas import GradingSummary
from backend.ai_evaluator.teks import himpunan_kata, kemiripan

KATA_WAKTU = {"hari", "minggu", "bulan", "sejak", "kemarin", "tadi", "pagi", "malam", "jam"}


class MockAIEvaluator(IAIEvaluator):
    """Menilai kelengkapan: panjang cerita, keterangan waktu, dan detail lokasi."""

    nama = "mock-ai"
    ambang = {"A": 3, "B": 2, "C": 1}
    panjang_minimal = 80

    def evaluate(self, judul, isi, lokasi, pembanding):
        kriteria = {
            "cerita rinci": len(isi) >= self.panjang_minimal,
            "keterangan waktu": bool(himpunan_kata(isi) & KATA_WAKTU),
            "lokasi spesifik": len(lokasi) >= 15 or any(c.isdigit() for c in lokasi),
        }
        poin = sum(kriteria.values())
        grade = next((g for g, batas in self.ambang.items() if poin >= batas), "D")
        kurang = [nama for nama, ada in kriteria.items() if not ada]
        notes = f"Belum ada: {', '.join(kurang)}." if kurang else "Laporan lengkap."
        skor = max((kemiripan(isi, lain) for lain in pembanding), default=0.0)
        return GradingSummary(grade=grade, similarity_score=round(skor, 3), notes=notes)


class StrictMockAIEvaluator(MockAIEvaluator):
    """Perluasan tanpa mengubah service: standar cerita rinci lebih tinggi."""

    nama = "mock-ai-ketat"
    ambang = {"A": 3, "B": 3, "C": 2}
    panjang_minimal = 150


class FallbackEvaluator(IAIEvaluator):
    """Cadangan paling sederhana bila layanan utama gagal."""

    nama = "fallback"

    def evaluate(self, judul, isi, lokasi, pembanding):
        grade = "B" if len(isi) >= 100 else "C"
        skor = max((kemiripan(isi, lain) for lain in pembanding), default=0.0)
        return GradingSummary(grade=grade, similarity_score=round(skor, 3),
                              notes="[FALLBACK] Dinilai layanan cadangan, mohon periksa manual.")


EVALUATOR = {"mock": MockAIEvaluator, "ketat": StrictMockAIEvaluator}
