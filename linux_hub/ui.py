from __future__ import annotations
import os, shutil, subprocess
from pathlib import Path
try:
    import psutil
except ImportError:  # psutil no está disponible en Android/Termux
    psutil = None
from textual import on
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, ListItem, ListView, RichLog, Static
from . import __version__
from .core import APP_DIR, DISTROS, DistroBackend, create_user, detect_host, install_packages, load_config, save_config, distro_exec, host_tool_status, install_host_tool

SECTIONS = ["Distros", "Herramientas", "Login", "Users", "Apps", "Complementos", "Lenguaje", "About", "Uninstall / Update", "Exit"]

class LinuxHub(App):
    TITLE = "LINUX HUB"
    CSS = """
    Screen { background: #080d18; color: #d8e5f5; }
    #banner { height: 5; border: round #00d9ff; color: #00e5ff; padding: 1 2; text-style: bold; }
    #layout { height: 1fr; }
    #menu { width: 25%; min-width: 19; border: round #23506c; margin: 1; padding: 1; }
    #workspace { width: 1fr; border: round #23506c; margin: 1; padding: 1 2; }
    #fields { height: auto; }
    #fields Input { margin: 0 1 1 0; }
    #actions { height: auto; }
    Button { margin: 0 1 1 0; background: #102b43; border: round #00a9c7; }
    Button:hover { background: #07566a; }
    ListView { background: transparent; }
    ListItem { padding: 1; }
    ListItem.--highlight { background: #12445a; color: white; }
    #log { height: 1fr; border: round #173c53; margin-top: 1; }
    .muted { color: #82a2bd; }
    """
    BINDINGS = [("q", "quit", "Salir"), ("escape", "focus_menu", "Menú"), ("tab", "focus_next", "Cambiar panel")]

    def __init__(self):
        super().__init__()
        self.host = detect_host()
        self.backend = DistroBackend(self.host)
        self.config = load_config()
        self.distro = self.config.get("selected_distro", "")
        self.section = "Distros"

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield Static(" L I N U X   H U B     //     UNIVERSAL DISTRO CONTROL", id="banner")
        with Horizontal(id="layout"):
            with Vertical(id="menu"):
                yield Label("◆  MENÚ PRINCIPAL")
                yield ListView(*(ListItem(Label("  "+name)) for name in SECTIONS), id="sections")
                yield Static("↑ ↓ navegar · Enter abrir\nTab cambiar panel · q salir", classes="muted")
            with Vertical(id="workspace"):
                yield Label("Estado del sistema", id="section_title")
                yield Static(self.system_info(), id="host_info")
                with Horizontal(id="fields"):
                    yield Input(placeholder="Distro / usuario / destino / acción", id="primary")
                    yield Input(placeholder="Contraseña / confirmación", password=True, id="secret")
                    yield Input(placeholder="Paquetes separados por coma", id="packages")
                with Horizontal(id="actions"):
                    yield Button("Actualizar", id="refresh")
                    yield Button("Instalar", id="install")
                    yield Button("Eliminar", id="remove", variant="error")
                    yield Button("Backup", id="backup")
                    yield Button("Clonar", id="clone")
                    yield Button("CLI", id="cli")
                    yield Button("GUI", id="gui")
                    yield Button("Ejecutar", id="execute", variant="primary")
                yield RichLog(id="log", wrap=True, highlight=True, markup=True)
        yield Footer()

    def on_mount(self):
        self.write_log("Inicializado. Backend detectado: "+self.backend.kind)
        self.refresh_distros()

    def system_info(self):
        if psutil is not None:
            mem_percent = psutil.virtual_memory().percent
            cpu_percent = psutil.cpu_percent()
            metrics = f"CPU: {cpu_percent}% | RAM: {mem_percent}%"
        else:
            # Termux/Android: obtener RAM desde /proc sin dependencias nativas.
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
                load = os.getloadavg()[0]
                cpu_percent = f"carga {load:.2f}"
            except (AttributeError, OSError):
                cpu_percent = "N/D"
            metrics = f"CPU: {cpu_percent} | RAM: {mem_percent}%"
        return (f"Host: {self.host.system} / {self.host.machine} | Usuario: {self.host.user} | "
                f"Elevado: {'sí' if self.host.elevated else 'no'}\n"
                f"Backend: {self.backend.kind} | {metrics}\n"
                f"DISPLAY: {os.getenv('DISPLAY','no detectado')} | Versión: {__version__}")
    def write_log(self, text):
        self.query_one("#log", RichLog).write(str(text))

    def primary(self):
        return self.query_one("#primary", Input).value.strip()

    def distro_name(self):
        return self.primary() or self.distro

    def backend_ready(self):
        missing = host_tool_status(self.backend)
        if missing:
            self.write_log("Faltan herramientas: " + ", ".join(missing) + ". Abre Herramientas antes de gestionar distribuciones.")
            return False
        return True

    def refresh_distros(self):
        try:
            missing = host_tool_status(self.backend)
            if missing:
                self.write_log("Backend bloqueado. Faltan: " + ", ".join(missing) + ". Entra en Herramientas.")
                return
            found=self.backend.available()
            self.write_log("Instaladas: "+(", ".join(found) if found else "ninguna detectada"))
            if found and not self.distro:
                self.distro=found[0]
                self.query_one("#primary", Input).value=self.distro
        except Exception as exc:
            self.write_log(f"[red]No se pudo consultar el backend: {exc}[/red]")

    @on(ListView.Selected)
    def section_selected(self, event):
        index=self.query_one("#sections", ListView).index or 0
        self.section=SECTIONS[index]
        self.query_one("#section_title", Label).update("◆  "+self.section)
        help_text={
          "Distros":"Instala distribuciones disponibles, consulta las instaladas, crea backups, clona o elimina.",
          "Herramientas":"Termux: escribe proot-distro. Linux: systemd-container (requiere root). Windows: wsl para verificar WSL. Pulsa Ejecutar.",
          "Login":"Indica la distro y usa CLI o GUI. En Termux se inicia PulseAudio/Termux:X11 si están instalados.",
          "Users":"Primer campo: nombre de usuario. Segundo campo: contraseña. Ejecutar crea usuario con grupo admin.",
          "Apps":"Paquetes permitidos: firefox, chromium, neovim, git, golang, python3, nodejs, vlc, gimp, synaptic.",
          "Complementos":"Acciones disponibles: REPAIR-DPKG, CLEAN. Se ejecutan dentro de la distro elegida.",
          "Lenguaje":"Escribe es, en o pt y pulsa Ejecutar para guardar el idioma en ~/.linux-launcher/config.json.",
          "About":f"Linux Hub {__version__} · Python + Textual · multiplataforma. Arquitectura: {self.host.machine}.",
          "Uninstall / Update":"UPDATE muestra instrucciones de actualización. REMOVE-CONFIG borra preferencias tras confirmación.",
          "Exit":"Pulsa q para cerrar de forma segura."
        }
        self.write_log(help_text[self.section])
        if self.section=="Exit":
            self.exit()

    @on(Button.Pressed, "#refresh")
    def refresh_button(self):
        self.query_one("#host_info", Static).update(self.system_info())
        self.refresh_distros()

    @on(Button.Pressed, "#install")
    def install(self):
        try:
            if not self.backend_ready(): return
            name=self.distro_name()
            if name not in DISTROS: raise ValueError("Selecciona: "+", ".join(DISTROS))
            self.write_log(f"Instalando {name}; el proceso puede tardar…")
            output=self.backend.install(name)
            self.distro=name
            self.config["selected_distro"]=name
            save_config(self.config)
            self.write_log(output or "Instalación terminada.")
            self.refresh_distros()
        except Exception as exc: self.write_log(f"[red]Instalación fallida: {exc}[/red]")

    @on(Button.Pressed, "#remove")
    def remove(self):
        name=self.distro_name()
        self.config["pending_remove"]=name
        save_config(self.config)
        self.write_log(f"PELIGRO: escribe REMOVE:{name} en el primer campo y pulsa Ejecutar para confirmar.")

    @on(Button.Pressed, "#backup")
    def backup(self):
        try:
            if not self.backend_ready(): return
            name=self.distro_name()
            path=Path.home()/"LinuxHubBackups"/(name+".tar.gz")
            self.write_log("Creando backup… "+str(self.backend.backup(name,path)))
        except Exception as exc: self.write_log(f"[red]Backup fallido: {exc}[/red]")

    @on(Button.Pressed, "#clone")
    def clone(self):
        try:
            if not self.backend_ready(): return
            target=self.primary()
            source=self.distro or target
            self.write_log(self.backend.clone(source,target))
            self.refresh_distros()
        except Exception as exc: self.write_log(f"[red]Clonado fallido: {exc}[/red]")

    def login(self, gui):
        if not self.backend_ready(): return
        name=self.distro_name()
        self.config["selected_distro"]=name
        save_config(self.config)
        self.write_log("Transfiriendo control a la sesión…")
        self.exit()
        self.backend.login(name,gui=gui,desktop=self.config.get("desktop","xfce"),virgl=self.config.get("virgl",False))

    @on(Button.Pressed, "#cli")
    def cli(self): 
        try: self.write_login(False)
        except Exception as exc: self.write_log(f"[red]Login fallido: {exc}[/red]")

    @on(Button.Pressed, "#gui")
    def gui(self):
        try: self.write_login(True)
        except Exception as exc: self.write_log(f"[red]GUI fallida: {exc}[/red]")

    @on(Button.Pressed, "#execute")
    def execute(self):
        value=self.primary()
        try:
            if self.section=="Herramientas":
                tool = value.strip().lower()
                result = install_host_tool(self.backend, tool)
                self.write_log(result or (tool + " instalado/verificado."))
                missing = host_tool_status(self.backend)
                if not missing:
                    self.write_log("Requisitos completos. Ya puedes entrar en Distros.")
                    self.refresh_distros()
                else:
                    self.write_log("Todavía faltan: " + ", ".join(missing))
            elif self.section=="Users":
                password=self.query_one("#secret",Input).value
                self.write_log(create_user(self.backend,self.distro or value,value,password,True))
                self.query_one("#secret",Input).value=""
            elif self.section=="Apps":
                if not self.backend_ready(): return
                packages=[x.strip().lower() for x in self.query_one("#packages",Input).value.split(",") if x.strip()]
                self.write_log(install_packages(self.backend,self.distro or value,packages))
            elif self.section=="Lenguaje":
                if value not in ("es","en","pt"): raise ValueError("Idiomas: es, en, pt")
                self.config["language"]=value
                save_config(self.config)
                self.write_log("Idioma guardado. Se aplicará al reiniciar.")
            elif self.section=="Distros" and value.startswith("REMOVE:"):
                if not self.backend_ready(): return
                name=value[7:]
                if self.config.get("pending_remove")!=name: raise ValueError("Pulsa Eliminar antes de confirmar.")
                self.backend.remove(name)
                self.config.pop("pending_remove",None)
                save_config(self.config)
                self.write_log(name+" eliminado.")
                self.refresh_distros()
            elif self.section=="Complementos":
                if not self.backend_ready(): return
                name=self.distro or value
                if value.upper()=="REPAIR-DPKG":
                    self.write_log(distro_exec(self.backend,name,["dpkg","--configure","-a"]))
                elif value.upper()=="CLEAN":
                    self.write_log(distro_exec(self.backend,name,["sh","-lc","apt-get clean || dnf clean all || true"]))
                else: self.write_log("Acciones: REPAIR-DPKG o CLEAN.")
            elif self.section=="Uninstall / Update":
                if value.upper()=="UPDATE":
                    self.write_log("Actualización: ejecuta git pull en el clon del proyecto y luego pip install --user -e .")
                elif value.upper()=="REMOVE-CONFIG":
                    if self.query_one("#secret",Input).value!="CONFIRMAR": raise ValueError("Escribe CONFIRMAR en el campo contraseña.")
                    shutil.rmtree(APP_DIR)
                    self.write_log("Configuración eliminada.")
                else: self.write_log("Escribe UPDATE o REMOVE-CONFIG.")
            else: self.write_log("No hay una acción ejecutable para esta sección.")
        except Exception as exc: self.write_log(f"[red]Error: {exc}[/red]")

    def action_focus_menu(self):
        self.query_one("#sections",ListView).focus()
