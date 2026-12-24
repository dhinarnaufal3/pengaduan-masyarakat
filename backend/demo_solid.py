"""Demonstrasi SOLID tanpa server: python -m backend.demo_solid"""
from backend.ai_evaluator.evaluators import (
    FallbackEvaluator,
    MockAIEvaluator,
    StrictMockAIEvaluator,
)
from backend.ai_evaluator.service import EvaluationService
from backend.business_logic.laporan import CsvExporter, JsonExporter
from backend.retry_fallback.retry import JsonLogger, RetryFallback


def main() -> None:
    contoh = ("Jalan rusak",
              "Jalan berlubang di depan sekolah sejak minggu lalu, motor sering jatuh.",
              "Jl. Merdeka 10", [])
    retry = RetryFallback(JsonLogger())
    print("== DIP + LSP + OCP: evaluator diganti, service tidak berubah ==")
    for evaluator in (MockAIEvaluator(), StrictMockAIEvaluator(), FallbackEvaluator()):
        hasil, sumber, _ = EvaluationService(evaluator, FallbackEvaluator(), retry).nilai(*contoh)
        print(f"{sumber:14} -> {hasil.model_dump()}")
    print("\n== SRP + ISP + polymorphism: pengekspor hanya mengekspor ==")
    for pengekspor in (CsvExporter(), JsonExporter()):
        print(f"{type(pengekspor).__name__}: {pengekspor.ekspor([{'judul': 'Contoh'}])!r}")


if __name__ == "__main__":
    main()
