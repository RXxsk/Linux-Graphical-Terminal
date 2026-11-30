# Linux Hub

Gestor y arrancador TUI de distribuciones Linux para Termux, Linux y Windows/WSL. Implementado en Python 3.10+ con Textual.

## Características

- Detección de sistema anfitrión, arquitectura, usuario, elevación, Termux y WSL.
- Interfaz de terminal con navegación por teclado y diez secciones: Distros, Herramientas, Login, Users, Apps, Complementos, Lenguaje, About, Uninstall / Update y Exit.
- Backends nativos: `proot-distro` en Termux, `wsl.exe` en Windows/WSL y `systemd-nspawn/machinectl` para contenedores Linux registrados.
- Instalar, listar, eliminar, respaldar y clonar distribuciones cuando el backend lo soporta.
- Inicio de consola y un intento de inicio gráfico mediante la sesión de escritorio configurada.
- Creación de usuarios, instalación de paquetes desde una lista permitida, reparación dpkg y limpieza.
- Preferencias locales en `~/.linux-launcher/config.json`.

## Requisitos

- Python 3.10 o posterior.
- Terminal compatible con colores ANSI.
- Textual (se instala automáticamente).
- Termux: `proot-distro` (instalable desde Herramientas); para GUI, Termux:X11, PulseAudio y un escritorio instalado dentro de la distro.
- Windows: WSL instalado y `wsl.exe` accesible.
- Linux nativo: systemd, `machinectl` y una máquina ya registrada en `/var/lib/machines`. El programa no crea root filesystems de forma implícita.

## Instalación rápida

Los comandos descargan el instalador directamente desde la rama `main` del repositorio.

### Linux / Termux

```bash
curl -sL tinyurl.com/linuxgrapi-sh | bash
run-linux
```

En Termux, el instalador detecta el entorno e instala Linux Hub directamente bajo `$PREFIX`. Los comandos quedan en `$PREFIX/bin`, con permisos de ejecución aplicados; no modifica `.bashrc` ni requiere configurar el PATH manualmente. Al terminar, basta con ejecutar `run-linux`.

Si falta `proot-distro`, entra en Herramientas, escribe `proot-distro` y pulsa Ejecutar. Distros permanece bloqueada hasta que el backend esté disponible.

Enlaces RAW de destino para el acortador:
- Instalador: https://raw.githubusercontent.com/RXxsk/Linux-Graphical-Terminal/main/install.sh

### Windows PowerShell

```powershell
irm tinyurl.com/linuxgrapi-win | iex
run-win
```

Enlaces RAW de destino para el acortador:
- Instalador: https://raw.githubusercontent.com/RXxsk/Linux-Graphical-Terminal/main/install.ps1

El instalador añade el directorio Scripts de Python al PATH del usuario cuando sea necesario y actualiza también el PATH de esa sesión.

## Instalación desde el código

```bash
python -m pip install .
run-linux
```

En Windows también se puede iniciar con `run-win`.

## Uso

- Navega con ↑/↓ y confirma con Enter.
- Usa Tab para cambiar el panel, Esc para volver al menú y q para salir.
- En **Herramientas**, instala los requisitos del anfitrión.
- En **Distros**, las operaciones quedan bloqueadas hasta que el backend esté disponible; después escribe el nombre de una distribución y usa Instalar, Backup, Clonar o Eliminar. La eliminación exige confirmación explícita.
- En **Users**, escribe usuario y contraseña y pulsa Ejecutar.
- En **Apps**, indica paquetes separados por comas. El catálogo permitido evita pasar comandos arbitrarios al shell.
- En **Complementos**, las acciones disponibles son `REPAIR-DPKG` y `CLEAN`.
- En **Lenguaje**, usa `es`, `en` o `pt`.

## Seguridad y alcance

Ejecuta los comandos de instalación solo después de revisar el contenido de los scripts RAW. Los instaladores descargan el archivo ZIP de la rama principal e instalan el paquete mediante pip; no solicitan privilegios de administrador ni ejecutan operaciones de sistema durante la instalación.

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

Versión 0.1.5. Los backends y la UI aún requieren pruebas de integración en Termux, WSL y Linux nativo. El soporte real depende de las herramientas instaladas en el anfitrión. Se recomienda probar primero en una distro desechable antes de usar operaciones destructivas.
