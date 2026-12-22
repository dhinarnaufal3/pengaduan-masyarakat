# Panduan dari Awal sampai Hosting

Perintah ditulis untuk Windows (terminal VS Code). Di Mac/Linux bedanya hanya pada aktivasi venv dan `cp`.

## A. Persiapan
1. Pasang Python 3.12 atau lebih baru (centang **Add to PATH**), Git, dan VS Code.
2. Cek: `python --version` dan `git --version`.
3. Buat akun GitHub (github.com) dan Railway (railway.com, masuk dengan GitHub).

## B. Menjalankan di komputer
1. Ekstrak zip, lalu di VS Code pilih **File > Open Folder** ke folder `pengaduan`.
2. Buka **Terminal > New Terminal**, jalankan satu per satu:
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(24))"
```
   Jika aktivasi ditolak PowerShell: `Set-ExecutionPolicy -Scope Process RemoteSigned`, lalu ulangi.
3. Buka `.env`, tempel hasil perintah terakhir ke `ADMIN_TOKEN=`.
4. Uji lalu jalankan:
```powershell
python -m pytest -q
python -m uvicorn app.main:app --reload
```
5. Buka http://127.0.0.1:8000. Berhenti dengan `Ctrl+C`.

## C. Git: branch, commit, merge, tag
Buat dulu repository **kosong** di GitHub bernama `pengaduan-masyarakat` (tanpa README).
Ganti nama, email, dan USERNAME dengan milikmu.

```powershell
git init -b main
git config user.name "Nama Kamu"
git config user.email "email@kamu.com"

git add .gitignore .env.example .python-version requirements.txt requirements-dev.txt pytest.ini railway.json README.md
git commit -m "chore: konfigurasi awal proyek"

git switch -c fitur/bisnis-database
git add app/__init__.py app/config.py app/business_logic app/data_access app/ai app/infrastructure
git commit -m "feat: logika bisnis, database, dan AI evaluator"
git switch main
git merge --no-ff fitur/bisnis-database -m "merge: fitur bisnis dan database"

git switch -c fitur/web
git add .
git status
git commit -m "feat: API, halaman web, WebSocket, test, dan dokumentasi"
git switch main
git merge --no-ff fitur/web -m "merge: fitur web"

git tag -a v1.0.0 -m "Rilis final project"
git log --oneline --graph --all

git remote add origin https://github.com/USERNAME/pengaduan-masyarakat.git
git push -u origin main
git push origin fitur/bisnis-database fitur/web v1.0.0
```
Pada `git status`, pastikan `.env`, `.venv`, dan `data/` **tidak** muncul.

## D. Hosting di Railway
1. Di railway.com: **New Project > Deploy from GitHub repo**, pilih `pengaduan-masyarakat`.
2. Buka service > **Variables**, tambahkan:
   - `ADMIN_TOKEN` = token rahasiamu
   - `DATABASE_PATH` = `/data/pengaduan.db`
3. Pasang **Volume** ke service dengan mount path `/data` (klik kanan pada kanvas proyek).
   Tanpa volume, data SQLite hilang setiap kali deploy ulang.
4. **Settings > Networking > Generate Domain**.
5. Klik **Deploy**, tunggu sampai sukses, lalu buka domainnya.

Catatan: akun baru Railway mendapat masa percobaan 30 hari dengan kredit $5. Setelah itu paket
gratisnya terbatas dan layanan bisa tidur saat tidak dipakai. Buka web beberapa menit sebelum presentasi.

Perubahan berikutnya cukup `git add .`, `git commit -m "..."`, `git push`. Railway deploy otomatis.

## E. (Opsional) Memakai AI sungguhan
Tanpa kunci API, analisis memakai aturan kata kunci. Untuk memakai layanan AI bergaya
*chat completions*, isi `AI_API_URL`, `AI_API_KEY`, dan `AI_MODEL` sesuai dokumentasi penyedianya.

## F. Jika bermasalah
| Gejala | Solusi |
|---|---|
| `No module named fastapi` | venv belum aktif, atau ulangi `pip install -r requirements-dev.txt` |
| Admin selalu ditolak | `ADMIN_TOKEN` kosong atau berbeda. Restart server setelah mengubah `.env` |
| Monitoring "Terputus" | Pastikan paket terpasang dari `requirements.txt` (`uvicorn[standard]`) |
| Deploy gagal | Baca **Build Logs** dan **Deploy Logs** di Railway |

## G. Memperbarui proyek yang sudah ada di GitHub (versi 1.1: foto dan arsip)
Ekstrak zip baru, salin **isinya** menimpa folder `pengaduan` lama (folder `.git`, `.env`, dan `data` tetap), lalu:
```powershell
git switch -c fitur/foto-arsip
git add .
git commit -m "feat: foto bukti, arsip laporan, dan tampilan baru"
git switch main
git merge --no-ff fitur/foto-arsip -m "merge: foto dan arsip"
git tag -a v1.1.0 -m "Foto bukti dan arsip"
git push origin main fitur/foto-arsip v1.1.0
```
Belum pernah push sama sekali? Cukup ikuti bagian C.
