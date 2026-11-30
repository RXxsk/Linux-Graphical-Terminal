$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Instala Python 3.10+ desde python.org" }
python -c "import sys; assert sys.version_info >= (3,10), 'Python 3.10+ requerido'"
python -m pip install --user --upgrade pip
python -m pip install --user $Root
Write-Host "Instalado. Ejecuta linux-hub desde PowerShell (asegura que Python Scripts esté en PATH)."
