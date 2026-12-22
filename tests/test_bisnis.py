"""Uji lapisan bisnis, database, dan AI tanpa server."""
import pytest

from app.ai.adapters import AIParsingFailedError, LocalRuleEvaluator, SimulasiEvaluator, validasi_json
from app.ai.resilient import ResilientEvaluator
from app.business_logic.entities import LogEntry
from app.business_logic.exceptions import (
    LaporanDuplikat, LaporanTidakDitemukan, LaporanTidakValid, TransisiStatusTidakSah,
)
from app.business_logic.services import PengaduanService
from app.business_logic.statistik import LogTracker, rekap_laporan
from app.config import samarkan
from app.data_access.database import Database
from app.data_access.repositories import SqliteLaporanRepository
from app.infrastructure.json_log import JsonLogger

DATA = dict(nama="Budi", kontak="081234567890", judul="Jalan rusak parah",
            isi="Jalan berlubang besar di depan sekolah dan sangat berbahaya",
            lokasi="Jl. Merdeka 1")


def rakit(tmp_path, mode="normal", jeda=None):
    repo = SqliteLaporanRepository(Database(str(tmp_path / "uji.db")))
    simulasi = SimulasiEvaluator(LocalRuleEvaluator())
    simulasi.atur(mode)
    logger = JsonLogger()
    catatan_jeda = [] if jeda is None else jeda
    evaluator = ResilientEvaluator(simulasi, LocalRuleEvaluator("fallback"), logger,
                                   tidur=catatan_jeda.append)
    return PengaduanService(repo, repo, evaluator), logger


def test_buat_dan_lacak(tmp_path):
    service, _ = rakit(tmp_path)
    laporan = service.buat(**DATA)
    hasil, riwayat = service.lacak(laporan.kode.lower())
    assert hasil.kategori == "INFRASTRUKTUR"
    assert hasil.status == "DITERIMA" and len(riwayat) == 1


@pytest.mark.parametrize("ubah", [{"judul": "abc"}, {"isi": "pendek"}])
def test_aturan_panjang(tmp_path, ubah):
    service, _ = rakit(tmp_path)
    with pytest.raises(LaporanTidakValid):
        service.buat(**{**DATA, **ubah})


def test_duplikat_ditolak(tmp_path):
    service, _ = rakit(tmp_path)
    service.buat(**DATA)
    with pytest.raises(LaporanDuplikat):
        service.buat(**DATA)


def test_alur_status(tmp_path):
    service, _ = rakit(tmp_path)
    kode = service.buat(**DATA).kode
    with pytest.raises(TransisiStatusTidakSah):
        service.ubah_status(kode, "SELESAI", "lompat")
    service.ubah_status(kode, "DIPROSES", "dikerjakan")
    assert service.ubah_status(kode, "SELESAI", "beres").status == "SELESAI"
    assert len(service.lacak(kode)[1]) == 3


def test_kode_tidak_ada(tmp_path):
    service, _ = rakit(tmp_path)
    with pytest.raises(LaporanTidakDitemukan):
        service.lacak("LPR-TIDAKADA")


def test_retry_lalu_berhasil(tmp_path):
    jeda = []
    service, _ = rakit(tmp_path, "tidak_stabil", jeda)
    assert service.buat(**DATA).sumber_analisis == "aturan-lokal"
    assert len(jeda) == 2 and jeda[1] > jeda[0]


@pytest.mark.parametrize("mode", ["mati", "json_rusak"])
def test_fallback_setelah_tiga_retry(tmp_path, mode):
    jeda = []
    service, logger = rakit(tmp_path, mode, jeda)
    assert service.buat(**DATA).sumber_analisis == "fallback"
    assert len(jeda) == 3
    assert logger.terakhir[-1]["event"] == "ai_fallback"


@pytest.mark.parametrize("mentah", [
    "bukan json", "[]",
    '{"kategori":"ASAL","prioritas":"TINGGI","instansi":"Dinas","ringkasan":"x","keyakinan":0.5}',
    '{"kategori":"LAINNYA","prioritas":"TINGGI","instansi":"Dinas","ringkasan":"x","keyakinan":9}',
])
def test_keluaran_ai_tidak_valid(mentah):
    with pytest.raises(AIParsingFailedError):
        validasi_json(mentah, "uji")


def test_rekap_tanpa_data_pribadi(tmp_path):
    service, _ = rakit(tmp_path)
    service.buat(**DATA)
    teks = str(rekap_laporan(service.daftar()))
    assert "Budi" not in teks and "081234567890" not in teks


def test_log_tracker():
    t = LogTracker()
    for ip, status in [("a", 200), ("a", 200), ("b", 404)]:
        t.catat(LogEntry(ip, "/x", status))
    r = t.ringkasan()
    assert r["frekuensi_status"] == {"200": 2, "404": 1} and r["pengunjung_unik"] == 2


def test_log_entry_inmutabel():
    with pytest.raises(AttributeError):
        LogEntry("a", "/", 200).status_code = 500


def test_samarkan():
    assert samarkan("rahasia123") == "ra******23"
