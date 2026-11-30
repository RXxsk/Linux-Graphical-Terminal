from __future__ import annotations

import os
import shutil
from pathlib import Path

try:
    import psutil
except ImportError:  # psutil no está disponible en Android/Termux
    psutil = None

from textual import on
from textual.app import App, ComposeResult
from textual.containers import Grid, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, ListItem, ListView, RichLog, Static

from . import __version__
from .core import (
    APP_DIR, DISTROS, DistroBackend, create_user, detect_host, distro_exec,
    host_tool_status, install_host_tool, install_packages, load_config, save_config,
)

SECTIONS = [
    "Distros", "Herramientas", "Login", "Users", "Apps",
    "Complementos", "Lenguaje", "About", "Uninstall / Update", "Exit",
]

SECTION_HELP = {
    "Distros": "Administra tus distribuciones: instala, actualiza la lista, crea copias, clona o elimina.",
    "Herramientas": "Instala o verifica las herramientas necesarias en el sistema anfitrión.",
    "Login": "Abre una sesión de terminal o intenta iniciar el escritorio gráfico de la distribución.",
    "Users": "Crea un usuario dentro de la distribución seleccionada y asígnale permisos administrativos.",
    "Apps": "Instala aplicaciones del catálogo permitido dentro de la distribución seleccionada.",
    "Complementos": "Ejecuta tareas de mantenimiento seguras sobre la distribución seleccionada.",
    "Lenguaje": "Guarda el idioma preferido de Linux Hub: español, inglés o portugués.",
    "About": "Información de la aplicación, versión, sistema anfitrión y backend detectado.",
    "Uninstall / Update": "Consulta cómo actualizar Linux Hub o elimina únicamente su configuración local.",
    "Exit": "Cierra Linux Hub sin finalizar procesos externos.",
}


class LinuxHub(App):
    TITLE = "LINUX HUB"
    SUB_TITLE = "CLASSIC DARK EDITION"
    CSS = """
    Screen {
        background: #101014;
        color: #e5e5e5;
    }
    Header {
        background: #202027;
        color: #f4f4f4;
        text-style: bold;
    }
    Footer {
        background: #202027;
        color: #c8c8d0;
    }
    #banner {
        height: 3;
        background: #292932;
        color: #f1f1f1;
        border: tall #777783;
        padding: 0 1;
        content-align: center middle;
        text-style: bold;
    }
    #layout {
        height: 1fr;
        min-height: 12;
    }
    #menu {
        width: 23%;
        min-width: 16;
        border: round #777783;
        background: #19191f;
        margin: 1 0 1 1;
        padding: 1;
    }
    #menu_heading {
        height: 2;
        color: #ffffff;
        text-style: bold;
        border-bottom: solid #555560;
        margin-bottom: 1;
    }
    #sections {
        height: 1fr;
        background: #19191f;
        border: none;
        scrollbar-color: #777783 #24242b;
        scrollbar-color-hover: #a0a0aa #24242b;
    }
    ListItem {
        height: 3;
        padding: 1;
        color: #dedee5;
        background: #202027;
        border: tall #35353e;
        margin-bottom: 1;
    }
    ListItem:hover {
        background: #34343e;
        color: #ffffff;
    }
    ListItem.--highlight {
        background: #3b3b49;
        color: #ffffff;
        border: tall #b0b0bc;
        text-style: bold;
    }
    #menu_hint {
        height: 3;
        color: #a7a7b2;
        border-top: solid #555560;
        padding-top: 1;
    }
    #workspace {
        width: 1fr;
        border: round #777783;
        background: #15151b;
        margin: 1;
        padding: 1 2;
    }
    #section_title {
        height: 2;
        color: #ffffff;
        text-style: bold;
        border-bottom: solid #555560;
        padding-bottom: 1;
    }
    #section_help {
        height: auto;
        min-height: 2;
        color: #b8b8c3;
        margin: 1 0;
    }
    #host_info {
        display: none;
        height: auto;
        min-height: 3;
        color: #d1d1d8;
        background: #202027;
        border: tall #555560;
        padding: 1;
        margin-bottom: 1;
    }
    #fields {
        height: auto;
        margin-bottom: 1;
    }
    #fields Input {
        width: 1fr;
        margin-right: 1;
        background: #202027;
        color: #ffffff;
        border: tall #666672;
    }
    Input:focus {
        border: tall #e0e0e8;
        background: #292932;
    }
    #actions {
        height: auto;
        min-height: 3;
        grid-columns: 1fr 1fr 1fr;
        grid-gutter: 0 1;
        margin-bottom: 1;
    }
    #actions Button {
        width: 1fr;
        min-width: 0;
        height: 3;
        margin: 0 0 1 0;
        padding: 0 1;
        color: #f2f2f2;
        background: #30303a;
        border: tall #858591;
    }
    Button:hover {
        color: #ffffff;
        background: #484854;
        border: tall #d0d0da;
    }
    Button:focus {
        color: #ffffff;
        background: #51515f;
        border: tall #ffffff;
        text-style: bold;
    }
    Button.-primary {
        background: #41414d;
        border: tall #c0c0cc;
        text-style: bold;
    }
    Button.-error {
        background: #482b30;
        border: tall #b87982;
    }
    #log {
        height: 1fr;
        min-height: 5;
        border: round #666672;
        background: #0e0e12;
        color: #d8d8df;
        padding: 0 1;
    }
    .muted {
        color: #a7a7b2;
    }
    """

    BINDINGS = [
        ("q", "quit", "Salir"),
        ("escape", "focus_menu", "Menú"),
        ("tab", "focus_next", "Cambiar foco"),
        ("r", "refresh_view", "Actualizar"),
    ]

    def __init__(self):
        super().__init__()
        self.host = detect_host()
        self.backend = DistroBackend(self.host)
        self.config = load_config()
        self.distro = self.config.get("selected_distro", "")
        self.section = "Distros"

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Static("L I N U X   H U B     |     CLASSIC DARK", id="banner")
        with Horizontal(id="layout"):
            with Vertical(id="menu"):
                yield Label("▣  MENÚ PRINCIPAL", id="menu_heading")
                yield ListView(
                    *(ListItem(Label("  " + name)) for name in SECTIONS),
                    id="sections",
                )
                yield Static("↑ ↓ / toque: elegir\nEnter: abrir · Tab: foco", id="menu_hint")
            with Vertical(id="workspace"):
                yield Label("DISTROS", id="section_title")
                yield Static(SECTION_HELP["Distros"], id="section_help")
                yield Static(self.system_info(), id="host_info")
                with Horizontal(id="fields"):
                    yield Input(placeholder="Nombre de distribución o acción", id="primary")
                    yield Input(placeholder="Contraseña / confirmación", password=True, id="secret")
                    yield Input(placeholder="Paquetes separados por coma", id="packages")
                with Grid(id="actions"):
                    yield Button("Actualizar", id="refresh")
                    yield Button("Instalar", id="install", variant="primary")
                    yield Button("Eliminar", id="remove", variant="error")
                    yield Button("Backup", id="backup")
                    yield Button("Clonar", id="clone")
                    yield Button("CLI", id="cli")
                    yield Button("GUI", id="gui")
                    yield Button("Ejecutar", id="execute", variant="primary")
                yield RichLog(id="log", wrap=True, highlight=True, markup=True)
        yield Footer()

    def on_mount(self) -> None:
        self.write_log(f"Linux Hub {__version__} iniciado.")
        self.write_log(f"Sistema detectado: {self.backend.kind}.")
        self.configure_section("Distros")
        self.refresh_distros()

    def system_info(self) -> str:
        if psutil is not None:
            try:
                mem_percent = psutil.virtual_memory().percent
                cpu_percent = psutil.cpu_percent()
                metrics = f"CPU: {cpu_percent}% | RAM: {mem_percent}%"
            except Exception:
                metrics = "CPU/RAM: no disponibles"
        else:
            mem_percent = "N/D"
            try:
                values = {}
                with open("/proc/meminfo", encoding="utf-8") as info:
                    for line in info:
                        key, value = line.split(":", 1)
                        if key in ("MemTotal", "MemAvailable"):
                            values[key] = int(value.strip().split()[0])
                if values.get("MemTotal"):
                    used = values["MemTotal"] - values.get("MemAvailable", values["MemTotal"])
                    mem_percent = round(used * 100 / values["MemTotal"], 1)
            except (OSError, ValueError):
                pass
            try:
                cpu_percent = f"carga {os.getloadavg()[0]:.2f}"
            except (AttributeError, OSError):
                cpu_percent = "N/D"
            metrics = f"CPU: {cpu_percent} | RAM: {mem_percent}%"

        return (
            f"HOST  {self.host.system} / {self.host.machine}   |   USUARIO  {self.host.user}   |   "
            f"ROOT  {'Sí' if self.host.elevated else 'No'}\n"
            f"BACKEND  {self.backend.kind}   |   {metrics}\n"
            f"DISPLAY  {os.getenv('DISPLAY', 'no detectado')}   |   VERSIÓN  {__version__}"
        )

    def write_log(self, message: object) -> None:
        self.query_one("#log", RichLog).write(str(message))

    def primary(self) -> str:
        return self.query_one("#primary", Input).value.strip()

    def distro_name(self) -> str:
        return self.primary() or self.distro

    def backend_ready(self) -> bool:
        missing = host_tool_status(self.backend)
        if missing:
            self.write_log("Faltan herramientas: " + ", ".join(missing) + ". Abre Herramientas.")
            return False
        return True

    def set_visible(self, selector: str, visible: bool) -> None:
        self.query_one(selector).styles.display = "block" if visible else "none"

    def configure_section(self, section: str) -> None:
        self.section = section
        self.query_one("#section_title", Label).update("▣  " + section.upper())
        self.query_one("#section_help", Static).update(SECTION_HELP[section])

        primary = self.query_one("#primary", Input)
        secret = self.query_one("#secret", Input)
        packages = self.query_one("#packages", Input)
        primary.value = ""
        secret.value = ""
        packages.value = ""

        primary_prompts = {
            "Distros": "Nombre de distro (Debian, Ubuntu...)",
            "Herramientas": "Herramienta (proot-distro / systemd-container / wsl)",
            "Login": "Distro seleccionada (vacío = actual)",
            "Users": "Nombre del nuevo usuario",
            "Apps": "Distro seleccionada (vacío = actual)",
            "Complementos": "REPAIR-DPKG o CLEAN",
            "Lenguaje": "Idioma: es, en o pt",
            "About": "Información del sistema",
            "Uninstall / Update": "Escribe UPDATE o REMOVE-CONFIG",
            "Exit": "Cerrar Linux Hub",
        }
        primary.placeholder = primary_prompts[section]
        self.set_visible("#fields", section not in ("About", "Exit"))
        self.set_visible("#host_info", section == "About")
        self.set_visible("#primary", section != "About")
        self.set_visible("#secret", section in ("Users", "Uninstall / Update"))
        self.set_visible("#packages", section == "Apps")

        visibility = {
            "#refresh": section in ("Distros", "About"),
            "#install": section == "Distros",
            "#remove": section == "Distros",
            "#backup": section == "Distros",
            "#clone": section == "Distros",
            "#cli": section == "Login",
            "#gui": section == "Login",
            "#execute": section in ("Herramientas", "Users", "Apps", "Complementos", "Lenguaje", "Uninstall / Update"),
        }
        for selector, visible in visibility.items():
            self.set_visible(selector, visible)

        if section in ("Distros", "Login", "Apps"):
            primary.value = self.distro

        if section == "About":
            self.query_one("#host_info", Static).update(self.system_info())
        self.write_log(f"Sección abierta: {section}.")

    def refresh_distros(self) -> None:
        try:
            missing = host_tool_status(self.backend)
            if missing:
                self.write_log("Backend bloqueado. Faltan: " + ", ".join(missing) + ". Entra en Herramientas.")
                return
            found = self.backend.available()
            self.write_log("Distribuciones instaladas: " + (", ".join(found) if found else "ninguna detectada"))
            if found and not self.distro:
                self.distro = found[0]
                self.config["selected_distro"] = self.distro
                save_config(self.config)
            if self.section == "Distros" and self.distro:
                self.query_one("#primary", Input).value = self.distro
        except Exception as exc:
            self.write_log(f"[red]No se pudo consultar el backend: {exc}[/red]")

    @on(ListView.Selected)
    def section_selected(self, event: ListView.Selected) -> None:
        index = event.list_view.index
        if index is None or not 0 <= index < len(SECTIONS):
            return
        section = SECTIONS[index]
        self.configure_section(section)
        if section == "Exit":
            self.exit()

    @on(Button.Pressed, "#refresh")
    def refresh_button(self) -> None:
        self.query_one("#host_info", Static).update(self.system_info())
        self.refresh_distros()

    @on(Button.Pressed, "#install")
    def install(self) -> None:
        try:
            if not self.backend_ready():
                return
            name = self.distro_name()
            match = next((item for item in DISTROS if item.lower() == name.lower()), None)
            if not match:
                raise ValueError("Selecciona: " + ", ".join(DISTROS))
            self.write_log(f"Instalando {match}; puede tardar varios minutos…")
            output = self.backend.install(match)
            self.distro = match
            self.config["selected_distro"] = match
            save_config(self.config)
            self.write_log(output or "Instalación terminada.")
            self.refresh_distros()
        except Exception as exc:
            self.write_log(f"[red]Instalación fallida: {exc}[/red]")

    @on(Button.Pressed, "#remove")
    def remove(self) -> None:
        name = self.distro_name()
        if not name:
            self.write_log("[red]Selecciona primero una distribución.[/red]")
            return
        self.config["pending_remove"] = name
        save_config(self.config)
        self.write_log(f"PELIGRO: escribe REMOVE:{name} en el campo principal y pulsa Ejecutar para confirmar.")

    @on(Button.Pressed, "#backup")
    def backup(self) -> None:
        try:
            if not self.backend_ready():
                return
            name = self.distro_name()
            if not name:
                raise ValueError("Selecciona primero una distribución.")
            path = Path.home() / "LinuxHubBackups" / (name + ".tar.gz")
            self.write_log("Creando copia de seguridad…")
            self.write_log("Backup guardado en: " + str(self.backend.backup(name, path)))
        except Exception as exc:
            self.write_log(f"[red]Backup fallido: {exc}[/red]")

    @on(Button.Pressed, "#clone")
    def clone(self) -> None:
        try:
            if not self.backend_ready():
                return
            target = self.primary()
            source = self.distro
            if not source:
                raise ValueError("No hay una distribución de origen seleccionada.")
            if not target or target == source:
                self.query_one("#primary", Input).value = ""
                self.query_one("#primary", Input).placeholder = "Nuevo nombre para la copia"
                self.write_log("Escribe un nombre distinto para la copia y pulsa Clonar otra vez.")
                return
            self.write_log(self.backend.clone(source, target))
            self.query_one("#primary", Input).placeholder = "Nombre de distro (Debian, Ubuntu...)"
            self.query_one("#primary", Input).value = source
            self.refresh_distros()
        except Exception as exc:
            self.write_log(f"[red]Clonado fallido: {exc}[/red]")

    def login(self, gui: bool) -> None:
        if not self.backend_ready():
            return
        name = self.distro_name()
        if not name:
            raise ValueError("Selecciona primero una distribución.")
        self.config["selected_distro"] = name
        save_config(self.config)
        self.write_log("Transfiriendo control a la sesión…")
        self.exit()
        self.backend.login(
            name,
            gui=gui,
            desktop=self.config.get("desktop", "xfce"),
            virgl=self.config.get("virgl", False),
        )

    @on(Button.Pressed, "#cli")
    def cli(self) -> None:
        try:
            self.login(False)
        except Exception as exc:
            self.write_log(f"[red]Login fallido: {exc}[/red]")

    @on(Button.Pressed, "#gui")
    def gui(self) -> None:
        try:
            self.login(True)
        except Exception as exc:
            self.write_log(f"[red]GUI fallida: {exc}[/red]")

    @on(Button.Pressed, "#execute")
    def execute(self) -> None:
        value = self.primary()
        try:
            if self.section == "Herramientas":
                tool = value.lower()
                result = install_host_tool(self.backend, tool)
                self.write_log(result or (tool + " instalado/verificado."))
                missing = host_tool_status(self.backend)
                if not missing:
                    self.write_log("Requisitos completos. Ya puedes entrar en Distros.")
                    self.refresh_distros()
                else:
                    self.write_log("Todavía faltan: " + ", ".join(missing))
            elif self.section == "Users":
                if not self.backend_ready():
                    return
                password = self.query_one("#secret", Input).value
                if not self.distro:
                    raise ValueError("Selecciona primero una distribución en Distros.")
                self.write_log(create_user(self.backend, self.distro, value, password, True))
                self.query_one("#secret", Input).value = ""
            elif self.section == "Apps":
                if not self.backend_ready():
                    return
                packages = [
                    item.strip().lower()
                    for item in self.query_one("#packages", Input).value.split(",")
                    if item.strip()
                ]
                self.write_log(install_packages(self.backend, value or self.distro, packages))
            elif self.section == "Lenguaje":
                if value not in ("es", "en", "pt"):
                    raise ValueError("Idiomas disponibles: es, en, pt.")
                self.config["language"] = value
                save_config(self.config)
                self.write_log("Idioma guardado. Se aplicará al reiniciar.")
            elif self.section == "Distros" and value.startswith("REMOVE:"):
                if not self.backend_ready():
                    return
                name = value[7:]
                if self.config.get("pending_remove") != name:
                    raise ValueError("Pulsa Eliminar antes de confirmar.")
                self.backend.remove(name)
                self.config.pop("pending_remove", None)
                save_config(self.config)
                self.distro = ""
                self.write_log(name + " eliminado.")
                self.refresh_distros()
            elif self.section == "Complementos":
                if not self.backend_ready():
                    return
                name = self.distro or value
                if not name:
                    raise ValueError("Selecciona primero una distribución.")
                if value.upper() == "REPAIR-DPKG":
                    self.write_log(distro_exec(self.backend, name, ["dpkg", "--configure", "-a"]))
                elif value.upper() == "CLEAN":
                    self.write_log(distro_exec(self.backend, name, ["sh", "-lc", "apt-get clean || dnf clean all || true"]))
                else:
                    self.write_log("Acciones disponibles: REPAIR-DPKG o CLEAN.")
            elif self.section == "Uninstall / Update":
                if value.upper() == "UPDATE":
                    self.write_log("Para actualizar: vuelve a ejecutar el instalador oficial desde main.")
                elif value.upper() == "REMOVE-CONFIG":
                    if self.query_one("#secret", Input).value != "CONFIRMAR":
                        raise ValueError("Escribe CONFIRMAR en el campo de confirmación.")
                    shutil.rmtree(APP_DIR)
                    self.write_log("Configuración local eliminada.")
                else:
                    self.write_log("Escribe UPDATE o REMOVE-CONFIG.")
            else:
                self.write_log("Esta sección no tiene una acción ejecutable.")
        except Exception as exc:
            self.write_log(f"[red]Error: {exc}[/red]")

    def action_focus_menu(self) -> None:
        self.query_one("#sections", ListView).focus()

    def action_refresh_view(self) -> None:
        self.query_one("#host_info", Static).update(self.system_info())
        if self.section == "Distros":
            self.refresh_distros()
        else:
            self.write_log("Vista actualizada.")
