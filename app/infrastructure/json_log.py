"""Log terstruktur JSON. Juga menjadi audit log (Modul 4 dan 8)."""
import json
import logging
from abc import ABC, abstractmethod
from collections import deque
from datetime import datetime, timezone


class IEventLogger(ABC):
    @abstractmethod
    def catat(self, event: str, **data) -> None: ...


class JsonLogger(IEventLogger):
    """Menulis ke stdout (terbaca di Railway) dan menyimpan 30 kejadian terakhir."""

    def __init__(self):
        self.terakhir: deque[dict] = deque(maxlen=30)
        self._logger = logging.getLogger("pengaduan")
        if not self._logger.handlers:
            self._logger.addHandler(logging.StreamHandler())
            self._logger.setLevel(logging.INFO)

    def catat(self, event: str, **data) -> None:
        baris = {"waktu": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "event": event, **data}
        self.terakhir.append(baris)
        self._logger.info(json.dumps(baris, ensure_ascii=False))
