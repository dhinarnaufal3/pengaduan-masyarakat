"""Tipe data inti. namedtuple bersifat inmutabel (Modul 1)."""
from collections import namedtuple

# Satu baris log akses
LogEntry = namedtuple("LogEntry", ["ip_address", "endpoint", "status_code"])

# Satu laporan yang tersimpan
Laporan = namedtuple("Laporan", [
    "kode", "nama", "kontak", "judul", "isi", "lokasi",
    "kategori", "prioritas", "instansi", "ringkasan", "sumber_analisis",
    "status", "dibuat", "diubah",
])

# Foto bukti, hanya untuk petugas
Foto = namedtuple("Foto", ["mime", "data"])

# Satu catatan perubahan status
Riwayat = namedtuple("Riwayat", ["status", "catatan", "waktu"])

# Hanya laporan yang sudah berakhir boleh diarsipkan
STATUS_AKHIR = ("SELESAI", "DITOLAK")

# Status dan perpindahan yang diizinkan
TRANSISI = {
    "DITERIMA": {"DIPROSES", "DITOLAK"},
    "DIPROSES": {"SELESAI", "DITOLAK"},
    "SELESAI": set(),
    "DITOLAK": set(),
}
