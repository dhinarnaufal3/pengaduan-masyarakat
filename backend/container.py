"""Composition root: satu-satunya tempat objek konkret dirakit."""
import os

from backend.ai_evaluator.classifiers import (
    LocalRuleClassifier,
    ResilientClassifier,
    VendorAIClassifier,
)
from backend.ai_evaluator.evaluators import EVALUATOR, FallbackEvaluator
from backend.ai_evaluator.service import EvaluationService
from backend.ai_evaluator.simulasi import EvaluatorSimulasi, Gangguan, KlasifikasiSimulasi
from backend.audit_log.sinks import AuditService, JsonFileSink
from backend.audit_log.tracker import MemoryLogTracker
from backend.business_logic.arsip import ArsipService
from backend.business_logic.auth import AuthService, ScryptHasher
from backend.business_logic.kategori import KategoriService
from backend.business_logic.laporan import ReportGenerator
from backend.business_logic.service import PengaduanService, sekarang
from backend.config import Settings
from backend.data_access.database import Database
from backend.data_access.repository import (
    AuditRepository,
    EvaluasiRepository,
    KategoriRepository,
    LaporanRepository,
    UserRepository,
)
from backend.models.entities import Evaluasi
from backend.presentation.notifier import HttpNotifier, NullNotifier
from backend.retry_fallback.retry import JsonLogger, RetryFallback


class Container:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.db = Database(settings.database_url)
        self.logger = JsonLogger(os.path.join(settings.log_dir, "layanan.jsonl"))
        retry = RetryFallback(self.logger, delay_awal=settings.retry_delay)

        laporan = LaporanRepository(self.db)
        kategori = KategoriRepository(self.db)
        user = UserRepository(self.db)
        self.evaluasi = EvaluasiRepository(self.db)
        self.audit_repo = AuditRepository(self.db)

        self.tracker = MemoryLogTracker()
        self.audit = AuditService(self.tracker, [
            self.audit_repo, JsonFileSink(os.path.join(settings.log_dir, "audit.jsonl"))])

        self.gangguan = Gangguan()
        asli = (VendorAIClassifier(settings.ai_api_url, settings.ai_api_key, settings.ai_model)
                if settings.ai_api_key and settings.ai_api_url else LocalRuleClassifier())
        klasifikasi = ResilientClassifier(
            KlasifikasiSimulasi(asli, self.gangguan), LocalRuleClassifier("fallback"), retry)
        evaluator = EVALUATOR.get(settings.ai_evaluator, EVALUATOR["mock"])()
        self.penilai = EvaluationService(
            EvaluatorSimulasi(evaluator, self.gangguan), FallbackEvaluator(), retry)

        self.service = PengaduanService(laporan, laporan, klasifikasi, kategori)
        self.arsip = ArsipService(laporan, laporan)
        self.foto = laporan  # dipakai lewat interface IFotoReader
        self.kategori = KategoriService(kategori)
        self.auth = AuthService(user, user, ScryptHasher())
        self.report = ReportGenerator()
        self.notifier = (HttpNotifier(settings.notify_url, settings.internal_key)
                         if settings.notify_url else NullNotifier())

    def rekap(self) -> dict:
        return self.report.buat(self.service.daftar())

    def nilai_laporan(self, kode: str) -> Evaluasi:
        laporan = self.service.cari(kode)
        lain = [x.isi for x in self.service.daftar() if x.kode != laporan.kode]
        hasil, sumber, cadangan = self.penilai.nilai(
            laporan.judul, laporan.isi, laporan.lokasi, lain)
        evaluasi = Evaluasi(laporan.kode, hasil.grade, hasil.similarity_score, hasil.notes,
                            sumber, cadangan, sekarang())
        self.evaluasi.tambah(evaluasi)
        return evaluasi
