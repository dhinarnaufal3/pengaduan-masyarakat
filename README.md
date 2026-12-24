# SuaraWarga — Sistem Pengaduan Masyarakat

Proyek Final Pemrograman Lanjut. Nama: [isi nama] · NIM: [isi NIM] · Kelas: [isi kelas]

Warga mengirim laporan, sistem mengelompokkannya, petugas menindaklanjuti, dan publik memantau
rekapnya secara langsung. Python (FastAPI, SQLAlchemy, Alembic, PostgreSQL) dan JavaScript
(Node.js, Express, WebSocket).

## Menjalankan dengan Docker (paling mudah)

```bash
cp .env.example .env      # Windows: copy .env.example .env
# isi ADMIN_PASSWORD di .env (minimal 8 karakter)
docker compose up --build
```
Buka http://localhost:3000, login di `/admin` dengan `admin` dan password tadi.

## Menjalankan tanpa Docker

Perlu Python 3.12+, Node.js 22+, dan PostgreSQL. Buat database `suarawarga`, lalu isi
`DATABASE_URL`, `ADMIN_PASSWORD`, dan `INTERNAL_KEY` di `.env`.

```bash
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm ci
alembic upgrade head
python -m backend.scripts.seed
python -m uvicorn backend.main:create_app --factory --port 8000    # terminal 1
npm start                                                          # terminal 2
```

## Pengujian

```bash
pytest -q          # memakai SQLite sementara; isi TEST_DATABASE_URL untuk PostgreSQL
ruff check .
npm run lint
npm test
python -m backend.demo_solid
python -m backend.scripts.cek_token
```
`TEST_DATABASE_URL` harus database khusus uji, karena isinya dihapus.

## Struktur

```
backend/            presentation, business_logic, data_access, models, schemas,
                    audit_log, ai_evaluator, retry_fallback, scripts, tests
frontend/           server Express: SSR, CSR, halaman, proxy API
websocket-server/   WebSocket, pengguna online, server push
database/migrations/  Alembic
docs/               PRD, API, diagram, hasil Lighthouse
logs/               audit.jsonl dan layanan.jsonl (dibuat saat berjalan)
```

Di lingkungan produksi, `start.sh` menjalankan FastAPI (hanya di 127.0.0.1) dan Node.js dalam
satu layanan, sehingga cukup satu domain.

## Deploy ke Railway

1. Tambahkan database PostgreSQL ke proyek Railway.
2. Pada layanan aplikasi isi `DATABASE_URL=${{Postgres.DATABASE_URL}}` dan `ADMIN_PASSWORD`.
3. Push ke `main`. Data SQLite lama di `DATABASE_PATH` dipindahkan otomatis satu kali.

Dokumen: [PRD](docs/PRD.md) · [API](docs/API-Documentation.md) · [ERD](docs/ERD.png) ·
[Class Diagram](docs/ClassDiagram.png) · [Use Case](docs/UseCase.png)
