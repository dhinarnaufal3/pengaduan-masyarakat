# Dokumentasi API — SuaraWarga

Swagger UI: `/docs` (lokal: http://localhost:3000/docs). Skema mentah: `/openapi.json`.

Login memakai cookie `sesi`. Login dulu lewat `POST /api/auth/login`, lalu endpoint lain bisa dicoba di Swagger pada browser yang sama.

| Method | Endpoint | Akses | Fungsi |
|---|---|---|---|
| POST | `/api/laporan` | Publik | Menambah laporan (201) |
| GET | `/api/laporan/{kode}` | Publik | Melacak laporan |
| GET | `/api/statistik` | Publik | Rekap publik |
| GET | `/api/monitoring` | Publik | Ringkasan log, mode AI, log layanan |
| POST | `/api/auth/login` | Publik | Login, memberi cookie sesi |
| POST | `/api/auth/logout` | Login | Logout |
| GET | `/api/auth/me` | Login | Profil yang login |
| GET | `/api/admin/laporan` | Petugas | Daftar laporan |
| GET | `/api/admin/laporan/{kode}` | Petugas | Detail, riwayat, penilaian |
| PUT | `/api/admin/laporan/{kode}` | Petugas | Memperbarui data laporan |
| PATCH | `/api/admin/laporan/{kode}` | Petugas | Mengubah status |
| DELETE | `/api/admin/laporan/{kode}` | Admin | Menghapus laporan |
| PATCH | `/api/admin/laporan/{kode}/arsip` | Petugas | Arsipkan atau pulihkan |
| GET | `/api/admin/laporan/{kode}/foto` | Petugas | Foto bukti |
| POST | `/api/admin/laporan/{kode}/evaluasi` | Petugas | Penilaian AI (GradingSummary) |
| GET | `/api/admin/ekspor` | Petugas | Ekspor CSV/JSON |
| GET | `/api/admin/kategori` | Petugas | Daftar kategori |
| POST | `/api/admin/kategori` | Admin | Menambah kategori |
| PUT | `/api/admin/kategori/{id_}` | Admin | Memperbarui kategori |
| DELETE | `/api/admin/kategori/{id_}` | Admin | Menghapus kategori |
| GET | `/api/admin/users` | Admin | Daftar akun |
| GET | `/api/admin/users/{id_}` | Admin | Detail akun |
| POST | `/api/admin/users` | Admin | Menambah akun |
| PUT | `/api/admin/users/{id_}` | Admin | Memperbarui akun |
| DELETE | `/api/admin/users/{id_}` | Admin | Menghapus akun |
| GET | `/api/admin/audit` | Admin | Audit log dan ringkasan |
| POST | `/api/admin/simulasi-ai` | Admin | Simulasi gangguan AI |

## Skema request

### ArsipRequest

| Field | Aturan | Wajib |
|---|---|---|
| diarsipkan | boolean | ya |

### KategoriRequest

| Field | Aturan | Wajib |
|---|---|---|
| kode | string, pattern: ^[A-Z_]{3,30}$ | ya |
| instansi | string, minLength: 3, maxLength: 100 | ya |

### KategoriUbahRequest

| Field | Aturan | Wajib |
|---|---|---|
| instansi | string, minLength: 3, maxLength: 100 | ya |

### LaporanRequest

| Field | Aturan | Wajib |
|---|---|---|
| nama | string, minLength: 3, maxLength: 80 | ya |
| kontak | string, pattern: ^08\d{8,11}$ | ya |
| judul | string, minLength: 5, maxLength: 120 | ya |
| isi | string, minLength: 20, maxLength: 2000 | ya |
| lokasi | string, minLength: 5, maxLength: 150 | ya |
| foto | string, maxLength: 2900000 | tidak |

### LaporanUbahRequest

| Field | Aturan | Wajib |
|---|---|---|
| judul | string, minLength: 5, maxLength: 120 | ya |
| isi | string, minLength: 20, maxLength: 2000 | ya |
| lokasi | string, minLength: 5, maxLength: 150 | ya |
| kategori | string, minLength: 3, maxLength: 30 | ya |
| prioritas | string, enum: ['RENDAH', 'SEDANG', 'TINGGI'] | ya |

### LoginRequest

| Field | Aturan | Wajib |
|---|---|---|
| username | string, minLength: 3, maxLength: 40 | ya |
| password | string, minLength: 1, maxLength: 128 | ya |

### SimulasiRequest

| Field | Aturan | Wajib |
|---|---|---|
| mode | string, enum: ['normal', 'tidak_stabil', 'mati', 'json_rusak'] | ya |

### StatusRequest

| Field | Aturan | Wajib |
|---|---|---|
| status | string, enum: ['DIPROSES', 'SELESAI', 'DITOLAK'] | ya |
| catatan | string, minLength: 3, maxLength: 300 | ya |

### UserRequest

| Field | Aturan | Wajib |
|---|---|---|
| username | string, pattern: ^[A-Za-z0-9_.]{3,40}$ | ya |
| nama | string, minLength: 3, maxLength: 80 | ya |
| password | string, minLength: 8, maxLength: 128 | ya |
| role | string, enum: ['ADMIN', 'PETUGAS'] | ya |

### UserUbahRequest

| Field | Aturan | Wajib |
|---|---|---|
| nama | string, minLength: 3, maxLength: 80 | ya |
| role | string, enum: ['ADMIN', 'PETUGAS'] | ya |
| aktif | boolean | ya |
| password | string, minLength: 8, maxLength: 128 | tidak |

## Contoh

```json
POST /api/laporan
{"nama":"Budi","kontak":"081234567890","judul":"Sampah menumpuk",
 "isi":"Sampah menumpuk di pinggir jalan sudah satu minggu","lokasi":"Jl. Melati 5"}
```

## Kode status

| Kode | Arti |
|---|---|
| 200 / 201 / 204 | Berhasil |
| 400 | Aturan data dilanggar (mis. foto salah) |
| 401 / 403 | Belum login / peran tidak cukup |
| 404 | Data tidak ditemukan |
| 409 | Bentrok aturan bisnis (duplikat, transisi status) |
| 422 | Validasi Pydantic gagal |
| 429 | Terlalu banyak percobaan login |
| 500 | Kesalahan sistem, tanpa detail internal |
