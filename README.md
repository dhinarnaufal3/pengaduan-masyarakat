# SuaraWarga - Sistem Pengaduan Masyarakat

Proyek Final Pemrograman Lanjut. Nama: [isi nama] · NIM: [isi NIM] · Kelas: [isi kelas]

Warga mengirim laporan, sistem mengelompokkannya otomatis, petugas menindaklanjuti,
dan publik dapat memantau rekapnya secara langsung.

## Menjalankan

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |  Mac/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env        # lalu isi ADMIN_TOKEN
python -m uvicorn app.main:app --reload
python -m pytest -q
```

Buka http://127.0.0.1:8000 (dokumentasi API di `/docs`).

## Halaman

| Alamat | Isi |
|---|---|
| `/` | Form pengaduan |
| `/lacak` | Lacak dengan kode tiket |
| `/ssr`, `/csr` | Data publik, dua strategi rendering |
| `/monitoring` | Dashboard real-time (WebSocket) |
| `/admin` | Panel petugas: foto bukti, status, arsip |
| `/docs` | Swagger UI |

## Struktur

```
app/
  presentation/    API, halaman, WebSocket, validasi request
  business_logic/  aturan bisnis, interface, statistik
  data_access/     skema dan query SQLite
  ai/              evaluator AI, retry, fallback
  infrastructure/  log JSON, koneksi WebSocket
  container.py     perakitan dependency
tests/             pengujian otomatis
```

## Penerapan 10 modul

| Modul | Materi | Lokasi |
|---|---|---|
| 1 | namedtuple, Counter, defaultdict, set, ABC | `business_logic/entities.py`, `statistik.py` |
| 2 | SRP, OCP, LSP | `ai/`, `business_logic/` |
| 3 | SOLID lengkap | `business_logic/interfaces.py`, `container.py` |
| 4 | .env, .gitignore, audit log, Git | `config.py`, `infrastructure/json_log.py` |
| 5 | Arsitektur tiga lapis | `presentation/`, `business_logic/`, `data_access/` |
| 6 | FastAPI, Pydantic, 201/422, Swagger | `presentation/schemas.py`, `api.py` |
| 7 | Adapter AI, keluaran terstruktur | `ai/adapters.py`, `ai/schemas.py` |
| 8 | Retry, fallback, log JSON | `ai/resilient.py` |
| 9 | WebSocket, server push | `presentation/realtime.py`, `main.py` |
| 10 | CSR, SSR, FCP, LCP | `presentation/web.py`, `static/common.js` |

## Database

```
laporan (kode PK, nama, kontak, judul, isi, lokasi, kategori, prioritas,
         instansi, ringkasan, sumber_analisis, status, dibuat, diubah)
   1 ── banyak
riwayat (id PK, kode FK -> laporan.kode, status, catatan, waktu)
   1 ── 0..1
foto    (kode PK/FK, mime, data)
arsip   (kode PK/FK, waktu)
```
