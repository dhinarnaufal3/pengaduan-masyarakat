"""Rekap memakai Counter, defaultdict, set, dan namedtuple (Modul 1)."""
from abc import ABC, abstractmethod
from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta, timezone

from app.business_logic.entities import Laporan, LogEntry


WITA = timezone(timedelta(hours=8))


def tanggal_wita(waktu: str) -> str:
    """Waktu disimpan dalam UTC, ditampilkan sebagai tanggal WITA."""
    return datetime.fromisoformat(waktu).astimezone(WITA).date().isoformat()


def rekap_laporan(daftar: list[Laporan]) -> dict:
    """Rekap publik: tidak menyertakan nama, kontak, maupun isi laporan."""
    per_status = Counter(l.status for l in daftar)
    per_kategori = Counter(l.kategori for l in daftar)
    terbaru = [
        {"kategori": l.kategori, "prioritas": l.prioritas, "instansi": l.instansi,
         "status": l.status, "tanggal": tanggal_wita(l.dibuat)}
        for l in daftar[:10]
    ]
    return {
        "total": len(daftar),
        "per_status": dict(per_status),
        "per_kategori": dict(per_kategori.most_common()),
        "terbaru": terbaru,
    }


class ILogTracker(ABC):
    @abstractmethod
    def catat(self, entry: LogEntry) -> None: ...

    @abstractmethod
    def ringkasan(self) -> dict: ...


class LogTracker(ILogTracker):
    """Satu tanggung jawab: mencatat dan merangkum log akses di memori."""

    def __init__(self, maksimal: int = 500):
        self._log: deque[LogEntry] = deque(maxlen=maksimal)

    def catat(self, entry: LogEntry) -> None:
        self._log.append(entry)

    def ringkasan(self) -> dict:
        frekuensi: Counter = Counter()
        endpoint: defaultdict[int, set[str]] = defaultdict(set)
        ip_unik: set[str] = set()
        for e in self._log:
            frekuensi[e.status_code] += 1
            endpoint[e.status_code].add(e.endpoint)
            ip_unik.add(e.ip_address)
        return {
            "total_request": len(self._log),
            "frekuensi_status": {str(k): v for k, v in sorted(frekuensi.items())},
            "endpoint_per_status": {str(k): sorted(v) for k, v in sorted(endpoint.items())},
            "pengunjung_unik": len(ip_unik),
        }
