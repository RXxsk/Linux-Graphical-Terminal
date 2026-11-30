from __future__ import annotations

import os
import shutil
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None

from textual import on
from textual.app import App, ComposeResult
from textual.containers import Grid, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Label, Static

from . import __version__
from .core import (
    APP_DIR, DISTROS, DistroBackend, create_user, detect_host, distro_exec,
    host_tool_status, install_host_tool, install_packages, load_config, save_config,
)

SECTIONS = [
    "Distros", "Herramientas", "Login", "Users", "Apps",
    "Complementos", "Lenguaje", "About", "Uninstall / Update",
]

SECTION_HELP = {
    "Distros": "Instala y administra tus distribuciones Linux.",
    "Herramientas": "Prepara las herramientas que necesita tu sistema para funcionar.",
    "Login": "Entra a tu distribución en modo consola o inicia su escritorio gráfico.",
    "Users": "Crea usuarios dentro de la distribución seleccionada y configura sus permisos.",
    "Apps": "Instala aplicaciones del catálogo disponible en tu distribución.",
    "Complementos": "Realiza mantenimiento y limpieza de tu distribución.",
    "Lenguaje": "Selecciona el idioma de la interfaz de Linux Hub.",
    "About": "Información de Linux Hub y del sistema anfitrión.",
    "Uninstall / Update": "Actualiza Linux Hub o elimina su configuración local.",
}

PAGE_CSS = """
Screen { background: #10131b; color: #e8edf7; }
Header { background: #202a3b; color: #ffffff; }
Footer { background: #202a3b; color: #d9e2f2; }
#page { height: 1fr; padding: 1 2; }
#page_title { height: auto; min-height: 2; color: #ffffff; text-style: bold; padding: 1 0; }
#page_description { height: auto; color: #b8c5d9; padding-bottom: 1; }
.panel { height: auto; border: round #52627b; background: #192233; padding: 1 2; margin: 1 0; }
.panel_title { color: #dce8ff; text-style: bold; padding-bottom: 1; }
.field_label { color: #c9d7ec; padding-top: 1; }
Input { width: 100%; background: #0e1726; color: #ffffff; border: round #647894; margin: 0 0 1 0; }
Input:focus { border: round #b7d2ff; }
.actions { height: auto; grid-columns: 1fr 1fr; grid-gutter: 1 1; margin: 1 0; }
.actions Button { width: 100%; min-width: 0; height: 3; background: #293a54; color: #ffffff; border: round #7186a6; }
Button:hover { background: #3b5275; }
Button.-primary { background: #315b91; border: round #a8caff; text-style: bold; }
Button.-error { background: #673b46; border: round #bd7d8b; }
#status { height: auto; min-height: 3; border: round #52627b; background: #111b2a; color: #dce8ff; padding: 1 2; margin-top: 1; }
#back { width: 20; margin-bottom: 1; }
#dashboard { height: 1fr; padding: 1 2; }
#brand { height: auto; padding: 1 0; color: #ffffff; text-style: bold; }
#tagline { height: auto; color: #b8c5d9; padding-bottom: 1; }
#cards { height: 1fr; grid-columns: 1fr 1fr; grid-gutter: 1 2; }
#cards Button { width: 100%; height: 4; background: #1b293d; border: round #526b8d; color: #f3f7ff; text-style: bold; }
#cards Button:hover { background: #304767; border: round #c2d8f7; }
#dashboard_info { height: auto; color: #aebdd2; padding-top: 1; }
"""

class Dashboard(Screen):
    CSS = PAGE_CSS

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="dashboard"):
            yield Static("LINUX HUB", id="brand")
            yield Static("Centro de control · Selecciona una sección para abrir su página", id="tagline")
            with Grid(id="cards"):
                for section in SECTIONS:
                    yield Button(section, id="open-" + section.lower().replace(" ", "-").replace("/", ""), classes="section-button")
            yield Button("Salir de Linux Hub", id="open-exit", variant="error")
            yield Static("Cada sección tiene su propia pantalla y controles.", id="dashboard_info")
        yield Footer()

    @on(Button.Pressed, ".section-button")
    def open_section(self, event: Button.Pressed) -> None:
        button_id = event.button.id or ""
        section = next((s for s in SECTIONS if button_id == "open-" + s.lower().replace(" ", "-").replace("/", "")), None)
        if section:
            self.app.push_screen(SectionPage(section))

    @on(Button.Pressed, "#open-exit")
    def exit_app(self) -> None:
        self.app.exit()


class SectionPage(Screen):
    CSS = PAGE_CSS

    def __init__(self, section: str):
        super().__init__()
        self.section = section
        self.host = detect_host()
        self.backend = DistroBackend(self.host)
        self.config = load_config()
        self.distro = self.config.get("selected_distro", "")

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="page"):
            yield Button("←  Menú principal", id="back")
            yield Label(self.section.upper(), id="page_title")
            yield Static(SECTION_HELP[self.section], id="page_description")
            if self.section == "Distros":
                yield from self.distros_page()
            elif self.section == "Herramientas":
                yield from self.tools_page()
            elif self.section == "Login":
                yield from self.login_page()
            elif self.section == "Users":
                yield from self.users_page()
            elif self.section == "Apps":
                yield from self.apps_page()
            elif self.section == "Complementos":
                yield from self.addons_page()
            elif self.section == "Lenguaje":
                yield from self.language_page()
            elif self.section == "About":
                yield from self.about_page()
            elif self.section == "Uninstall / Update":
                yield from self.update_page()
            yield Static("Listo. Selecciona una acción.", id="status")
        yield Footer()

    def field(self, caption: str, widget_id: str, placeholder: str = "", password: bool = False):
        yield Label(caption, classes="field_label")
        yield Input(value=self.distro if widget_id == "distro" else "", placeholder=placeholder, password=password, id=widget_id)

    def actions(self, buttons):
        with Grid(classes="actions"):
            for title, button_id, variant in buttons:
                if variant:
                    yield Button(title, id=button_id, variant=variant)
                else:
                    yield Button(title, id=button_id)

    def panel(self, heading: str):
        yield Label(heading, classes="panel_title")

    def distros_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Distribuciones")
            yield Static("Consulta las distribuciones instaladas o selecciona una para administrarla.")
            yield from self.field("Nombre de distribución", "distro", "Ej. Debian, Ubuntu, Kali")
            yield from self.actions([
                ("Ver instaladas", "list-distros", "primary"),
                ("Instalar", "install-distro", ""),
                ("Crear copia", "backup-distro", ""),
                ("Clonar", "clone-distro", ""),
                ("Eliminar", "remove-distro", "error"),
            ])
            yield Label("Nuevo nombre para clonar", classes="field_label")
            yield Input(placeholder="Nombre de destino", id="clone-name")
            yield Label("Confirmación para eliminar", classes="field_label")
            yield Input(placeholder="Escribe ELIMINAR seguido del nombre", id="remove-confirm")

    def tools_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Herramientas del sistema")
            yield Static("Selecciona la herramienta que deseas instalar o verificar.")
            if self.backend.kind == "termux":
                yield Button("Instalar proot-distro", id="tool-proot", variant="primary")
            elif self.backend.kind == "linux":
                yield Button("Instalar systemd-container", id="tool-systemd", variant="primary")
            elif self.backend.kind == "wsl":
                yield Button("Verificar WSL", id="tool-wsl", variant="primary")
            yield Button("Verificar requisitos", id="tool-check")

    def login_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Iniciar distribución")
            yield from self.field("Distribución", "distro", "Selecciona o escribe el nombre")
            yield from self.actions([
                ("Abrir terminal", "login-cli", "primary"),
                ("Iniciar escritorio gráfico", "login-gui", ""),
            ])
            yield Label("Escritorio", classes="field_label")
            yield Input(value=self.config.get("desktop", "xfce"), placeholder="xfce", id="desktop")

    def users_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Crear usuario")
            yield from self.field("Nombre de usuario", "username", "Ej. usuario")
            yield from self.field("Contraseña", "password", "Contraseña nueva", True)
            yield from self.field("Distribución", "distro", "Distribución seleccionada")

            yield Button("Crear usuario administrador", id="create-user", variant="primary")

    def apps_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Catálogo de aplicaciones")
            yield from self.field("Distribución", "distro", "Distribución seleccionada")
            yield Label("Paquetes (separados por comas)", classes="field_label")
            yield Input(placeholder="git, python3, neovim", id="packages")
            yield Static("Catálogo permitido: Firefox, Chromium, Neovim, Git, Go, Python, Node.js, VLC, GIMP y más.")
            yield Button("Instalar aplicaciones", id="install-apps", variant="primary")

    def addons_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Mantenimiento")
            yield from self.field("Distribución", "distro", "Distribución seleccionada")
            yield from self.actions([
                ("Reparar paquetes dpkg", "repair-dpkg", "primary"),
                ("Limpiar caché", "clean-cache", ""),
            ])

    def language_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Idioma de la interfaz")
            yield Static("Selecciona el idioma que se guardará para Linux Hub.")
            yield from self.actions([
                ("Español", "lang-es", "primary"),
                ("English", "lang-en", ""),
                ("Português", "lang-pt", ""),
            ])

    def about_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Información")
            yield Static(self.system_info(), id="about-info")
            yield Static(f"Linux Hub · versión {__version__}")

    def update_page(self):
        with Vertical(classes="panel"):
            yield from self.panel("Mantenimiento de Linux Hub")
            yield Static("Actualiza ejecutando de nuevo el instalador oficial. La configuración local se puede eliminar por separado.")
            yield Button("Mostrar instrucciones de actualización", id="update-info", variant="primary")
            yield Label("Para eliminar la configuración escribe ELIMINAR en la confirmación.", classes="field_label")
            yield Input(placeholder="Escribe ELIMINAR", id="confirm-remove")
            yield Button("Eliminar configuración local", id="remove-config", variant="error")

    def status(self, message: str, error: bool = False) -> None:
        widget = self.query_one("#status", Static)
        widget.update(("Error: " if error else "") + message)
        widget.styles.color = "#ffb8c2" if error else "#dce8ff"

    def input_value(self, selector: str) -> str:
        return self.query_one("#" + selector, Input).value.strip()

    def system_info(self) -> str:
        if psutil is not None:
            try:
                metrics = f"CPU: {psutil.cpu_percent()}% · RAM: {psutil.virtual_memory().percent}%"
            except Exception:
                metrics = "CPU/RAM: no disponibles"
        else:
            metrics = "Métricas CPU/RAM: no disponibles"
        return (
            f"Sistema: {self.host.system} · Arquitectura: {self.host.machine}\n"
            f"Usuario: {self.host.user} · Privilegios elevados: {'Sí' if self.host.elevated else 'No'}\n"
            f"Backend: {self.backend.kind} · {metrics}\n"
            f"Termux: {'Sí' if self.host.termux else 'No'} · WSL: {'Sí' if self.host.wsl else 'No'}"
        )

    def ensure_backend(self) -> bool:
        missing = host_tool_status(self.backend)
        if missing:
            self.status("Faltan requisitos: " + ", ".join(missing) + ". Abre Herramientas.", True)
            return False
        return True

    @on(Button.Pressed, "#back")
    def back(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#list-distros")
    def list_distros(self) -> None:
        try:
            if not self.ensure_backend():
                return
            found = self.backend.available()
            self.status("Distribuciones instaladas: " + (", ".join(found) if found else "No se encontraron distribuciones."))
            if found and not self.distro:
                self.distro = found[0]
                self.config["selected_distro"] = self.distro
                save_config(self.config)
                self.query_one("#distro", Input).value = self.distro
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#install-distro")
    def install_distro(self) -> None:
        try:
            if not self.ensure_backend():
                return
            name = self.input_value("distro")
            match = next((item for item in DISTROS if item.lower() == name.lower()), None)
            if not match:
                raise ValueError("Elige una distribución compatible: " + ", ".join(DISTROS))
            self.status("Instalando " + match + ". Esto puede tardar varios minutos…")
            self.backend.install(match)
            self.distro = match
            self.config["selected_distro"] = match
            save_config(self.config)
            self.status(match + " se instaló correctamente.")
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#remove-distro")
    def remove_distro(self) -> None:
        try:
            if not self.ensure_backend():
                return
            name = self.input_value("distro")
            if not name:
                raise ValueError("Selecciona una distribución.")
            if self.input_value("remove-confirm") != "ELIMINAR " + name:
                raise ValueError("Para confirmar, escribe exactamente: ELIMINAR " + name)
            self.status("Eliminando " + name + "…")
            self.backend.remove(name)
            self.distro = ""
            self.config.pop("selected_distro", None)
            save_config(self.config)
            self.status(name + " se eliminó.")
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#backup-distro")
    def backup_distro(self) -> None:
        try:
            if not self.ensure_backend():
                return
            name = self.input_value("distro")
            if not name:
                raise ValueError("Selecciona una distribución.")
            destination = Path.home() / "LinuxHubBackups" / (name + ".tar.gz")
            self.status("Creando copia de seguridad…")
            saved = self.backend.backup(name, destination)
            self.status("Copia guardada en: " + str(saved))
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#clone-distro")
    def clone_distro(self) -> None:
        try:
            if not self.ensure_backend():
                return
            source = self.input_value("distro")
            target = self.input_value("clone-name")
            if not source or not target:
                raise ValueError("Indica la distribución de origen y el nuevo nombre.")
            self.status("Clonando distribución…")
            self.status(self.backend.clone(source, target))
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#tool-proot")
    def tool_proot(self) -> None:
        self.install_tool("proot-distro")

    @on(Button.Pressed, "#tool-systemd")
    def tool_systemd(self) -> None:
        self.install_tool("systemd-container")

    def install_tool(self, name: str) -> None:
        try:
            self.status("Instalando o verificando " + name + "…")
            result = install_host_tool(self.backend, name)
            self.status(result or name + " está listo.")
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#tool-wsl")
    def tool_wsl(self) -> None:
        self.install_tool("wsl")

    @on(Button.Pressed, "#tool-check")
    def tool_check(self) -> None:
        missing = host_tool_status(self.backend)
        self.status("Todos los requisitos están disponibles." if not missing else "Faltan: " + ", ".join(missing), bool(missing))

    @on(Button.Pressed, "#login-cli")
    def login_cli(self) -> None:
        self.start_login(False)

    @on(Button.Pressed, "#login-gui")
    def login_gui(self) -> None:
        self.start_login(True)

    def start_login(self, gui: bool) -> None:
        try:
            if not self.ensure_backend():
                return
            name = self.input_value("distro")
            if not name:
                raise ValueError("Indica la distribución.")
            self.config["selected_distro"] = name
            self.config["desktop"] = self.input_value("desktop") or "xfce"
            save_config(self.config)
            self.status("Iniciando sesión…")
            self.app.exit()
            self.backend.login(name, gui=gui, desktop=self.config["desktop"], virgl=self.config.get("virgl", False))
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#create-user")
    def create_user_action(self) -> None:
        try:
            if not self.ensure_backend():
                return
            distro = self.input_value("distro") or self.distro
            if not distro:
                raise ValueError("Selecciona una distribución en Distros.")
            result = create_user(self.backend, distro, self.input_value("username"), self.input_value("password"), True)
            self.query_one("#password", Input).value = ""
            self.status(result)
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#install-apps")
    def install_apps_action(self) -> None:
        try:
            if not self.ensure_backend():
                return
            distro = self.input_value("distro") or self.distro
            if not distro:
                raise ValueError("Selecciona una distribución en Distros.")
            packages = [x.strip().lower() for x in self.input_value("packages").split(",") if x.strip()]
            result = install_packages(self.backend, distro, packages)
            self.status(result or "Aplicaciones instaladas correctamente.")
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#repair-dpkg")
    def repair_dpkg(self) -> None:
        self.run_addon("dpkg", ["dpkg", "--configure", "-a"])

    @on(Button.Pressed, "#clean-cache")
    def clean_cache(self) -> None:
        self.run_addon("clean", ["sh", "-lc", "apt-get clean || dnf clean all || true"])

    def run_addon(self, label: str, command: list[str]) -> None:
        try:
            if not self.ensure_backend():
                return
            distro = self.input_value("distro") or self.distro
            if not distro:
                raise ValueError("Selecciona una distribución.")
            self.status("Ejecutando mantenimiento…")
            result = distro_exec(self.backend, distro, command)
            self.status(result or "Tarea completada: " + label)
        except Exception as exc:
            self.status(str(exc), True)

    @on(Button.Pressed, "#lang-es")
    def language_es(self) -> None:
        self.set_language("es", "Español")

    @on(Button.Pressed, "#lang-en")
    def language_en(self) -> None:
        self.set_language("en", "English")

    @on(Button.Pressed, "#lang-pt")
    def language_pt(self) -> None:
        self.set_language("pt", "Português")

    def set_language(self, code: str, label: str) -> None:
        self.config["language"] = code
        save_config(self.config)
        self.status("Idioma guardado: " + label + ". Se aplicará al reiniciar.")

    @on(Button.Pressed, "#update-info")
    def update_info(self) -> None:
        self.status("Cierra Linux Hub y vuelve a ejecutar el instalador oficial para obtener la última versión.")

    @on(Button.Pressed, "#remove-config")
    def remove_config(self) -> None:
        if self.input_value("confirm-remove") != "ELIMINAR":
            self.status("Escribe ELIMINAR en el campo de confirmación.", True)
            return
        try:
            if APP_DIR.exists():
                shutil.rmtree(APP_DIR)
            self.status("Configuración local eliminada.")
        except Exception as exc:
            self.status(str(exc), True)


class LinuxHub(App):
    TITLE = "LINUX HUB"
    SUB_TITLE = "Centro de control"
    CSS = PAGE_CSS
    BINDINGS = [("q", "quit", "Salir"), ("escape", "back", "Menú")]

    def on_mount(self) -> None:
        self.switch_screen(Dashboard())

    def action_back(self) -> None:
        if len(self.screen_stack) > 1:
            self.pop_screen()
