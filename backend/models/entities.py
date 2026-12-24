"""Tipe data inti. namedtuple bersifat immutable."""
from collections import namedtuple

Laporan = namedtuple("Laporan", [
    "kode", "nama", "kontak", "judul", "isi", "lokasi",
    "kategori", "prioritas", "instansi", "ringkasan", "sumber_analisis",
    "status", "dibuat", "diubah",
])
Foto = namedtuple("Foto", ["mime", "data"])
Riwayat = namedtuple("Riwayat", ["status", "catatan", "waktu"])
Pengguna = namedtuple("Pengguna", ["id", "username", "nama", "password_hash", "role", "aktif"])
Kategori = namedtuple("Kategori", ["id", "kode", "instansi"])
Evaluasi = namedtuple("Evaluasi", [
    "kode", "grade", "similarity_score", "notes", "sumber", "dari_cadangan", "waktu",
])

ADMIN, PETUGAS = "ADMIN", "PETUGAS"
STATUS_AKHIR = ("SELESAI", "DITOLAK")
TRANSISI = {
    "DITERIMA": {"DIPROSES", "DITOLAK"},
    "DIPROSES": {"SELESAI", "DITOLAK"},
    "SELESAI": set(),
    "DITOLAK": set(),
}
KATEGORI_BAWAAN = {
    "INFRASTRUKTUR": "Dinas Pekerjaan Umum",
    "KEBERSIHAN": "Dinas Lingkungan Hidup",
    "KEAMANAN": "Satuan Polisi Pamong Praja",
    "PELAYANAN": "Bagian Pelayanan Publik",
    "LAINNYA": "Sekretariat Pengaduan",
}
