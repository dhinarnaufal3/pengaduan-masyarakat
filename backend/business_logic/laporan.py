"""Rekap (ReportGenerator) dan ekspor data (IDataExporter)."""
import csv
import io
import json
from collections import Counter
from datetime import datetime, timedelta, timezone

from backend.business_logic.interfaces import IDataExporter, IReportGenerator
from backend.models.entities import Laporan

WITA = timezone(timedelta(hours=8))


def tanggal_wita(waktu: str) -> str:
    return datetime.fromisoformat(waktu).astimezone(WITA).date().isoformat()


class ReportGenerator(IReportGenerator):
    """Rekap publik: tanpa nama, kontak, maupun isi laporan."""

    def buat(self, daftar: list[Laporan]) -> dict:
        return {
            "total": len(daftar),
            "per_status": dict(Counter(x.status for x in daftar)),
            "per_kategori": dict(Counter(x.kategori for x in daftar).most_common()),
            "per_prioritas": dict(Counter(x.prioritas for x in daftar)),
            "terbaru": [
                {"kategori": x.kategori, "prioritas": x.prioritas, "instansi": x.instansi,
                 "status": x.status, "tanggal": tanggal_wita(x.dibuat)}
                for x in daftar[:10]
            ],
        }


def _aman(nilai):
    """Mencegah teks warga dijalankan sebagai rumus saat CSV dibuka di Excel."""
    teks = str(nilai)
    return "'" + teks if teks.startswith(("=", "+", "-", "@", "\t", "\r")) else teks


class CsvExporter(IDataExporter):
    mime, ekstensi = "text/csv; charset=utf-8", "csv"

    def ekspor(self, baris):
        keluar = io.StringIO()
        if baris:
            tulis = csv.DictWriter(keluar, fieldnames=list(baris[0]))
            tulis.writeheader()
            tulis.writerows({k: _aman(v) for k, v in b.items()} for b in baris)
        return keluar.getvalue().encode("utf-8-sig")


class JsonExporter(IDataExporter):
    mime, ekstensi = "application/json", "json"

    def ekspor(self, baris):
        return json.dumps(baris, ensure_ascii=False, indent=2).encode()


EKSPOR: dict[str, IDataExporter] = {"csv": CsvExporter(), "json": JsonExporter()}
