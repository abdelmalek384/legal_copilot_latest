#!/bin/bash
set -e
cd "$(dirname "$0")"

COPILOT_ENV_CHECK="$(printf '%s' "${COPILOT_ENV:-development}" | tr '[:upper:]' '[:lower:]' | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')"
case "$COPILOT_ENV_CHECK" in
  production|prod)
    echo "This local launcher is for development/fictional-data preview only; it refuses production mode."
    read -r -p "Press Enter to close..."
    exit 1
    ;;
esac
export COPILOT_ENV="${COPILOT_ENV:-development}"

if [ -n "${COPILOT_DB:-}" ]; then
  echo "COPILOT_DB is set. This launcher refuses the legacy shared-database mode."
  echo "Remove COPILOT_DB from your environment, then try again."
  read -r -p "Press Enter to close..."
  exit 1
fi

echo "Legal Copilot — إعداد وتشغيل محلي على هذا الجهاز"
# The dependency lock and supported release runtime target Python 3.12 exactly.
# Reuse an existing 3.12 venv; never replace or delete an existing environment.
if [ ! -d ".venv" ]; then
  if command -v python3.12 >/dev/null 2>&1; then
    PYTHON_BIN="python3.12"
  elif command -v python3 >/dev/null 2>&1 && python3 -c 'import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)'; then
    PYTHON_BIN="python3"
  else
    echo "يلزم Python 3.12 تحديداً. ثبّت Python 3.12 ثم أعد المحاولة. / Python 3.12 is required; newer versions are not assumed compatible."
    read -r -p "اضغط Enter للإغلاق..."
    exit 1
  fi
  "$PYTHON_BIN" -m venv .venv
fi
if [ ! -x ".venv/bin/python" ] || ! ".venv/bin/python" -c 'import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)'; then
  echo "بيئة .venv الحالية لا تستخدم Python 3.12. احفظها ثم أعد تسميتها يدوياً؛ لن يحذفها هذا المشغل. / Existing .venv must use Python 3.12 exactly. Preserve or rename it manually; this launcher will not delete it."
  read -r -p "اضغط Enter للإغلاق..."
  exit 1
fi
source .venv/bin/activate
python -m pip install --require-hashes -r requirements-py312.lock

# Guard the local pilot launch against missing or corrupted fictional fixtures.
python scripts/fictional_demo_check.py

# Fresh-install architecture: control plane, per-firm databases, and shared corpus
# must have distinct paths. Do not set COPILOT_DB; the application rejects it in every environment.
mkdir -p "data/tenants"
export COPILOT_CONTROL_DB="${COPILOT_CONTROL_DB:-$PWD/data/control_plane.sqlite3}"
export COPILOT_TENANT_DB_ROOT="${COPILOT_TENANT_DB_ROOT:-$PWD/data/tenants}"
export COPILOT_CORPUS_DB="${COPILOT_CORPUS_DB:-$PWD/data/legal_corpus.sqlite3}"
python -c "from database_runtime import DatabaseRuntime; DatabaseRuntime.from_env().initialize()"

python tools/bootstrap_first_firm.py
# Allow a non-default local port when another checkout already owns 8000.
# Keep the bind address loopback-only; never expose this dev server externally.
export COPILOT_PORT="${COPILOT_PORT:-8000}"
if ! python -c "import os,sys; p=os.environ.get('COPILOT_PORT',''); sys.exit(0 if p.isascii() and p.isdigit() and 1 <= int(p,10) <= 65535 else 1)"; then
  echo "COPILOT_PORT must be a number between 1 and 65535."
  exit 1
fi
echo "سيفتح Legal Copilot على http://127.0.0.1:${COPILOT_PORT}"
echo "لإيقافه، ارجع إلى هذه النافذة واضغط Control+C."
python -m uvicorn app:app --host 127.0.0.1 --port "${COPILOT_PORT}"
