# Linux Hub

Gestor y arrancador TUI de distribuciones Linux para Termux, Linux y Windows/WSL. Implementado en Python 3.10+ con Textual.

## Características

- Detección de sistema anfitrión, arquitectura, usuario, elevación, Termux y WSL.
- Interfaz de terminal con menú principal y páginas independientes para Distros, Herramientas, Login, Users, Apps, Complementos, Lenguaje, About y Uninstall / Update. Sin mini terminal de logs.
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
curl -sL tinyurl.com/linuxgrap-sh | bash
run-linux
```

En Termux, el instalador detecta el entorno e instala Linux Hub directamente bajo `$PREFIX`. Los comandos quedan en `$PREFIX/bin`, con permisos de ejecución aplicados; no modifica `.bashrc` ni requiere configurar el PATH manualmente. Al terminar, basta con ejecutar `run-linux`.

Si falta `proot-distro`, abre Herramientas y selecciona el botón correspondiente. Distros permanece bloqueada hasta que el backend esté disponible.

Enlaces RAW de destino para el acortador:
- Instalador: https://raw.githubusercontent.com/RXxsk/Linux-Graphical-Terminal/main/install.sh

### Windows PowerShell

```powershell
irm tinyurl.com/linuxgrap-win | iex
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

- Navega con ↑/↓ y confirma con Enter; también puedes seleccionar secciones con toque o ratón.
- Usa Tab para cambiar el foco, Esc para volver al menú, r para actualizar y q para salir.
- Al seleccionar una sección se abre una página independiente con sus propios controles y mensajes de estado; usa «Menú principal» para regresar.
- En **Herramientas**, instala los requisitos del anfitrión.
- En **Distros**, las operaciones quedan bloqueadas hasta que el backend esté disponible; después escribe el nombre de una distribución y usa Instalar, Backup, Clonar o Eliminar. La eliminación exige confirmación explícita.
- En **Users**, completa los campos de usuario, contraseña y distribución y pulsa Crear usuario administrador.
- En **Apps**, indica paquetes separados por comas. El catálogo permitido evita pasar comandos arbitrarios al shell.
- En **Complementos**, usa los botones Reparar paquetes dpkg o Limpiar caché.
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

## Pruebas

```bash
python -m pip install -e ".[test]"
python -m pytest -q
```

GitHub Actions ejecuta la prueba de interfaz en Python 3.10, 3.12 y 3.14 en cada pull request.

## Estado

Versión 0.3.0. La interfaz abre una pantalla independiente para cada sección, con controles propios y mensajes de estado dentro de la página. No incluye mini terminal ni panel de logs. La compatibilidad de backends y las sesiones gráficas siguen dependiendo de las herramientas disponibles en cada sistema; las pruebas automatizadas de interfaz no sustituyen las pruebas físicas en Termux, WSL y Linux nativo.
