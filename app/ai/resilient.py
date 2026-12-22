"""Retry eksponensial + jitter, lalu fallback (Modul 8).

Kelas ini membungkus evaluator lain dan tetap berbentuk IAIEvaluator,
jadi service tidak perlu diubah.
"""
import random
import time

from app.ai.adapters import AIError
from app.ai.schemas import HasilAnalisis
from app.business_logic.interfaces import IAIEvaluator
from app.infrastructure.json_log import IEventLogger


class ResilientEvaluator(IAIEvaluator):
    def __init__(self, utama: IAIEvaluator, cadangan: IAIEvaluator, logger: IEventLogger,
                 max_retry: int = 3, delay_awal: float = 0.5, tidur=time.sleep):
        self._utama, self._cadangan, self._logger = utama, cadangan, logger
        self._max_retry, self._delay_awal, self._tidur = max_retry, delay_awal, tidur

    def analisis(self, judul: str, isi: str) -> HasilAnalisis:
        delay = self._delay_awal
        # 1 percobaan awal + maksimal 3 retry
        for percobaan in range(1, self._max_retry + 2):
            try:
                hasil = self._utama.analisis(judul, isi)
                self._logger.catat("ai_sukses", percobaan=percobaan)
                return hasil
            except AIError as e:
                if percobaan > self._max_retry:
                    break
                jeda = delay + random.uniform(0, delay * 0.2)
                self._logger.catat("ai_retry", percobaan=percobaan,
                                   jeda_detik=round(jeda, 2), galat=str(e))
                self._tidur(jeda)
                delay *= 2
        self._logger.catat("ai_fallback", alasan="retry_habis")
        return self._cadangan.analisis(judul, isi)
