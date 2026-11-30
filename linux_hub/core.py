from __future__ import annotations
import json, os, platform, shutil, subprocess, tarfile, tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

APP_DIR = Path.home()/".linux-launcher"
CONFIG_FILE = APP_DIR/"config.json"
DISTROS = ("Debian","Ubuntu","Kali","Arch","Alpine","Fedora")

@dataclass
class Host:
    system:str
    machine:str
    user:str
    elevated:bool
    termux:bool
    wsl:bool

def detect_host():
    system=platform.system()
    termux="com.termux" in os.environ.get("PREFIX","") or bool(os.environ.get("TERMUX_VERSION"))
    wsl="microsoft" in platform.release().lower() or bool(os.environ.get("WSL_DISTRO_NAME"))
    elevated=(hasattr(os,"geteuid") and os.geteuid()==0) or (system=="Windows" and os.environ.get("USERNAME","").lower()=="administrator")
    return Host(system,platform.machine().lower(),os.environ.get("USER") or os.environ.get("USERNAME") or "unknown",elevated,termux,wsl)

def run(command:Sequence[str],check=True,timeout=None,input_text=None):
    return subprocess.run(list(command),text=True,input=input_text,capture_output=True,check=check,timeout=timeout)

def command_exists(name): return shutil.which(name) is not None

def load_config():
    APP_DIR.mkdir(parents=True,exist_ok=True)
    default={"language":"es","selected_distro":"","desktop":"xfce","virgl":False}
    try: return {**default,**json.loads(CONFIG_FILE.read_text(encoding="utf-8"))}
    except (OSError,json.JSONDecodeError): return default

def save_config(config):
    APP_DIR.mkdir(parents=True,exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    try: CONFIG_FILE.chmod(0o600)
    except OSError: pass

class DistroBackend:
    def __init__(self,host=None): self.host=host or detect_host()
    @property
    def kind(self):
        if self.host.termux: return "termux"
        if self.host.system=="Windows" or self.host.wsl: return "wsl"
        if self.host.system=="Linux": return "linux"
        return "unsupported"
    def available(self):
        if self.kind=="termux" and command_exists("proot-distro"):
            p=run(["proot-distro","list"],check=False)
            return [x.strip().lstrip("* ").split()[0] for x in p.stdout.splitlines() if x.strip() and not x.lower().startswith(("available","installed","warning"))]
        if self.kind=="wsl" and command_exists("wsl.exe"):
            p=run(["wsl.exe","--list","--quiet"],check=False)
            return [x.replace("\x00","").strip() for x in p.stdout.splitlines() if x.replace("\x00","").strip()]
        root=Path("/var/lib/machines")
        return [p.name for p in root.iterdir() if p.is_dir()] if self.kind=="linux" and root.exists() else []
    def install(self,distro):
        key=distro.lower()
        if key not in {x.lower() for x in DISTROS}: raise ValueError("Distribución no soportada.")
        if self.kind=="termux":
            if not command_exists("proot-distro"): raise RuntimeError("Instala proot-distro desde Termux.")
            return run(["proot-distro","install",key],timeout=7200).stdout
        if self.kind=="wsl":
            if not command_exists("wsl.exe"): raise RuntimeError("No se encontró wsl.exe.")
            return run(["wsl.exe","--install","-d",distro],timeout=7200).stdout
        raise RuntimeError("Linux nativo: registra primero un rootfs en /var/lib/machines con systemd-nspawn.")
    def remove(self,distro):
        if self.kind=="termux": return run(["proot-distro","remove",distro.lower()],timeout=1800).stdout
        if self.kind=="wsl": return run(["wsl.exe","--unregister",distro],timeout=1800).stdout
        target=Path("/var/lib/machines")/distro
        if self.kind!="linux" or not self.host.elevated: raise PermissionError("Eliminar contenedores Linux requiere root.")
        if not target.is_dir(): raise FileNotFoundError(target)
        shutil.rmtree(target); return f"{distro} eliminado."
    def login(self,distro,gui=False,desktop="xfce",virgl=False):
        if self.kind=="termux":
            if gui:
                if command_exists("pulseaudio"): run(["pulseaudio","--start"],check=False)
                if command_exists("termux-x11"): subprocess.Popen(["termux-x11",":0"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                if virgl and command_exists("virgl_test_server"): subprocess.Popen(["virgl_test_server"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                cmd=["proot-distro","login",distro.lower(),"--","bash","-lc",f"export DISPLAY=:0 PULSE_SERVER=127.0.0.1; {desktop}-session"]
            else: cmd=["proot-distro","login",distro.lower()]
        elif self.kind=="wsl":
            cmd=["wsl.exe","-d",distro]
            if gui: cmd += ["--","bash","-lc",f"{desktop}-session"]
        elif self.kind=="linux": cmd=["machinectl","shell",f"root@{distro}"]
        else: raise RuntimeError("Backend no compatible.")
        os.execvp(cmd[0],cmd)
    def backup(self,distro,destination):
        destination=Path(destination); destination.parent.mkdir(parents=True,exist_ok=True)
        if self.kind=="termux": run(["proot-distro","backup",distro.lower(),"--output",str(destination)],timeout=7200)
        elif self.kind=="wsl":
            p=run(["wsl.exe","--export",distro,str(destination)],check=False,timeout=7200)
            if p.returncode: destination.unlink(missing_ok=True); raise RuntimeError(p.stderr or p.stdout)
        elif self.kind=="linux":
            source=Path("/var/lib/machines")/distro
            if not source.is_dir(): raise FileNotFoundError(source)
            with tarfile.open(destination,"w:gz") as tar: tar.add(source,arcname=distro)
        else: raise RuntimeError("Backend no compatible.")
        return destination
    def clone(self,source,target):
        if not target or target==source: raise ValueError("El nombre de destino debe ser distinto.")
        if self.kind=="termux":
            with tempfile.TemporaryDirectory() as tmp:
                archive=Path(tmp)/"clone.tar.gz"; self.backup(source,archive)
                run(["proot-distro","restore","--override-alias",target.lower(),str(archive)],timeout=7200)
        elif self.kind=="wsl":
            with tempfile.TemporaryDirectory() as tmp:
                archive=Path(tmp)/"clone.tar"; run(["wsl.exe","--export",source,str(archive)],timeout=7200)
                location=Path.home()/"LinuxHub"/target; location.mkdir(parents=True,exist_ok=True)
                run(["wsl.exe","--import",target,str(location),str(archive)],timeout=7200)
        else: raise RuntimeError("Clonado implementado para Termux y WSL.")
        return f"{source} clonado como {target}."

def distro_exec(backend,distro,command,input_text=None):
    if backend.kind=="termux": args=["proot-distro","login",distro.lower(),"--",*command]
    elif backend.kind=="wsl": args=["wsl.exe","-d",distro,"--",*command]
    elif backend.kind=="linux": args=["machinectl","shell",f"root@{distro}","/usr/bin/env",*command]
    else: raise RuntimeError("Backend no compatible.")
    return run(args,input_text=input_text,timeout=3600).stdout

HOST_TOOLS = {
    "termux": ("proot-distro",),
    "linux": ("machinectl", "systemd-nspawn"),
    "wsl": ("wsl.exe",),
}

def host_tool_status(backend):
    return [name for name in HOST_TOOLS.get(backend.kind, ()) if not command_exists(name)]

def install_host_tool(backend, tool_name):
    if backend.kind == "termux" and tool_name == "proot-distro":
        if not command_exists("pkg"):
            raise RuntimeError("No se encontró pkg; instala desde Termux.")
        return run(["pkg", "install", "-y", "proot-distro"], timeout=3600).stdout
    if backend.kind == "linux" and tool_name == "systemd-container":
        if not backend.host.elevated:
            raise PermissionError("Ejecuta Linux Hub como root para instalar systemd-container.")
        if command_exists("apt-get"):
            run(["apt-get", "update"], timeout=1800)
            return run(["apt-get", "install", "-y", "systemd-container"], timeout=3600).stdout
        if command_exists("dnf"):
            return run(["dnf", "install", "-y", "systemd-container"], timeout=3600).stdout
        if command_exists("pacman"):
            return run(["pacman", "-S", "--noconfirm", "systemd"], timeout=3600).stdout
        if command_exists("apk"):
            return run(["apk", "add", "systemd"], timeout=3600).stdout
        raise RuntimeError("No se reconoce un gestor de paquetes compatible.")
    if backend.kind == "wsl" and tool_name == "wsl":
        if not command_exists("wsl.exe"):
            raise RuntimeError("WSL no está instalado. Ejecuta 'wsl --install' desde PowerShell como administrador.")
        return run(["wsl.exe", "--status"], check=False, timeout=120).stdout or "WSL disponible."
    raise ValueError("Herramienta no admitida para este sistema.")

def install_packages(backend,distro,packages):
    allowed={"firefox","chromium","neovim","git","golang","python3","nodejs","vlc","gimp","synaptic","plank","mesa-utils","fonts-inter"}
    if not packages or any(p not in allowed for p in packages): raise ValueError("Paquete fuera del catálogo permitido.")
    for manager in ("nala","apt-get","pacman","dnf","apk"):
        try: distro_exec(backend,distro,["sh","-lc",f"command -v {manager}"]); break
        except (subprocess.CalledProcessError,RuntimeError): continue
    else: raise RuntimeError("No se detectó un gestor de paquetes.")
    if manager in ("nala","apt-get"): cmd=["sh","-lc","apt-get update && "+manager+" install -y "+" ".join(packages)]
    elif manager=="pacman": cmd=["pacman","-S","--noconfirm",*packages]
    elif manager=="dnf": cmd=["dnf","install","-y",*packages]
    else: cmd=["apk","add",*packages]
    return distro_exec(backend,distro,cmd)

def create_user(backend,distro,username,password,admin=True):
    if not username.isidentifier() or not password: raise ValueError("Usuario o contraseña no válidos.")
    distro_exec(backend,distro,["useradd","-m","-s","/bin/bash",username])
    distro_exec(backend,distro,["chpasswd"],input_text=f"{username}:{password}\n")
    if admin:
        for group in ("sudo","wheel"):
            try: distro_exec(backend,distro,["usermod","-aG",group,username]); break
            except subprocess.CalledProcessError: continue
    return f"Usuario {username} creado."
