#!/usr/bin/env bash
# Menjalankan migrasi, lalu API (FastAPI) dan web (Node.js) dalam satu layanan.
set -e
if [ -z "$DATABASE_URL" ]; then
  echo "DATABASE_URL belum diisi. Lihat README bagian Railway." >&2
  exit 1
fi
if [ -n "$RAILWAY_ENVIRONMENT" ]; then  # Railway selalu lewat HTTPS dan proxy
  export COOKIE_SECURE="${COOKIE_SECURE:-1}" TRUST_PROXY="${TRUST_PROXY:-1}"
  if [ -d /data ]; then export LOG_DIR="${LOG_DIR:-/data/logs}"; fi
fi
PORT="${PORT:-3000}"
export INTERNAL_KEY="${INTERNAL_KEY:-$(python -c 'import secrets; print(secrets.token_hex(32))')}"
API_PORT=8765  # port internal, tidak dibuka ke internet
export API_URL="http://127.0.0.1:${API_PORT}"
export NOTIFY_URL="http://127.0.0.1:${PORT}/internal/event"

alembic upgrade head
python -m backend.scripts.impor_sqlite
python -m backend.scripts.seed

uvicorn backend.main:create_app --factory --host 127.0.0.1 --port "$API_PORT" \
  --proxy-headers --forwarded-allow-ips=127.0.0.1 &
node frontend/server.js &
wait -n  # bila salah satu berhenti, hentikan semua agar platform menyalakan ulang
exit 1
