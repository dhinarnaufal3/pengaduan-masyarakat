"""Materi 1: struktur data, interface, dan penyimpanan permanen."""
import json
from pathlib import Path

import pytest

from backend.audit_log.entry import LogEntry
from backend.audit_log.tracker import ILogTracker, MemoryLogTracker
from backend.tests.conftest import DATA


def test_log_entry_immutable():
    entri = LogEntry("1.1.1.1", "/x", 200)
    assert entri._fields == ("ip_address", "endpoint", "status_code")
    with pytest.raises(AttributeError):
        entri.status_code = 500


def test_interface_tidak_bisa_dibuat_langsung():
    with pytest.raises(TypeError):
        ILogTracker()


def test_memory_log_tracker():
    t = MemoryLogTracker()
    for ip, url, status in [("a", "/x", 200), ("a", "/x", 200), ("b", "/y", 404), ("c", "/z", 500)]:
        t.record_log(LogEntry(ip, url, status))
    assert t.total() == 4 and t.unique_ip_count() == 3
    assert t.get_frequency_by_status() == {200: 2, 404: 1, 500: 1}
    assert t.endpoints_by_status()[200] == ["/x", "/x"]
    assert len(t.history()) == 4
    with pytest.raises(TypeError):
        t.record_log(LogEntry("a", "/x", "200"))


def test_tersimpan_ke_database_dan_json(client, admin, settings):
    kode = client.post("/api/laporan", json=DATA).json()["kode"]
    client.get("/api/laporan/LPR-SALAH")
    client.get(f"/api/laporan/{kode}")
    data = admin.get("/api/admin/audit").json()
    assert {"200", "201", "404"} <= set(data["ringkasan"]["frekuensi_status"])
    assert data["ringkasan"]["ip_unik"] == 1

    isi = (Path(settings.log_dir) / "audit.jsonl").read_text()
    baris = [json.loads(x) for x in isi.splitlines()]
    assert any(b["status_code"] == 201 for b in baris)
    # Kode tiket, password, dan data pribadi tidak boleh ada di log
    for rahasia in (kode, "sandi-uji", DATA["kontak"]):
        assert rahasia not in isi


def test_request_internal_tidak_dicatat(client, container):
    client.get("/api/statistik", headers={"X-Internal-Key": "kunci-uji"})
    assert container.tracker.total() == 0
