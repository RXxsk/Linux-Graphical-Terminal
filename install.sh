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

# pip --user places console scripts in ~/.local/bin on Termux.
USER_BIN="$("$PYTHON_BIN" -m site --user-base)/bin"
mkdir -p "$USER_BIN"

# Persist the user scripts directory for the next interactive shell.
case "${SHELL##*/}" in
  zsh) RC_FILE="$HOME/.zshrc" ;;
  *)   RC_FILE="$HOME/.bashrc" ;;
esac
touch "$RC_FILE"
if ! grep -Fq 'export PATH="$HOME/.local/bin:$PATH"' "$RC_FILE"; then
  {
    echo
    echo "# Linux Hub: Python user-installed commands"
    echo 'export PATH="$HOME/.local/bin:$PATH"'
  } >> "$RC_FILE"
fi

# Termux already includes $PREFIX/bin in PATH. Link the launchers there so
# they work immediately, without requiring the current shell to be restarted.
if [ -n "${PREFIX:-}" ] && [ -d "$PREFIX/bin" ] && [ -w "$PREFIX/bin" ]; then
  for command_name in run-linux linux-hub; do
    if [ -x "$USER_BIN/$command_name" ]; then
      ln -sf "$USER_BIN/$command_name" "$PREFIX/bin/$command_name"
    fi
  done
fi

echo
echo "Instalación terminada."
echo "Comando: run-linux"
echo "PATH configurado en: $RC_FILE"
echo "Si el comando aún no aparece en esta terminal, ejecuta: source $RC_FILE"
