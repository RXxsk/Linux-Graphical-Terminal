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

# Termux: install into its native prefix. This puts console commands directly
# in $PREFIX/bin, which is already on Termux PATH; no shell profile edits needed.
if [ -n "${PREFIX:-}" ] && [ -d "$PREFIX/bin" ] && [ -x "$PREFIX/bin/pkg" ]; then
  "$PYTHON_BIN" -m pip install --upgrade --prefix "$PREFIX" "$REPO_ARCHIVE"

  SCRIPTS_DIR="$("$PYTHON_BIN" -c 'import sysconfig; print(sysconfig.get_path("scripts"))')"
  for command_name in run-linux linux-hub; do
    command_path="$SCRIPTS_DIR/$command_name"
    if [ ! -f "$command_path" ]; then
      echo "Error: No se generó el comando $command_name en $SCRIPTS_DIR"
      exit 1
    fi
    chmod 755 "$command_path"
  done

  if [ "$SCRIPTS_DIR" != "$PREFIX/bin" ]; then
    echo "Error: Termux esperaba los comandos en $PREFIX/bin, pero pip los instaló en $SCRIPTS_DIR"
    exit 1
  fi

  if [ ! -x "$PREFIX/bin/run-linux" ]; then
    echo "Error: run-linux no quedó instalado correctamente."
    exit 1
  fi

  echo
  echo "Instalación terminada."
  echo "Ejecuta: run-linux"
else
  # Standard Linux: install for the current user without requiring root.
  "$PYTHON_BIN" -m pip install --user --upgrade "$REPO_ARCHIVE"

  USER_BIN="$("$PYTHON_BIN" -m site --user-base)/bin"
  mkdir -p "$USER_BIN"
  for command_name in run-linux linux-hub; do
    if [ -f "$USER_BIN/$command_name" ]; then
      chmod 755 "$USER_BIN/$command_name"
    fi
  done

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

  echo
  echo "Instalación terminada."
  echo "Comando: run-linux"
  echo "Abre una nueva terminal si ~/.local/bin aún no está en PATH."
fi
