#!/usr/bin/env bash
set -euo pipefail

REPO_ARCHIVE="https://github.com/RXxsk/Linux-Graphical-Terminal/archive/refs/heads/main.zip"
PYTHON_BIN="${PYTHON:-python3}"

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Error: Python 3.10+ no está instalado."
  exit 1
fi

"$PYTHON_BIN" - <<'PY'
import sys
if sys.version_info < (3, 10):
    raise SystemExit("Error: Linux Hub requiere Python 3.10 o posterior.")
PY

echo "Descargando e instalando Linux Hub..."
"$PYTHON_BIN" -m pip install --user --upgrade "$REPO_ARCHIVE"

echo
echo "Instalación terminada."
echo "Ejecuta: run-linux"
