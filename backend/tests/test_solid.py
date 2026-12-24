"""Materi 2: bukti lima prinsip SOLID."""
import inspect

import pytest

from backend.ai_evaluator.classifiers import LocalRuleClassifier
from backend.ai_evaluator.interfaces import IKlasifikasi
from backend.ai_evaluator.schemas import HasilAnalisis
from backend.business_logic import service as modul_service
from backend.business_logic.interfaces import IDataExporter, IReportGenerator
from backend.business_logic.laporan import CsvExporter, JsonExporter, ReportGenerator
from backend.tests.conftest import DATA


def test_srp_laporan_dan_ekspor_terpisah():
    assert not hasattr(ReportGenerator, "ekspor") and not hasattr(CsvExporter, "buat")


def test_ocp_ekspor_baru_tanpa_mengubah_yang_lama():
    class TeksExporter(IDataExporter):
        mime, ekstensi = "text/plain", "txt"

        def ekspor(self, baris):
            return "\n".join(b["judul"] for b in baris).encode()

    baris = [{"judul": "A"}]
    for pengekspor in (CsvExporter(), JsonExporter(), TeksExporter()):  # LSP + polymorphism
        assert b"A" in pengekspor.ekspor(baris)


def test_isp_interface_kecil():
    assert IReportGenerator.__abstractmethods__ == {"buat"}
    assert IDataExporter.__abstractmethods__ == {"ekspor"}


@pytest.mark.parametrize("sumber", ["aturan-lokal", "pengganti"])
def test_dip_implementasi_diganti_lewat_constructor(container, sumber):
    class Pengganti(IKlasifikasi):
        def analisis(self, judul, isi):
            return HasilAnalisis(kategori="LAINNYA", prioritas="RENDAH", ringkasan=judul,
                                 keyakinan=1, sumber="pengganti")

    lama = container.service
    pilihan = Pengganti() if sumber == "pengganti" else LocalRuleClassifier()
    service = modul_service.PengaduanService(lama._reader, lama._writer, pilihan, lama._kategori)
    assert service.buat(**DATA).sumber_analisis == sumber


def test_lapisan_bisnis_bebas_framework():
    kode = inspect.getsource(modul_service)
    assert "fastapi" not in kode.replace("FastAPI", "") and "from sqlalchemy" not in kode
