#!/usr/bin/env bash
PYTHONPATH=. TMPDIR=/private/tmp .venv/bin/python tests/"$1" < /dev/null > /tmp/t.out 2>&1
echo "EXIT=$?"; tail -n 25 /tmp/t.out
