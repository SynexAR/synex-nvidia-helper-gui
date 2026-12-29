#!/usr/bin/env python3
"""
Synex NVIDIA Helper GUI
Asistente gráfico para instalación de drivers NVIDIA en Synex
"""

import gi
import sys
import subprocess
import os
import locale
from pathlib import Path

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")

from gi.repository import Gtk, Adw, GLib, Gio, Gdk

# Versión
VERSION = "1.0.0"

# Icono de ventana (SIEMPRE el mismo, para claro y oscuro)
WINDOW_ICON_NAME = "synex-nvidia-helper-gui"

# Runtime (mismo enfoque que el CLI: log técnico y archivos de estado)
LOG_FILE = "/var/log/synex-nvidia-helper-gui.log"
REPO_CMD_FILE = "/var/log/synex-nvidia-helper-gui.cmd"
REPO_PKGS_FILE = "/var/log/synex-nvidia-helper-gui.pkgs"

# URLs Legacy (idénticas a las del CLI)
LEGACY_URLS = {
    "620": "https://download.nvidia.com/XFree86/Linux-x86_64/620.85.02/NVIDIA-Linux-x86_64-620.85.02.run",
    "595": "https://download.nvidia.com/XFree86/Linux-x86_64/595.112.13/NVIDIA-Linux-x86_64-595.112.13.run",
    "580": "https://download.nvidia.com/XFree86/Linux-x86_64/580.196.11/NVIDIA-Linux-x86_64-580.196.11.run",
    "470": "https://es.download.nvidia.com/XFree86/Linux-x86_64/470.256.02/NVIDIA-Linux-x86_64-470.256.02.run",
    "390": "https://es.download.nvidia.com/XFree86/Linux-x86_64/390.157/NVIDIA-Linux-x86_64-390.157.run",
    "340": "https://es.download.nvidia.com/XFree86/Linux-x86_64/340.108/NVIDIA-Linux-x86_64-340.108.run",
}
CUDA_KEYRING_URL = "https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64/cuda-keyring_1.1-1_all.deb"

# Detectar idioma del sistema
def get_system_language():
    """Detecta el idioma del sistema (es/en)"""
    try:
        lang, _ = locale.getlocale()
        if lang and lang.startswith("es"):
            return "es"
    except:
        pass

    try:
        for var in ["LANG", "LC_ALL", "LC_MESSAGES"]:
            env_lang = os.environ.get(var, "")
            if env_lang.startswith("es"):
                return "es"
    except:
        pass

    return "en"


# Traducciones
TRANSLATIONS = {
    "es": {
        "app_title": "Asistente de Drivers NVIDIA",
        "checking_hardware": "Verificando hardware...",
        "please_wait": "Por favor espere",
        "nvidia_found": "GPU NVIDIA detectada",
        "no_nvidia_title": "Hardware no compatible",
        "no_nvidia_message": "No se detectó ninguna GPU NVIDIA en este sistema.\n\nEste asistente solo funciona con hardware NVIDIA.",
        "error_detection": "Error al detectar hardware",
        "error_detection_msg": "No se pudo verificar el hardware del sistema.\n\nDetalles: {}",
        "close": "Cerrar",
        "continue": "Continuar",
        "cancel": "Cancelar",
        "exit": "Salir",
        "select_mode": "Seleccione el modo de instalación",
        "mode_repos": "Desde Repositorios",
        "mode_repos_desc": "Modo asistente - recomendado",
        "mode_legacy": "Legacy (.run oficial)",
        "mode_legacy_desc": "Para hardware antiguo",
        "need_admin": "Se requieren privilegios de administrador",
        "need_admin_body": "Para continuar se necesitan permisos de administrador (Polkit).",
        "progress_preparing": "Preparando instalación…",
        "progress_detecting": "Detectando recomendación…",
        "progress_installing": "Instalando drivers…",
        "progress_done": "Instalación finalizada",
        "suggested_title": "Paquetes sugeridos",
        "suggested_body": "El asistente sugiere instalar:\n\n{}\n\n¿Desea continuar?",
        "legacy_title": "Instalación Legacy (.run)",
        "legacy_body": "Seleccione la rama de driver Legacy a instalar:",
        "legacy_620": "620 (rama nuevas características)",
        "legacy_595": "595 (último driver de producción)",
        "legacy_580": "580 (hardware reciente compatible)",
        "legacy_470": "470 (serie GeForce 900/10xx, etc.)",
        "legacy_390": "390 (hardware más antiguo)",
        "legacy_340": "340 (hardware muy antiguo)",
        "back": "Volver",
        "install_failed": "La instalación reportó errores.\n\nRevise el log:\n{}",
        "install_ok": "Instalación finalizada.\n\nLog técnico:\n{}",
        "reboot_title": "Reinicio recomendado",
        "reboot_body": "Reinicie el sistema para activar su nuevo driver NVIDIA.\n\n¿Desea reiniciar ahora?",
        "reboot_now": "Reiniciar ahora",
        "reboot_later": "Más tarde",
        "legacy_same_version_title": "Driver ya actualizado",
        "legacy_same_version_body": "La versión {0} ya está instalada.\n\nNo es necesario reinstalar el controlador.",
        "legacy_update_title": "Actualización disponible",
        "legacy_update_body": "Se detectó la versión {0}.\n\nHay disponible la versión {1} dentro de la misma rama.\n\nSe procederá con la actualización.",
        "legacy_cross_branch_title": "Cambio de rama no automático",
        "legacy_cross_branch_body": "Se detectó la versión {0}, pero usted seleccionó la rama {1}.\n\nPor ahora, el asistente solo actualiza dentro de la misma rama.",
        "legacy_detect_error": "No se pudo determinar la versión instalada del driver NVIDIA.\n\nSe continuará con la instalación seleccionada.",
    },
    "en": {
        "app_title": "NVIDIA Driver Assistant",
        "checking_hardware": "Checking hardware...",
        "please_wait": "Please wait",
        "nvidia_found": "NVIDIA GPU detected",
        "no_nvidia_title": "Incompatible Hardware",
        "no_nvidia_message": "No NVIDIA GPU detected on this system.\n\nThis assistant only works with NVIDIA hardware.",
        "error_detection": "Hardware Detection Error",
        "error_detection_msg": "Could not verify system hardware.\n\nDetails: {}",
        "close": "Close",
        "continue": "Continue",
        "cancel": "Cancel",
        "exit": "Exit",
        "select_mode": "Select installation mode",
        "mode_repos": "From Repositories",
        "mode_repos_desc": "Assistant mode - recommended",
        "mode_legacy": "Legacy (.run official)",
        "mode_legacy_desc": "For older hardware",
        "need_admin": "Administrator privileges required",
        "need_admin_body": "To continue, administrator permissions are required (Polkit).",
        "progress_preparing": "Preparing installation…",
        "progress_detecting": "Detecting recommendation…",
        "progress_installing": "Installing drivers…",
        "progress_done": "Installation finished",
        "suggested_title": "Suggested packages",
        "suggested_body": "The assistant suggests installing:\n\n{}\n\nDo you want to continue?",
        "legacy_title": "Legacy installation (.run)",
        "legacy_body": "Select the Legacy driver branch to install:",
        "legacy_620": "620 (new features branch)",
        "legacy_595": "595 (latest production driver)",
        "legacy_580": "580 (recent supported hardware)",
        "legacy_470": "470 (GeForce 900/10xx series, etc.)",
        "legacy_390": "390 (older hardware)",
        "legacy_340": "340 (very old hardware)",
        "back": "Back",
        "install_failed": "Installation reported errors.\n\nCheck the log:\n{}",
        "install_ok": "Installation completed.\n\nTechnical log:\n{}",
        "reboot_title": "Reboot recommended",
        "reboot_body": "Please reboot to activate your new NVIDIA driver.\n\nReboot now?",
        "reboot_now": "Reboot now",
        "reboot_later": "Later",
        "legacy_same_version_title": "Driver already up to date",
        "legacy_same_version_body": "Version {0} is already installed.\n\nThere is no need to reinstall the driver.",
        "legacy_update_title": "Update available",
        "legacy_update_body": "Detected installed version {0}.\n\nVersion {1} is available within the same branch.\n\nThe assistant will proceed with the update.",
        "legacy_cross_branch_title": "Cross-branch change not automatic",
        "legacy_cross_branch_body": "Detected installed version {0}, but you selected branch {1}.\n\nFor now, the assistant only updates within the same branch.",
        "legacy_detect_error": "Could not determine the installed NVIDIA driver version.\n\nThe assistant will continue with the selected installation.",
    },
}


# ============================================================================
# APLICACIÓN - EXACTO COMO SYNEX CENTER
# ============================================================================


class SynexNvidiaHelperApp(Adw.Application):
    """Clase principal de la aplicación GTK/Adwaita."""

    def __init__(self):
        super().__init__(
            application_id="ar.synex.nvidia-helper-gui",
            flags=Gio.ApplicationFlags.FLAGS_NONE,
        )

        # Idioma
        self.lang = get_system_language()
        self.t = TRANSLATIONS[self.lang]

        # Estado
        self.nvidia_detected = False
        self.nvidia_info = ""
        self.install_mode = None

    def do_activate(self):
        # Force dark mode always (Synex apps policy)
        try:
            sm = Adw.StyleManager.get_default()
            sm.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        except:
            pass

        win = self.props.active_window
        if not win:
            win = SynexNvidiaHelperWindow(self)
        win.present()


# ============================================================================
# VENTANA PRINCIPAL
# ============================================================================


class SynexNvidiaHelperWindow(Adw.ApplicationWindow):
    """Ventana principal del Synex NVIDIA Helper."""

    def __init__(self, app):
        super().__init__(application=app)
        self.app = app

        # Referencias (para actualizar logos en caliente)
        self.splash_logo = None
        self.menu_logo = None

        # Configuración ventana
        self.set_title(self.app.t["app_title"])
        self.set_default_size(900, 750)
        self.set_resizable(True)

        # Icono de ventana SIEMPRE fijo (taskbar X11 / fallback general)
        self._apply_window_icon()

        # Contenedor principal
        self.main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(self.main_box)

        # Header Bar (igual enfoque que Synex Center: CSD + controles de ventana)
        header_bar = Adw.HeaderBar()
        header_bar.set_show_start_title_buttons(True)
        header_bar.set_show_end_title_buttons(True)

        title = Adw.WindowTitle(title=self.app.t["app_title"], subtitle="")
        header_bar.set_title_widget(title)
        self.main_box.append(header_bar)

        # Área de contenido (para que el stack expanda bien)
        content_area = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        content_area.set_vexpand(True)
        self.main_box.append(content_area)

        # Stack para navegación
        self.stack = Adw.ViewStack()
        content_area.append(self.stack)

        # Crear páginas
        self.create_splash_page()
        self.create_menu_page()
        self.create_progress_page()

        # Mostrar splash y comenzar detección
        self.stack.set_visible_child_name("splash")
        GLib.timeout_add(500, self.start_hardware_detection)

    # -----------------------------
    # Theme / Branding helpers
    # -----------------------------

    def _is_dark(self) -> bool:
        # Synex apps: always dark
        return True

    def _brand_logo_icon_name(self) -> str:
        """
        Icono para LOGOS internos (no para la ventana).
        Always dark -> synex
        """
        desired = "synex"
        try:
            icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
            if icon_theme.has_icon(desired):
                return desired
        except:
            pass
        return desired

    def _apply_window_icon(self):
        """Aplica el icono de la ventana (siempre el mismo)."""
        try:
            icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
            if icon_theme.has_icon(WINDOW_ICON_NAME):
                self.set_icon_name(WINDOW_ICON_NAME)
            else:
                # fallback, por si todavía no está instalado el icono
                self.set_icon_name("synex")
        except:
            pass

    def _refresh_logos(self):
        """Actualiza SOLO los logos internos cuando cambia dark/light."""
        icon_name = self._brand_logo_icon_name()
        try:
            if self.splash_logo is not None:
                self.splash_logo.set_from_icon_name(icon_name)
            if self.menu_logo is not None:
                self.menu_logo.set_from_icon_name(icon_name)
        except:
            pass

    # -----------------------------
    # UI pages
    # -----------------------------

    def create_splash_page(self):
        """Página de splash - Verificando hardware"""
        page = Adw.StatusPage()
        page.set_title(self.app.t["checking_hardware"])
        page.set_description(self.app.t["please_wait"])

        spinner = Gtk.Spinner()
        spinner.set_spinning(True)
        spinner.set_size_request(48, 48)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        vbox.set_halign(Gtk.Align.CENTER)

        # Logo interno (synex / synex-black)
        icon_name = self._brand_logo_icon_name()
        try:
            icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
            if icon_theme.has_icon(icon_name):
                self.splash_logo = Gtk.Image.new_from_icon_name(icon_name)
                self.splash_logo.set_pixel_size(128)
                vbox.append(self.splash_logo)
        except:
            self.splash_logo = None

        vbox.append(spinner)

        page.set_child(vbox)
        self.stack.add_titled(page, "splash", "Splash")

    def create_menu_page(self):
        """Página de menú - Selección de modo"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=24)
        page.set_margin_top(32)
        page.set_margin_bottom(32)
        page.set_margin_start(32)
        page.set_margin_end(32)

        # Logo interno (synex / synex-black)
        icon_name = self._brand_logo_icon_name()
        try:
            icon_theme = Gtk.IconTheme.get_for_display(Gdk.Display.get_default())
            if icon_theme.has_icon(icon_name):
                self.menu_logo = Gtk.Image.new_from_icon_name(icon_name)
                self.menu_logo.set_pixel_size(96)
                page.append(self.menu_logo)
        except:
            self.menu_logo = None

        title = Gtk.Label()
        title.set_markup(
            f"<span size='x-large' weight='bold'>{self.app.t['app_title']}</span>"
        )
        page.append(title)

        self.gpu_info_label = Gtk.Label()
        self.gpu_info_label.set_markup("<span size='small'></span>")
        self.gpu_info_label.set_wrap(True)
        page.append(self.gpu_info_label)

        page.append(Gtk.Separator())

        select_label = Gtk.Label()
        select_label.set_markup(f"<b>{self.app.t['select_mode']}</b>")
        select_label.set_margin_top(12)
        page.append(select_label)

        # Botón Repositorios
        btn_repos = Gtk.Button()
        btn_repos.set_size_request(-1, 80)
        btn_repos.add_css_class("card")

        repos_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        repos_box.set_margin_top(12)
        repos_box.set_margin_bottom(12)
        repos_box.set_margin_start(16)
        repos_box.set_margin_end(16)

        repos_title = Gtk.Label()
        repos_title.set_markup(f"<b>📦 {self.app.t['mode_repos']}</b>")
        repos_title.set_xalign(0)

        repos_desc = Gtk.Label()
        repos_desc.set_markup(f"<small>{self.app.t['mode_repos_desc']}</small>")
        repos_desc.set_xalign(0)
        repos_desc.add_css_class("dim-label")

        repos_box.append(repos_title)
        repos_box.append(repos_desc)
        btn_repos.set_child(repos_box)
        btn_repos.connect("clicked", self.on_mode_selected, "repos")
        page.append(btn_repos)

        # Botón Legacy
        btn_legacy = Gtk.Button()
        btn_legacy.set_size_request(-1, 80)
        btn_legacy.add_css_class("card")

        legacy_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        legacy_box.set_margin_top(12)
        legacy_box.set_margin_bottom(12)
        legacy_box.set_margin_start(16)
        legacy_box.set_margin_end(16)

        legacy_title = Gtk.Label()
        legacy_title.set_markup(f"<b>🔧 {self.app.t['mode_legacy']}</b>")
        legacy_title.set_xalign(0)

        legacy_desc = Gtk.Label()
        legacy_desc.set_markup(f"<small>{self.app.t['mode_legacy_desc']}</small>")
        legacy_desc.set_xalign(0)
        legacy_desc.add_css_class("dim-label")

        legacy_box.append(legacy_title)
        legacy_box.append(legacy_desc)
        btn_legacy.set_child(legacy_box)
        btn_legacy.connect("clicked", self.on_mode_selected, "legacy")
        page.append(btn_legacy)

        # Botón Salir
        button_box = Gtk.Box(spacing=12)
        button_box.set_halign(Gtk.Align.CENTER)
        button_box.set_margin_top(24)

        btn_exit = Gtk.Button(label=self.app.t["exit"])
        btn_exit.connect("clicked", lambda *args: self.close())
        button_box.append(btn_exit)
        page.append(button_box)

        self.stack.add_titled(page, "menu", "Menu")

    # -----------------------------
    # Progress / Log page (nuevo)
    # -----------------------------

    def create_progress_page(self):
        """Página de progreso + log técnico (tail)"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        page.set_margin_top(24)
        page.set_margin_bottom(24)
        page.set_margin_start(24)
        page.set_margin_end(24)

        self.progress_title = Gtk.Label(label=self.app.t.get("progress_preparing", "Preparing…"))
        self.progress_title.add_css_class("title-3")
        self.progress_title.set_halign(Gtk.Align.CENTER)
        page.append(self.progress_title)

        self.progress_spinner = Gtk.Spinner()
        self.progress_spinner.set_spinning(True)
        self.progress_spinner.set_halign(Gtk.Align.CENTER)
        page.append(self.progress_spinner)

        # Log view (monospace) + scroll
        self.log_buffer = Gtk.TextBuffer()
        self.log_view = Gtk.TextView(buffer=self.log_buffer)
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_monospace(True)
        self.log_view.set_vexpand(True)

        self.scroll = Gtk.ScrolledWindow()
        self.scroll.set_vexpand(True)
        self.scroll.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_child(self.log_view)
        page.append(self.scroll)

        # Botón salir (se habilita al final)
        btn_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        btn_box.set_halign(Gtk.Align.CENTER)
        btn_box.set_margin_top(12)

        self.btn_progress_exit = Gtk.Button(label=self.app.t["exit"])
        self.btn_progress_exit.set_sensitive(False)
        self.btn_progress_exit.connect("clicked", lambda *_: self.close())
        btn_box.append(self.btn_progress_exit)

        page.append(btn_box)

        self._log_tail_id = None
        self._last_log_snapshot = ""

        self.stack.add_titled(page, "progress", "Progress")

    def _set_progress_state(self, title_key: str, allow_exit: bool = False):
        """Pone visible progress y actualiza título/botones"""
        if hasattr(self, "progress_title") and self.progress_title:
            self.progress_title.set_text(self.app.t.get(title_key, title_key))
        if hasattr(self, "btn_progress_exit") and self.btn_progress_exit:
            self.btn_progress_exit.set_sensitive(bool(allow_exit))

        self.stack.set_visible_child_name("progress")

        if self._log_tail_id is None:
            self._log_tail_id = GLib.timeout_add(500, self._refresh_log_tail)

    def _refresh_log_tail(self):
        """Refresca el TextView leyendo las últimas líneas del log"""
        try:
            if not Path(LOG_FILE).exists():
                return True

            txt = Path(LOG_FILE).read_text(errors="replace")
            # cap: últimas ~350 líneas para que no explote la UI
            lines = txt.splitlines()[-350:]
            snapshot = "\n".join(lines)

            if snapshot != self._last_log_snapshot:
                self._last_log_snapshot = snapshot
                self.log_buffer.set_text(snapshot)

                # scrollear al final
                GLib.idle_add(self._scroll_log_to_end)

        except:
            pass

        return True

    def _scroll_log_to_end(self):
        """Hace scroll al final de forma estable (post-relayout)."""
        try:
            if hasattr(self, "log_scroll") and self.log_scroll:
                vadj = self.scroll.get_vadjustment()
                vadj.set_value(vadj.get_upper() - vadj.get_page_size())
            else:
                end_iter = self.log_buffer.get_end_iter()
                self.log_view.scroll_to_iter(end_iter, 0.0, False, 0.0, 1.0)
        except:
            pass
        return False  # para que idle_add se ejecute una sola vez

    def _run_pkexec_script(self, script_text: str, script_id: str) -> int:
        """
        Ejecuta un script bash como root vía pkexec.
        El script DEBE escribir al LOG_FILE por su cuenta.
        """
        script_path = f"/tmp/synex-nvidia-helper-gui-{script_id}.sh"
        Path(script_path).write_text(script_text)
        os.chmod(script_path, 0o755)

        proc = subprocess.run(
            ["pkexec", "/usr/bin/env", "bash", script_path],
            text=True
        )
        return proc.returncode

    def _request_reboot(self):
        """
        Reinicia el sistema intentando primero como usuario (como cuando la app se lanza desde el menú),
        y solo si falla usa pkexec como fallback.
        """
        # 1) Intento “como usuario de sesión” (preferido, evita prompt root en GNOME si está permitido)
        try:
            subprocess.run(
                ["/usr/bin/loginctl", "reboot", "--no-wall"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
            )
            return
        except Exception:
            pass

        # 2) Fallback: systemctl directo (también puede funcionar sin auth en varias DEs)
        try:
            subprocess.run(
                ["/usr/bin/systemctl", "reboot"],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=3,
            )
            return
        except Exception:
            pass

        # 3) Último recurso: pkexec (puede pedir password admin/root según la policy del sistema)
        try:
            subprocess.Popen(["pkexec", "/usr/bin/systemctl", "reboot"], start_new_session=True)
            return
        except Exception as e:
            dlg = Adw.MessageDialog.new(self)
            dlg.set_heading(self.app.t.get("reboot_title", "Reboot"))
            dlg.set_body(f"{self.app.t.get('install_failed', 'Error')}\n\n{e}")
            dlg.add_response("close", self.app.t["close"])
            dlg.set_default_response("close")
            dlg.set_close_response("close")
            dlg.present()

    def _get_installed_nvidia_version(self) -> str | None:
        """Detecta la versión instalada del driver NVIDIA."""
        commands = [
            ["/usr/bin/modinfo", "-F", "version", "nvidia"],
            ["/usr/bin/nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader"],
        ]

        for cmd in commands:
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                )
                if result.returncode == 0:
                    value = result.stdout.strip().splitlines()
                    if value and value[0].strip():
                        return value[0].strip()
            except Exception:
                pass

        return None

    def _get_target_legacy_version(self, branch: str) -> str | None:
        """Extrae la versión objetivo desde la URL de la rama legacy."""
        url = LEGACY_URLS.get(branch, "")
        filename = url.rstrip("/").split("/")[-1]
        prefix = "NVIDIA-Linux-x86_64-"
        suffix = ".run"

        if filename.startswith(prefix) and filename.endswith(suffix):
            return filename[len(prefix):-len(suffix)]

        return None

    def _legacy_branch_matches(self, installed_version: str, branch: str) -> bool:
        """Verifica si la versión instalada pertenece a la rama seleccionada."""
        return installed_version.startswith(f"{branch}.") or installed_version == branch

    def _version_tuple(self, version: str) -> tuple:
        """Convierte una versión tipo 580.142 en una tupla comparable."""
        parts = []
        for p in version.split("."):
            try:
                parts.append(int(p))
            except ValueError:
                parts.append(0)
        return tuple(parts)

    # -----------------------------
    # Repo flow (idéntico al CLI, pero guiado)
    # -----------------------------

    def _repo_prepare(self):
        """
        Fase 1 (root): instala pre-req + nvidia-driver-assistant, ejecuta el assistant,
        y deja INSTALL_CMD + PKGS en archivos /tmp para que la GUI confirme.
        """
        # limpiar archivos previos
        for p in [LOG_FILE, REPO_CMD_FILE, REPO_PKGS_FILE]:
            try:
                Path(p).unlink(missing_ok=True)
            except:
                pass

        script = f"""#!/usr/bin/env bash
set -e
LOG_FILE="{LOG_FILE}"
CMD_FILE="{REPO_CMD_FILE}"
PKGS_FILE="{REPO_PKGS_FILE}"

: > "$LOG_FILE"
exec > >(tee -a "$LOG_FILE") 2>&1

echo "[INFO] apt-get update"
apt-get update -y

echo "[INFO] Installing prereqs (wget, ca-certificates)"
apt-get install -y wget ca-certificates

echo "[INFO] Downloading cuda-keyring"
wget -O /tmp/cuda-keyring.deb '{CUDA_KEYRING_URL}'

echo "[INFO] Installing cuda-keyring (ignore errors if already installed)"
dpkg -i /tmp/cuda-keyring.deb || true

echo "[INFO] apt-get update (after keyring)"
apt-get update -y

echo "[INFO] Installing nvidia-driver-assistant"
apt-get install -y nvidia-driver-assistant

echo "[INFO] Running nvidia-driver-assistant"
ASSIST_OUT="$(nvidia-driver-assistant 2>&1)"
echo "$ASSIST_OUT" >>"$LOG_FILE"

INSTALL_CMD="$(printf '%s\\n' "$ASSIST_OUT" \
  | awk '/^[[:space:]]+sudo[[:space:]].*install[[:space:]]/ {{cmd=$0}} END{{print cmd}}' \
  | sed -E 's/^[[:space:]]*sudo[[:space:]]+//')"

if [[ -z "$INSTALL_CMD" ]]; then
  echo "[ERROR] Could not detect suggested install command from assistant."
  exit 2
fi

PKGS="$(printf '%s\\n' "$INSTALL_CMD" \
  | sed -E 's/^apt(-get)?[[:space:]]+install[[:space:]]+(-[[:alnum:]]+[[:space:]]+)*//')"

printf '%s\\n' "$INSTALL_CMD" > "$CMD_FILE"
printf '%s\\n' "$PKGS" > "$PKGS_FILE"

echo "[INFO] Suggested packages: $PKGS"
"""
        return self._run_pkexec_script(script, "repo-prepare")

    def _repo_install(self):
        """
        Fase 2 (root): asegura módulos initramfs + toolchain, y ejecuta INSTALL_CMD.
        """
        script = f"""#!/usr/bin/env bash
set -e
LOG_FILE="{LOG_FILE}"
CMD_FILE="{REPO_CMD_FILE}"

exec >>"$LOG_FILE" 2>&1

if [[ ! -f "$CMD_FILE" ]]; then
  echo "[ERROR] Missing install command file: $CMD_FILE"
  exit 2
fi

INSTALL_CMD="$(cat "$CMD_FILE")"

echo "[INFO] Ensuring NVIDIA modules in initramfs tools config"
NVIDIA_MODULES="nvidia nvidia_modeset nvidia_uvm nvidia_drm"
touch /etc/initramfs-tools/modules
for mod in $NVIDIA_MODULES; do
  if ! grep -qx "$mod" /etc/initramfs-tools/modules 2>/dev/null; then
    echo "$mod" >> /etc/initramfs-tools/modules
  fi
done

echo "[INFO] Installing toolchain/headers"
apt-get update -y
apt-get install -y --no-upgrade build-essential linux-headers-amd64

KERNEL="$(uname -r)"
HEADER_PKG="linux-headers-${{KERNEL}}"

echo "[INFO] Checking headers for running kernel: ${{KERNEL}}"

if [ ! -e "/lib/modules/${{KERNEL}}/build" ]; then
  echo "[WARN] Headers for running kernel not found; installing ${{HEADER_PKG}}"
  apt-get install -y "${{HEADER_PKG}}" || true

  if dpkg -s "${{HEADER_PKG}}" >/dev/null 2>&1; then
    echo "[INFO] Marking ${{HEADER_PKG}} as automatically installed"
    apt-mark auto "${{HEADER_PKG}}" || true
  fi
else
  echo "[INFO] Headers for running kernel are already available"
fi

apt-mark manual linux-headers-amd64 linux-image-amd64 || true

echo "[INFO] Running install command: $INSTALL_CMD"
DEBIAN_FRONTEND=noninteractive bash -lc "$INSTALL_CMD"

echo "[INFO] Done."
"""
        return self._run_pkexec_script(script, "repo-install")

    def start_repo_flow(self):
        """GUI: prepara -> muestra sugerencia -> confirma -> instala -> reboot prompt"""
        self._set_progress_state("progress_preparing", allow_exit=False)

        import threading

        def worker_prepare():
            rc = self._repo_prepare()
            GLib.idle_add(self._on_repo_prepare_done, rc)

        threading.Thread(target=worker_prepare, daemon=True).start()

    def _on_repo_prepare_done(self, rc: int):
        if rc != 0:
            # habilitar salida y mostrar error
            self._set_progress_state("progress_done", allow_exit=True)
            dlg = Adw.MessageDialog.new(self)
            dlg.set_heading(self.app.t.get("install_failed", "Error").split("\n")[0])
            dlg.set_body(self.app.t["install_failed"].format(LOG_FILE))
            dlg.add_response("close", self.app.t["close"])
            dlg.set_default_response("close")
            dlg.set_close_response("close")
            dlg.present()
            return

        # leer paquetes sugeridos
        pkgs = ""
        try:
            pkgs = Path(REPO_PKGS_FILE).read_text(errors="replace").strip()
        except:
            pkgs = ""

        dlg = Adw.MessageDialog.new(self)
        dlg.set_heading(self.app.t["suggested_title"])
        dlg.set_body(self.app.t["suggested_body"].format(pkgs or "(unknown)"))
        dlg.add_response("cancel", self.app.t["cancel"])
        dlg.add_response("continue", self.app.t["continue"])
        dlg.set_default_response("continue")
        dlg.set_close_response("cancel")

        def on_resp(_d, resp):
            if resp != "continue":
                self.close()
                return
            self._run_repo_install_phase()

        dlg.connect("response", on_resp)
        dlg.present()

    def _run_repo_install_phase(self):
        self._set_progress_state("progress_installing", allow_exit=False)

        import threading

        def worker_install():
            rc = self._repo_install()
            GLib.idle_add(self._on_repo_install_done, rc)

        threading.Thread(target=worker_install, daemon=True).start()

    def _on_repo_install_done(self, rc: int):
        self._set_progress_state("progress_done", allow_exit=True)

        if rc != 0:
            dlg = Adw.MessageDialog.new(self)
            dlg.set_heading(self.app.t.get("install_failed", "Error").split("\n")[0])
            dlg.set_body(self.app.t["install_failed"].format(LOG_FILE))
            dlg.add_response("close", self.app.t["close"])
            dlg.set_default_response("close")
            dlg.set_close_response("close")
            dlg.present()
            return

        # OK -> pedir reinicio
        dlg = Adw.MessageDialog.new(self)
        dlg.set_heading(self.app.t["reboot_title"])
        dlg.set_body(self.app.t["reboot_body"])
        dlg.add_response("later", self.app.t["reboot_later"])
        dlg.add_response("reboot", self.app.t["reboot_now"])
        dlg.set_default_response("reboot")
        dlg.set_close_response("later")

        def on_resp(_d, resp):
            if resp == "reboot":
                self._request_reboot()
                return
            self.close()

        dlg.connect("response", on_resp)
        dlg.present()

    # -----------------------------
    # Legacy flow (idéntico al CLI)
    # -----------------------------

    def start_legacy_flow(self):
        """GUI: elegir rama -> validar versión -> instalar/update -> reboot prompt"""
        dlg = Adw.MessageDialog.new(self)
        dlg.set_heading(self.app.t["legacy_title"])
        dlg.set_body(self.app.t["legacy_body"])

        dlg.add_response("back", self.app.t["back"])
        dlg.add_response("620", self.app.t["legacy_620"])
        dlg.add_response("595", self.app.t["legacy_595"])
        dlg.add_response("580", self.app.t["legacy_580"])
        dlg.add_response("470", self.app.t["legacy_470"])
        dlg.add_response("390", self.app.t["legacy_390"])
        dlg.add_response("340", self.app.t["legacy_340"])

        dlg.set_default_response("595")
        dlg.set_close_response("back")

        def on_resp(_d, resp):
            if resp == "back":
                return

            selected_branch = resp
            installed_version = self._get_installed_nvidia_version()
            target_version = self._get_target_legacy_version(selected_branch)

            # Si no pudimos detectar algo, seguir igual con la instalación.
            if not installed_version or not target_version:
                info = Adw.MessageDialog.new(self)
                info.set_heading(self.app.t["legacy_title"])
                info.set_body(self.app.t["legacy_detect_error"])
                info.add_response("continue", self.app.t["continue"])
                info.set_default_response("continue")
                info.set_close_response("continue")

                def on_continue(_i, _r):
                    self._run_legacy_install_phase(selected_branch)

                info.connect("response", on_continue)
                info.present()
                return

            # Misma rama
            if self._legacy_branch_matches(installed_version, selected_branch):
                if self._version_tuple(installed_version) >= self._version_tuple(target_version):
                    same = Adw.MessageDialog.new(self)
                    same.set_heading(self.app.t["legacy_same_version_title"])
                    same.set_body(self.app.t["legacy_same_version_body"].format(installed_version))
                    same.add_response("close", self.app.t["close"])
                    same.set_default_response("close")
                    same.set_close_response("close")
                    same.present()
                    return

                upd = Adw.MessageDialog.new(self)
                upd.set_heading(self.app.t["legacy_update_title"])
                upd.set_body(self.app.t["legacy_update_body"].format(installed_version, target_version))
                upd.add_response("cancel", self.app.t["cancel"])
                upd.add_response("continue", self.app.t["continue"])
                upd.set_default_response("continue")
                upd.set_close_response("cancel")

                def on_update(_u, response):
                    if response == "continue":
                        self._run_legacy_install_phase(selected_branch)

                upd.connect("response", on_update)
                upd.present()
                return

            # Otra rama: informar y no automatizar todavía
            cross = Adw.MessageDialog.new(self)
            cross.set_heading(self.app.t["legacy_cross_branch_title"])
            cross.set_body(self.app.t["legacy_cross_branch_body"].format(installed_version, selected_branch))
            cross.add_response("close", self.app.t["close"])
            cross.set_default_response("close")
            cross.set_close_response("close")
            cross.present()

        dlg.connect("response", on_resp)
        dlg.present()

    def _legacy_install(self, branch: str) -> int:
        url = LEGACY_URLS.get(branch)
        if not url:
            return 2

        run_path = f"/tmp/NVIDIA-Linux-x86_64-{branch}.run"
        desktop_env = os.environ.get("XDG_CURRENT_DESKTOP", "")

        script = f"""#!/usr/bin/env bash
set -e
LOG_FILE="{LOG_FILE}"
: > "$LOG_FILE"
exec > >(tee -a "$LOG_FILE") 2>&1

echo "[INFO] apt-get update"
apt-get update -y

echo "[INFO] Installing prereqs (wget, build-essential, headers, dkms)"
apt-get update -y
apt-get install -y --no-upgrade wget build-essential linux-headers-amd64 dkms

KERNEL="$(uname -r)"
HEADER_PKG="linux-headers-${{KERNEL}}"

echo "[INFO] Checking headers for running kernel: ${{KERNEL}}"

if [ ! -e "/lib/modules/${{KERNEL}}/build" ]; then
  echo "[WARN] Headers for running kernel not found; installing ${{HEADER_PKG}}"
  apt-get install -y "${{HEADER_PKG}}" || true

  if dpkg -s "${{HEADER_PKG}}" >/dev/null 2>&1; then
    echo "[INFO] Marking ${{HEADER_PKG}} as automatically installed"
    apt-mark auto "${{HEADER_PKG}}" || true
  fi
else
  echo "[INFO] Headers for running kernel are already available"
fi

apt-mark manual linux-headers-amd64 linux-image-amd64 || true

echo "[INFO] Downloading Legacy .run ({branch})"
wget -O "{run_path}" "{url}"
chmod +x "{run_path}"

echo "[INFO] Blacklisting nouveau"
conf="/etc/modprobe.d/blacklist-nouveau.conf"
mkdir -p /etc/modprobe.d
cat >"$conf" <<'EOF'
blacklist nouveau
options nouveau modeset=0
EOF

echo "[INFO] Ensuring NVIDIA modules in initramfs tools config"
NVIDIA_MODULES="nvidia nvidia_modeset nvidia_uvm nvidia_drm"
touch /etc/initramfs-tools/modules
for mod in $NVIDIA_MODULES; do
  if ! grep -qx "$mod" /etc/initramfs-tools/modules 2>/dev/null; then
    echo "$mod" >> /etc/initramfs-tools/modules
  fi
done

DESKTOP_ENV="{desktop_env}"

# GNOME + GDM3 only: habilitar Wayland con NVIDIA
DESKTOP_ENV_LC="$(printf '%s' "$DESKTOP_ENV" | tr '[:upper:]' '[:lower:]')"
if printf '%s' "$DESKTOP_ENV_LC" | grep -q "gnome" && command -v gdm3 >/dev/null 2>&1; then
  echo "[INFO] GNOME + GDM3 detected -> enabling nvidia-drm modeset=1 and allowing Wayland in GDM"
  mkdir -p /etc/modprobe.d /etc/udev/rules.d
  echo "options nvidia-drm modeset=1" > /etc/modprobe.d/nvidia-modeset.conf
  ln -sf /dev/null /etc/udev/rules.d/61-gdm.rules
else
  echo "[INFO] Ensuring nvidia-drm modeset=1"
  mkdir -p /etc/modprobe.d
  echo "options nvidia-drm modeset=1" > /etc/modprobe.d/nvidia-modeset.conf
fi

echo "[INFO] Running NVIDIA Legacy installer"
sh "{run_path}" --silent --no-questions --disable-nouveau --no-x-check --dkms --no-nouveau-check --skip-module-load --allow-installation-with-running-driver --rebuild-initramfs

echo "[INFO] Rebuilding initramfs explicitly"
update-initramfs -u -k all

echo "[INFO] Updating GRUB"
update-grub

echo "[INFO] Verifying initramfs contents"
lsinitramfs /boot/initrd.img-$(uname -r) | grep -E 'nvidia|nouveau' || true

echo "[INFO] Done."
"""
        return self._run_pkexec_script(script, f"legacy-{branch}")

    def _run_legacy_install_phase(self, branch: str):
        self._set_progress_state("progress_installing", allow_exit=False)

        import threading

        def worker():
            rc = self._legacy_install(branch)
            GLib.idle_add(self._on_legacy_install_done, rc)

        threading.Thread(target=worker, daemon=True).start()

    def _on_legacy_install_done(self, rc: int):
        self._set_progress_state("progress_done", allow_exit=True)

        if rc != 0:
            dlg = Adw.MessageDialog.new(self)
            dlg.set_heading(self.app.t.get("install_failed", "Error").split("\n")[0])
            dlg.set_body(self.app.t["install_failed"].format(LOG_FILE))
            dlg.add_response("close", self.app.t["close"])
            dlg.set_default_response("close")
            dlg.set_close_response("close")
            dlg.present()
            return

        dlg = Adw.MessageDialog.new(self)
        dlg.set_heading(self.app.t["reboot_title"])
        dlg.set_body(self.app.t["reboot_body"])
        dlg.add_response("later", self.app.t["reboot_later"])
        dlg.add_response("reboot", self.app.t["reboot_now"])
        dlg.set_default_response("reboot")
        dlg.set_close_response("later")

        def on_resp(_d, resp):
            if resp == "reboot":
                self._request_reboot()
                return
            self.close()

        dlg.connect("response", on_resp)
        dlg.present()

    # -----------------------------
    # Hardware detection
    # -----------------------------

    def start_hardware_detection(self):
        """Inicia detección de hardware NVIDIA"""

        def detect_thread():
            try:
                result = subprocess.run(
                    ["lspci"], capture_output=True, text=True, timeout=5
                )

                nvidia_found = False
                nvidia_info = ""

                for line in result.stdout.split("\n"):
                    line_lower = line.lower()
                    if "nvidia" in line_lower and (
                        "vga" in line_lower or "3d" in line_lower
                    ):
                        nvidia_found = True
                        try:
                            nvidia_part = line.split("NVIDIA")[1].strip()
                            nvidia_info = nvidia_part.split("(")[0].strip()
                            if nvidia_info.startswith("Corporation"):
                                nvidia_info = (
                                    nvidia_info.replace("Corporation", "").strip()
                                )
                        except:
                            nvidia_info = "NVIDIA GPU"
                        break

                GLib.idle_add(self.on_detection_complete, nvidia_found, nvidia_info)

            except Exception as e:
                GLib.idle_add(self.on_detection_error, str(e))

        import threading

        thread = threading.Thread(target=detect_thread, daemon=True)
        thread.start()

        return False

    def on_detection_complete(self, nvidia_found, nvidia_info):
        """Callback cuando termina la detección"""
        self.app.nvidia_detected = nvidia_found
        self.app.nvidia_info = nvidia_info

        if nvidia_found:
            self.gpu_info_label.set_markup(
                f"<span size='small'>✓ {self.app.t['nvidia_found']}\n"
                f"<tt>{nvidia_info}</tt></span>"
            )
            self.stack.set_visible_child_name("menu")
        else:
            self.show_no_nvidia_dialog()

    def on_detection_error(self, error_msg):
        """Callback cuando hay error en detección"""
        dialog = Adw.MessageDialog.new(self)
        dialog.set_heading(self.app.t["error_detection"])
        dialog.set_body(self.app.t["error_detection_msg"].format(error_msg))
        dialog.add_response("close", self.app.t["close"])
        dialog.set_default_response("close")
        dialog.set_close_response("close")
        dialog.connect("response", lambda *args: self.close())
        dialog.present()

    def show_no_nvidia_dialog(self):
        """Muestra diálogo de error: No hay NVIDIA"""
        dialog = Adw.MessageDialog.new(self)
        dialog.set_heading(self.app.t["no_nvidia_title"])
        dialog.set_body(self.app.t["no_nvidia_message"])
        dialog.add_response("close", self.app.t["close"])
        dialog.set_default_response("close")
        dialog.set_close_response("close")
        dialog.connect("response", lambda *args: self.close())
        dialog.present()

    def on_mode_selected(self, button, mode):
        """Callback cuando se selecciona un modo (repos / legacy)"""
        self.app.install_mode = mode

        if mode == "repos":
            self.start_repo_flow()
        elif mode == "legacy":
            self.start_legacy_flow()

# ============================================================================
# MAIN - EXACTO COMO SYNEX CENTER
# ============================================================================


def main(version):
    """Punto de entrada principal de la aplicación"""
    app = SynexNvidiaHelperApp()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main("1.0.0"))
