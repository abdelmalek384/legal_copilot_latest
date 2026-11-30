@echo off
setlocal
cd /d "%~dp0"

echo Legal Copilot - Windows local setup

if /i "%COPILOT_ENV%"=="production" goto :production_refused
if /i "%COPILOT_ENV%"=="prod" goto :production_refused
if not defined COPILOT_ENV set "COPILOT_ENV=development"

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher not found. Install Python 3.12 from python.org and enable the Python Launcher.
  pause
  exit /b 1
)
py -3.12 --version >nul 2>nul
if errorlevel 1 (
  echo Python 3.12 is required. Install Python 3.12, then run this file again.
  pause
  exit /b 1
)

if defined COPILOT_DB (
  echo COPILOT_DB is set. This launcher refuses the legacy shared-database mode.
  echo Remove COPILOT_DB from your environment, then try again.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto :failed
)
call ".venv\Scripts\activate.bat"
if errorlevel 1 goto :failed

python -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)"
if errorlevel 1 (
  echo The existing .venv does not use Python 3.12 exactly.
  echo Preserve or rename the environment manually; this launcher will not delete it.
  goto :failed
)

python -m pip install --require-hashes -r requirements-py312.lock
if errorlevel 1 goto :failed

python scripts\fictional_demo_check.py
if errorlevel 1 goto :failed

if not exist "data\tenants" mkdir "data\tenants"
if not defined COPILOT_CONTROL_DB set "COPILOT_CONTROL_DB=%CD%\data\control_plane.sqlite3"
if not defined COPILOT_TENANT_DB_ROOT set "COPILOT_TENANT_DB_ROOT=%CD%\data\tenants"
if not defined COPILOT_CORPUS_DB set "COPILOT_CORPUS_DB=%CD%\data\legal_corpus.sqlite3"

python -c "from database_runtime import DatabaseRuntime; DatabaseRuntime.from_env().initialize()"
if errorlevel 1 goto :failed

python tools\bootstrap_first_firm.py
if errorlevel 1 goto :failed

echo.
if not defined COPILOT_PORT set "COPILOT_PORT=8000"
python -c "import os,sys; p=os.environ.get('COPILOT_PORT','8000'); sys.exit(0 if p.isascii() and p.isdigit() and 1<=int(p)<=65535 else 1)"
if errorlevel 1 (
  echo COPILOT_PORT must be a number between 1 and 65535.
  goto :failed
)
echo Legal Copilot is starting on http://127.0.0.1:%COPILOT_PORT%
echo Keep this window open. Press Ctrl+C here to stop the server.
python -m uvicorn app:app --host 127.0.0.1 --port %COPILOT_PORT%
goto :eof

:production_refused
echo This local launcher is for development and fictional-data preview only. Production mode is refused.
pause
exit /b 1

:failed
echo.
echo Setup failed. No database reset or deletion was attempted.
pause
exit /b 1
