# Linux Hub

Administrador de distribuciones Linux para **Termux + PRoot**. El proyecto está evolucionando hacia un Proot Distro Manager modular, con gestión de distribuciones, dependencias y complementos.

## Objetivo del proyecto

- Administrar distribuciones mediante `proot-distro`.
- Instalar, iniciar sesiones, respaldar, restaurar, clonar y eliminar distros cuando el backend lo permita.
- Detectar y administrar dependencias del entorno Termux.
- Resolver e instalar dependencias dentro de cada distribución usando su gestor de paquetes.
- Gestionar complementos que declaren sus propios requisitos.
- Mantener las secciones de usuarios, aplicaciones, herramientas, idioma y About.

> El motor de administración está en desarrollo. Las funciones disponibles dependen de la versión y las capacidades de `proot-distro`; no todas las operaciones están implementadas todavía.

## Requisitos

- Termux actualizado.
- Python 3.10 o posterior.
- `proot-distro` (puede instalarse desde la sección Herramientas cuando esa función esté disponible).
- Textual, instalado automáticamente por pip.

## Instalación

```bash
curl -sL tinyurl.com/linuxgrapi-sh | bash
run-linux
```

El instalador detecta Termux e instala el paquete bajo `$PREFIX`. Los comandos quedan en `$PREFIX/bin`, con permisos de ejecución aplicados. No modifica `.bashrc` ni requiere configurar PATH manualmente.

Enlace RAW para el acortador:
- https://raw.githubusercontent.com/RXxsk/Linux-Graphical-Terminal/main/install.sh

## Desarrollo

Instalar desde el código:

```bash
python -m pip install .
run-linux
```

Ejecutar pruebas:

```bash
python -m pip install -e ".[test]"
python -m pytest -q
```

## Arquitectura prevista

```text
linux_hub/
├── core/
├── platforms/
│   └── termux/
├── proot/
├── distros/
├── dependencies/
├── addons/
└── ui/
```

El motor debe permanecer independiente de la interfaz. Las operaciones sobre el anfitrión Termux y las operaciones dentro de una distro PRoot se ejecutarán por separado, evitando instalar paquetes en el entorno equivocado.

## Seguridad

- Los comandos externos deben ejecutarse con argumentos separados, evitando concatenar entrada del usuario en comandos de shell.
- Las dependencias del anfitrión Termux deben distinguirse de las dependencias instaladas dentro de una distro.
- Las operaciones destructivas, como eliminar una distribución, deben exigir confirmación explícita.
- No se debe asumir que systemd está disponible dentro de PRoot.
