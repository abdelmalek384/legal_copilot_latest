#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [[ ! -e .desktop-env ]]; then
    python3.12 -c 'import tkinter, sys; sys.exit(sys.version_info[:2] != (3, 12))'
    python3.12 -m venv .desktop-env
fi
python=.desktop-env/bin/python
"$python" -c 'import tkinter, sys; sys.exit(sys.version_info[:2] != (3, 12))'
if ! cmp -s requirements-py312.lock .desktop-env/installed.lock; then
    "$python" -m pip install --require-hashes -r requirements-py312.lock
    cp requirements-py312.lock .desktop-env/installed.lock
fi
exec "$python" desktop_setup.py
