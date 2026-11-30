#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHON_BIN="${PYTHON:-python3}"
command -v "$PYTHON_BIN" >/dev/null || { echo "Python 3.10+ es requerido"; exit 1; }
"$PYTHON_BIN" -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ requerido"'
"$PYTHON_BIN" -m pip install --user --upgrade pip
"$PYTHON_BIN" -m pip install --user "$ROOT_DIR"
BIN_DIR="$HOME/.local/bin"
mkdir -p "$BIN_DIR"
printf '#!/usr/bin/env bash\nexec "%s" -m linux_hub "$@"\n' "$PYTHON_BIN" > "$BIN_DIR/linux-hub"
chmod +x "$BIN_DIR/linux-hub"
case ":$PATH:" in *":$BIN_DIR:"*) ;; *) echo "Añade a PATH: export PATH=\"$BIN_DIR:\$PATH\"" ;; esac
echo "Instalado. Ejecuta: linux-hub"
