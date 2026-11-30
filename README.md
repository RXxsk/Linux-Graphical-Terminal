# Linux Hub

Gestor y arrancador TUI de distribuciones Linux para Termux, Linux y Windows/WSL. Implementado en Python 3.10+ con Textual.

## Características

- Detección de sistema anfitrión, arquitectura, usuario, elevación, Termux y WSL.
- Interfaz de terminal con navegación por teclado y nueve secciones: Distros, Login, Users, Apps, Complementos, Lenguaje, About, Uninstall / Update y Exit.
- Backends nativos: `proot-distro` en Termux, `wsl.exe` en Windows/WSL y `systemd-nspawn/machinectl` para contenedores Linux registrados.
- Instalar, listar, eliminar, respaldar y clonar distribuciones cuando el backend lo soporta.
- Inicio de consola y un intento de inicio gráfico mediante la sesión de escritorio configurada.
- Creación de usuarios, instalación de paquetes desde una lista permitida, reparación dpkg y limpieza.
- Preferencias locales en `~/.linux-launcher/config.json`.

## Requisitos

- Python 3.10 o posterior.
- Terminal compatible con colores ANSI.
- Textual y psutil (se instalan con el instalador).
- Termux: `proot-distro`; para GUI, Termux:X11, PulseAudio y un escritorio instalado dentro de la distro.
- Windows: WSL instalado y `wsl.exe` accesible.
- Linux nativo: systemd, `machinectl` y una máquina ya registrada en `/var/lib/machines`. El programa no crea root filesystems de forma implícita.

## Instalación

### Linux / Termux

Desde la raíz del repositorio:

```bash
bash install.sh
```

Asegura que `$HOME/.local/bin` esté en tu `PATH`. En Termux, instala primero las herramientas base requeridas por tu entorno (Python y proot-distro).

### Windows PowerShell

```powershell
.\install.ps1
```

Asegura que el directorio Scripts de la instalación de Python esté en `PATH`.

### Ejecución desde el código

```bash
python -m pip install -e .
linux-hub
```

## Uso

- Navega con ↑/↓ y confirma con Enter.
- Usa Tab para cambiar el panel, Esc para volver al menú y q para salir.
- En **Distros**, escribe el nombre de una distribución y usa Instalar, Backup, Clonar o Eliminar. La eliminación exige confirmación explícita.
- En **Users**, escribe usuario y contraseña y pulsa Ejecutar.
- En **Apps**, indica paquetes separados por comas. El catálogo permitido evita pasar comandos arbitrarios al shell.
- En **Complementos**, las acciones disponibles son `REPAIR-DPKG` y `CLEAN`.
- En **Lenguaje**, usa `es`, `en` o `pt`.

## Seguridad y alcance

Linux Hub no solicita contraseñas del anfitrión ni eleva privilegios silenciosamente. Algunas operaciones requieren que el usuario ejecute el lanzador con permisos apropiados o que el backend ya esté configurado. La instalación de distribuciones y las sesiones gráficas dependen de las capacidades y nombres de alias disponibles en cada versión de proot-distro/WSL. En Windows, la GUI Linux depende de WSLg o de un servidor gráfico externo.

La sección Update informa el procedimiento de actualización del clon Git; no descarga ni ejecuta código remoto automáticamente. El cierre no mata procesos ajenos: evita terminar procesos X11/PulseAudio de otras sesiones.

## Estructura

```text
.
├── linux_hub/
│   ├── __init__.py
│   ├── __main__.py
│   ├── core.py
│   └── ui.py
├── install.sh
├── install.ps1
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Estado

Versión inicial 0.1.0. Los backends y la UI son funcionales para las operaciones indicadas, pero el soporte real depende de las herramientas instaladas en el anfitrión. Se recomienda probar primero en una distro desechable antes de usar operaciones destructivas.
