@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".desktop-env" (
    py -3.12 -c "import tkinter" || goto :failed
    py -3.12 -m venv .desktop-env || goto :failed
)
set "PY=.desktop-env\Scripts\python.exe"
"%PY%" -c "import tkinter,sys; sys.exit(sys.version_info[:2] != (3,12))" || goto :failed
fc /b requirements-py312.lock .desktop-env\installed.lock >nul 2>&1
if errorlevel 1 (
    "%PY%" -m pip install --require-hashes -r requirements-py312.lock || goto :failed
    copy /y requirements-py312.lock .desktop-env\installed.lock >nul || goto :failed
)
"%PY%" desktop_setup.py || goto :failed
exit /b 0
:failed
echo Preview requires Python 3.12 with Tk and the locked dependencies.
pause
exit /b 1
