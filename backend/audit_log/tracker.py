"""Pencatatan di memori memakai Counter, defaultdict, dan set."""
from abc import ABC, abstractmethod
from collections import Counter, defaultdict, deque

from backend.audit_log.entry import LogEntry


class ILogTracker(ABC):
    @abstractmethod
    def record_log(self, entry: LogEntry) -> None: ...

    @abstractmethod
    def get_frequency_by_status(self) -> dict[int, int]: ...


class MemoryLogTracker(ILogTracker):
    def __init__(self, maksimal: int = 500):
        self._frekuensi: Counter[int] = Counter()
        self._endpoint: defaultdict[int, list[str]] = defaultdict(list)
        self._ip_unik: set[str] = set()
        self._riwayat: deque[LogEntry] = deque(maxlen=maksimal)  # dibatasi agar memori aman
        self._maksimal = maksimal

    def record_log(self, entry: LogEntry) -> None:
        if not isinstance(entry.status_code, int):
            raise TypeError("status_code harus integer")
        self._frekuensi[entry.status_code] += 1
        daftar = self._endpoint[entry.status_code]
        daftar.append(entry.endpoint)
        del daftar[:-self._maksimal]
        self._ip_unik.add(entry.ip_address)
        self._riwayat.append(entry)

    def get_frequency_by_status(self) -> dict[int, int]:
        return dict(sorted(self._frekuensi.items()))

    def total(self) -> int:
        return sum(self._frekuensi.values())

    def endpoints_by_status(self) -> dict[int, list[str]]:
        return {k: list(v) for k, v in sorted(self._endpoint.items())}

    def unique_ip_count(self) -> int:
        return len(self._ip_unik)

    def history(self) -> list[LogEntry]:
        return list(self._riwayat)

    def ringkasan(self) -> dict:
        return {
            "total_request": self.total(),
            "frekuensi_status": {str(k): v for k, v in self.get_frequency_by_status().items()},
            "endpoint_per_status": {
                str(k): sorted(set(v)) for k, v in self.endpoints_by_status().items()},
            "pengunjung_unik": self.unique_ip_count(),
        }
