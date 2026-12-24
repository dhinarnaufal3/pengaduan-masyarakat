"""Tujuan penyimpanan audit log. Tujuan baru cukup membuat kelas baru (OCP)."""
import json
import logging
import threading
from abc import ABC, abstractmethod
from pathlib import Path


class IAuditSink(ABC):
    @abstractmethod
    def simpan(self, baris: dict) -> None:
        """Menyimpan satu catatan: waktu, ip_address, method, endpoint, status_code, user_id."""


class JsonFileSink(IAuditSink):
    """Satu objek JSON per baris (format JSON Lines)."""

    def __init__(self, path: str):
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._kunci = threading.Lock()

    def simpan(self, baris: dict) -> None:
        with self._kunci, self._path.open("a", encoding="utf-8") as berkas:
            berkas.write(json.dumps(baris, ensure_ascii=False, default=str) + "\n")


class AuditService:
    """Meneruskan setiap request ke memori dan ke semua penyimpanan permanen."""

    def __init__(self, tracker, sinks: list[IAuditSink]):
        self.tracker = tracker
        self._sinks = sinks

    def catat(self, entry, *, waktu, method: str, user_id: int | None = None) -> None:
        self.tracker.record_log(entry)
        baris = {"waktu": waktu, "method": method, **entry._asdict(), "user_id": user_id}
        for sink in self._sinks:
            try:
                sink.simpan(baris)
            except Exception:  # gagal mencatat tidak boleh mematikan aplikasi
                logging.getLogger("pengaduan").exception("audit sink gagal")
