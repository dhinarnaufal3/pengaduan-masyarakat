"""Retry dengan exponential backoff, fallback, dan log JSON."""
import json
import random
import threading
import time
from abc import ABC, abstractmethod
from collections import deque
from datetime import datetime, timezone
from pathlib import Path


class LayananError(Exception):
    """Induk kegagalan layanan."""


class KegagalanSementara(LayananError):
    """Boleh dicoba ulang: timeout, HTTP 429 atau 5xx."""


class KegagalanPermanen(LayananError):
    """Percuma dicoba ulang: kunci salah, keluaran tidak sesuai skema."""


class IEventLogger(ABC):
    @abstractmethod
    def catat(self, **data) -> None: ...


class JsonLogger(IEventLogger):
    def __init__(self, path: str | None = None):
        self.terakhir: deque[dict] = deque(maxlen=30)
        self._path = Path(path) if path else None
        if self._path:
            self._path.parent.mkdir(parents=True, exist_ok=True)
        self._kunci = threading.Lock()

    def catat(self, **data) -> None:
        baris = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"), **data}
        with self._kunci:
            self.terakhir.append(baris)
            teks = json.dumps(baris, ensure_ascii=False)
            print(teks, flush=True)  # terbaca di log Railway
            if self._path:
                with self._path.open("a", encoding="utf-8") as berkas:
                    berkas.write(teks + "\n")


class RetryFallback:
    def __init__(self, logger: IEventLogger, max_retry: int = 3, delay_awal: float = 0.5,
                 tidur=time.sleep):
        self._logger, self._max_retry = logger, max_retry
        self._delay_awal, self._tidur = delay_awal, tidur

    def jalankan(self, layanan: str, utama, cadangan):
        """Mengembalikan (hasil, dari_cadangan)."""
        delay = self._delay_awal
        # 1 percobaan awal + maksimal 3 retry
        for percobaan in range(1, self._max_retry + 2):
            try:
                hasil = utama()
                self._log(layanan, percobaan, "sukses")
                return hasil, False
            except KegagalanSementara as e:
                if percobaan > self._max_retry:
                    self._log(layanan, percobaan, "gagal", e)
                    break
                jeda = delay + random.uniform(0, delay * 0.2)
                self._log(layanan, percobaan, "gagal", e, jeda_detik=round(jeda, 2))
                self._tidur(jeda)
                delay *= 2
            except LayananError as e:
                self._log(layanan, percobaan, "gagal", e)
                break
        hasil = cadangan()
        self._log(layanan, percobaan, "fallback_sukses", fallback=True)
        return hasil, True

    def _log(self, layanan, percobaan, status, galat=None, fallback=False, **lain):
        self._logger.catat(layanan=layanan, percobaan=percobaan, status=status,
                           galat=str(galat) if galat else None, fallback=fallback, **lain)
