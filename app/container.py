"""Composition root: satu-satunya tempat objek konkret dirakit."""
from app.ai.adapters import LocalRuleEvaluator, SimulasiEvaluator, VendorAIEvaluator
from app.ai.resilient import ResilientEvaluator
from app.business_logic.arsip import ArsipService
from app.business_logic.services import PengaduanService
from app.business_logic.statistik import LogTracker
from app.config import Settings, samarkan
from app.data_access.database import Database
from app.data_access.repositories import SqliteLaporanRepository
from app.infrastructure.hub import ConnectionHub
from app.infrastructure.json_log import JsonLogger


class Container:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = JsonLogger()
        self.tracker = LogTracker()
        self.hub = ConnectionHub()

        if settings.ai_api_key and settings.ai_api_url:
            asli = VendorAIEvaluator(settings.ai_api_url, settings.ai_api_key, settings.ai_model)
            self.logger.catat("ai_vendor_aktif", key=samarkan(settings.ai_api_key))
        else:
            asli = LocalRuleEvaluator()
        self.simulasi = SimulasiEvaluator(asli)
        evaluator = ResilientEvaluator(
            self.simulasi, LocalRuleEvaluator("fallback"), self.logger,
            delay_awal=settings.retry_delay)

        repo = SqliteLaporanRepository(Database(settings.database_path))
        self.service = PengaduanService(reader=repo, writer=repo, evaluator=evaluator)
        self.arsip = ArsipService(reader=repo, arsip=repo)
        self.foto = repo  # dipakai lewat interface IFotoReader
