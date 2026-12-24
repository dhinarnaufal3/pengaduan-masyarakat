"""Materi 7 dan 8: GradingSummary, evaluator, retry, dan fallback."""
import json

import pytest
from pydantic import ValidationError

from backend.ai_evaluator.classifiers import validasi_json
from backend.ai_evaluator.evaluators import (
    FallbackEvaluator,
    MockAIEvaluator,
    StrictMockAIEvaluator,
)
from backend.ai_evaluator.interfaces import IAIEvaluator
from backend.ai_evaluator.schemas import GradingSummary
from backend.ai_evaluator.service import EvaluationService
from backend.retry_fallback.retry import (
    JsonLogger,
    KegagalanPermanen,
    KegagalanSementara,
    RetryFallback,
)
from backend.tests.conftest import DATA

ARGUMEN = ("Jalan rusak", "Jalan berlubang sejak minggu lalu " * 3, "Jl. Merdeka 10", [])


def rakit(tmp_path, jeda):
    logger = JsonLogger(str(tmp_path / "layanan.jsonl"))
    return RetryFallback(logger, delay_awal=1.0, tidur=jeda.append), logger


def gagal_sebanyak(n, jenis=KegagalanSementara):
    sisa = [n]

    def panggil():
        if sisa[0]:
            sisa[0] -= 1
            raise jenis("gangguan")
        return "ok"

    return panggil


@pytest.mark.parametrize("gagal,jumlah_jeda,cadangan", [
    (0, 0, False),  # 1. berhasil pada percobaan pertama
    (2, 2, False),  # 2. gagal sementara lalu berhasil
    (99, 3, True),  # 3 dan 4. retry habis, fallback memberi hasil
])
def test_empat_skenario(tmp_path, gagal, jumlah_jeda, cadangan):
    jeda = []
    retry, logger = rakit(tmp_path, jeda)
    hasil, dari_cadangan = retry.jalankan("uji", gagal_sebanyak(gagal), lambda: "cadangan")
    assert (hasil, dari_cadangan) == ("cadangan" if cadangan else "ok", cadangan)
    assert len(jeda) == jumlah_jeda
    for i, d in enumerate(jeda):  # 1, 2, 4 detik ditambah jitter maksimal 20%
        assert 2**i <= d <= 2**i * 1.2
    baris = [json.loads(x) for x in (tmp_path / "layanan.jsonl").read_text().splitlines()]
    assert {"timestamp", "layanan", "percobaan", "status", "galat", "fallback"} <= set(baris[-1])
    assert baris[-1]["fallback"] is cadangan


def test_galat_permanen_tidak_diulang(tmp_path):
    jeda = []
    retry, _ = rakit(tmp_path, jeda)
    assert retry.jalankan("uji", gagal_sebanyak(1, KegagalanPermanen), lambda: "c") == ("c", True)
    assert jeda == []


@pytest.mark.parametrize("evaluator", [MockAIEvaluator(), StrictMockAIEvaluator(),
                                       FallbackEvaluator()])
def test_semua_evaluator_bisa_saling_ganti(tmp_path, evaluator):
    retry, _ = rakit(tmp_path, [])
    service = EvaluationService(evaluator, FallbackEvaluator(), retry)
    hasil, sumber, cadangan = service.nilai(*ARGUMEN)
    assert isinstance(hasil, GradingSummary) and sumber == evaluator.nama and not cadangan


@pytest.mark.parametrize("ubah", [{"grade": "Z"}, {"similarity_score": 1.5}, {"notes": 5}])
def test_skema_menolak_output_tidak_valid(ubah):
    with pytest.raises(ValidationError):
        GradingSummary(**{"grade": "A", "similarity_score": 0.5, "notes": "x", **ubah})


def test_output_evaluator_tidak_valid_diganti_fallback(tmp_path):
    class Ngawur(IAIEvaluator):
        def evaluate(self, *args):
            return {"grade": "Z"}

    retry, _ = rakit(tmp_path, [])
    service = EvaluationService(Ngawur(), FallbackEvaluator(), retry)
    hasil, sumber, cadangan = service.nilai(*ARGUMEN)
    assert cadangan and sumber == "fallback" and hasil.notes.startswith("[FALLBACK]")


@pytest.mark.parametrize("mentah", [
    "bukan json", "[]",
    '{"kategori":"ASAL","prioritas":"TINGGI","ringkasan":"x","keyakinan":0.5}',
])
def test_klasifikasi_tidak_valid(mentah):
    with pytest.raises(KegagalanPermanen):
        validasi_json(mentah, "uji")


@pytest.mark.parametrize("mode,sumber", [
    ("tidak_stabil", "aturan-lokal"), ("mati", "fallback"), ("json_rusak", "fallback")])
def test_aplikasi_tetap_jalan_saat_ai_gangguan(admin, client, mode, sumber):
    assert admin.post("/api/admin/simulasi-ai", json={"mode": mode}).status_code == 200
    r = client.post("/api/laporan", json=DATA)
    assert r.status_code == 201 and r.json()["sumber_analisis"] == sumber
