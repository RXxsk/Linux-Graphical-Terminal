$ErrorActionPreference = "Stop"

$Python = Get-Command python -ErrorAction SilentlyContinue
if (-not $Python) {
    throw "Python 3.10+ no está instalado. Instálalo desde https://www.python.org/downloads/"
}

python -c "import sys; assert sys.version_info >= (3,10), 'Linux Hub requiere Python 3.10 o posterior.'"

$Archive = "https://github.com/RXxsk/Linux-Graphical-Terminal/archive/refs/heads/main.zip"

Write-Host "Descargando e instalando Linux Hub..."
python -m pip install --user --upgrade $Archive

$ScriptsDir = python -c "import sysconfig; print(sysconfig.get_path('scripts'))"
if (-not (Test-Path $ScriptsDir)) {
    throw "No se encontró el directorio de comandos de Python: $ScriptsDir"
}

$UserPath = [Environment]::GetEnvironmentVariable("Path", "User")
$PathEntries = @()
if ($UserPath) { $PathEntries = $UserPath -split ";" }

if ($PathEntries -notcontains $ScriptsDir) {
    [Environment]::SetEnvironmentVariable("Path", (($PathEntries + $ScriptsDir) -join ";"), "User")
}

if (($env:Path -split ";") -notcontains $ScriptsDir) {
    $env:Path = "$ScriptsDir;$env:Path"
}

Write-Host ""
Write-Host "Instalación terminada. Ejecuta: run-win"
