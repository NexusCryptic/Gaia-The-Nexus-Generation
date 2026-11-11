#!/data/data/com.termux/files/usr/bin/bash
# GAIA Macro Studio launcher — Termux and Linux compatible.
set +e
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
PYTHON_BIN="${PYTHON:-python3}"
command -v "$PYTHON_BIN" >/dev/null 2>&1 || { printf '%s\n' "ERROR: python3 is required."; exit 127; }
exec "$PYTHON_BIN" "$ROOT/app.py" "$@"
