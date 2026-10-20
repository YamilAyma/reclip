import os
import sys
import time
import ctypes
import webbrowser
import subprocess
import threading
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pystray
from pystray import MenuItem as item

# Set Windows AppUserModelID for proper taskbar icon grouping
try:
    myappid = "reclip.mediadownloader.controlpanel.v1"
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
except Exception:
    pass

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
    venv_py = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")
    PYTHON_EXE = venv_py if os.path.exists(venv_py) else sys.executable
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    PYTHON_EXE = sys.executable

APP_PY = os.path.join(BASE_DIR, "app.py")
DOWNLOADS_DIR = os.path.join(BASE_DIR, "downloads")
ICON_ICO = os.path.join(BASE_DIR, "static", "icon.ico")
ICON_PNG = os.path.join(BASE_DIR, "static", "icon.png")

os.makedirs(DOWNLOADS_DIR, exist_ok=True)


class ReClipApp:
    def __init__(self):
        self.server_process = None
        self.tray_icon = None
        self.is_running = False

        self.root = tk.Tk()
        self.root.title("ReClip Control Panel")
        self.root.geometry("380x430")
        self.root.resizable(False, False)
        self.root.configure(bg="#f4f1eb")

        # Set window icon for titlebar and taskbar
        self.tk_icon = None
        if os.path.exists(ICON_PNG):
            try:
                pil_icon = Image.open(ICON_PNG).resize((64, 64), Image.Resampling.LANCZOS)
                self.tk_icon = ImageTk.PhotoImage(pil_icon)
                self.root.iconphoto(True, self.tk_icon)
            except Exception:
                pass
        if os.path.exists(ICON_ICO):
            try:
                self.root.iconbitmap(ICON_ICO)
            except Exception:
                pass

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_window)

        # Setup system tray icon in background
        self._setup_tray()

        # Start server automatically on launch (convenient default)
        self.start_server(open_browser=False)

    def _build_ui(self):
        # Header Container
        header_frame = tk.Frame(self.root, bg="#f4f1eb")
        header_frame.pack(fill="x", padx=24, pady=(20, 10))

        # App Icon in Header
        self.header_icon_img = None
        if os.path.exists(ICON_PNG):
            try:
                h_img = Image.open(ICON_PNG).resize((40, 40), Image.Resampling.LANCZOS)
                self.header_icon_img = ImageTk.PhotoImage(h_img)
                icon_lbl = tk.Label(header_frame, image=self.header_icon_img, bg="#f4f1eb")
                icon_lbl.pack(side="left", padx=(0, 12))
            except Exception:
                pass

        title_box = tk.Frame(header_frame, bg="#f4f1eb")
        title_box.pack(side="left", fill="both", expand=True)

        # Title Label
        title_label = tk.Label(
            title_box,
            text="ReClip",
            font=("Georgia", 22, "italic bold"),
            fg="#e85d2a",
            bg="#f4f1eb",
        )
        title_label.pack(anchor="w")

        sub_label = tk.Label(
            title_box,
            text="MEDIA DOWNLOADER SERVER",
            font=("Consolas", 8, "bold"),
            fg="#9c9889",
            bg="#f4f1eb",
        )
        sub_label.pack(anchor="w", pady=(0, 2))

        # Status Card
        self.status_card = tk.Frame(
            self.root,
            bg="#ffffff",
            highlightbackground="#e2ded6",
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        self.status_card.pack(fill="x", padx=24, pady=(0, 16))

        self.status_dot = tk.Label(
            self.status_card,
            text="●",
            font=("Consolas", 14),
            fg="#9c9889",
            bg="#ffffff",
        )
        self.status_dot.grid(row=0, column=0, sticky="w", padx=(0, 8))

        self.status_text = tk.Label(
            self.status_card,
            text="Servidor detenido",
            font=("Consolas", 10, "bold"),
            fg="#3a3a38",
            bg="#ffffff",
        )
        self.status_text.grid(row=0, column=1, sticky="w")

        self.status_sub = tk.Label(
            self.status_card,
            text="Puerto 8899 inactivo",
            font=("Consolas", 8),
            fg="#9c9889",
            bg="#ffffff",
        )
        self.status_sub.grid(row=1, column=1, sticky="w", pady=(2, 0))

        # Main Actions Frame
        btn_frame = tk.Frame(self.root, bg="#f4f1eb")
        btn_frame.pack(fill="x", padx=24)

        # Start / Stop Toggle Button
        self.toggle_btn = tk.Button(
            btn_frame,
            text="Iniciar Servidor",
            font=("Consolas", 10, "bold"),
            bg="#e85d2a",
            fg="#ffffff",
            activebackground="#d04e1f",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=10,
            command=self.toggle_server,
        )
        self.toggle_btn.pack(fill="x", pady=(0, 8))

        # Open Browser Button
        self.browser_btn = tk.Button(
            btn_frame,
            text="🌐 Abrir en Navegador",
            font=("Consolas", 9, "bold"),
            bg="#3a3a38",
            fg="#f4f1eb",
            activebackground="#2a2a28",
            activeforeground="#ffffff",
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=8,
            command=self.open_browser,
        )
        self.browser_btn.pack(fill="x", pady=(0, 8))

        # Open Downloads Button
        self.folder_btn = tk.Button(
            btn_frame,
            text="📁 Carpeta de Descargas",
            font=("Consolas", 9),
            bg="#ffffff",
            fg="#3a3a38",
            activebackground="#eae7e0",
            activeforeground="#3a3a38",
            highlightbackground="#e2ded6",
            highlightthickness=1,
            relief="flat",
            cursor="hand2",
            padx=10,
            pady=8,
            command=self.open_downloads,
        )
        self.folder_btn.pack(fill="x", pady=(0, 14))

        # Footer Actions (Minimize to Tray / Exit)
        footer_frame = tk.Frame(self.root, bg="#f4f1eb")
        footer_frame.pack(fill="x", padx=24, side="bottom", pady=(0, 16))

        self.tray_btn = tk.Button(
            footer_frame,
            text="Minimizar a la Bandeja",
            font=("Consolas", 8),
            bg="#f4f1eb",
            fg="#9c9889",
            activebackground="#eae7e0",
            relief="flat",
            cursor="hand2",
            command=self.hide_to_tray,
        )
        self.tray_btn.pack(side="left")

        self.exit_btn = tk.Button(
            footer_frame,
            text="Apagar y Salir",
            font=("Consolas", 8, "bold"),
            bg="#f4f1eb",
            fg="#c43d3d",
            activebackground="#eae7e0",
            relief="flat",
            cursor="hand2",
            command=self.quit_app,
        )
        self.exit_btn.pack(side="right")

    def toggle_server(self):
        if self.is_running:
            self.stop_server()
        else:
            self.start_server(open_browser=True)

    def start_server(self, open_browser=False):
        if self.is_running:
            return

        # Hide console window on Windows
        creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

        try:
            self.server_process = subprocess.Popen(
                [PYTHON_EXE, APP_PY],
                cwd=BASE_DIR,
                creationflags=creationflags,
            )
            self.is_running = True

            # Update UI
            self.status_dot.configure(text="●", fg="#2d8a4e")
            self.status_text.configure(text="En ejecución (Activo)", fg="#2d8a4e")
            self.status_sub.configure(text="http://127.0.0.1:8899", fg="#3a3a38")

            self.toggle_btn.configure(
                text="⏹ Detener Servidor",
                bg="#c43d3d",
                activebackground="#a83232",
            )
            self.browser_btn.configure(state="normal")

            if open_browser:
                # Small delay to ensure server bound to port
                self.root.after(800, lambda: webbrowser.open("http://127.0.0.1:8899"))

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el servidor:\n{e}")

    def stop_server(self):
        if self.server_process:
            try:
                # Terminate entire process tree cleanly on Windows
                if os.name == "nt":
                    subprocess.run(
                        ["taskkill", "/F", "/T", "/PID", str(self.server_process.pid)],
                        capture_output=True,
                        creationflags=subprocess.CREATE_NO_WINDOW,
                    )
                else:
                    self.server_process.terminate()
            except Exception:
                pass
            self.server_process = None

        self.is_running = False

        # Update UI
        self.status_dot.configure(text="●", fg="#9c9889")
        self.status_text.configure(text="Servidor detenido", fg="#3a3a38")
        self.status_sub.configure(text="Puerto 8899 inactivo", fg="#9c9889")

        self.toggle_btn.configure(
            text="▶ Iniciar Servidor",
            bg="#e85d2a",
            activebackground="#d04e1f",
        )

    def open_browser(self):
        if not self.is_running:
            self.start_server(open_browser=True)
        else:
            webbrowser.open("http://127.0.0.1:8899")

    def open_downloads(self):
        if os.name == "nt":
            os.startfile(DOWNLOADS_DIR)
        else:
            subprocess.run(["xdg-open", DOWNLOADS_DIR])

    def _setup_tray(self):
        if not os.path.exists(ICON_PNG):
            return

        image = Image.open(ICON_PNG)
        menu = pystray.Menu(
            item("Abrir Panel", self.show_from_tray, default=True),
            item("Abrir en Navegador", lambda: webbrowser.open("http://127.0.0.1:8899")),
            item("Iniciar / Detener Servidor", self.toggle_server),
            pystray.Menu.SEPARATOR,
            item("Salir y Apagar", self.quit_app),
        )

        self.tray_icon = pystray.Icon("ReClip", image, "ReClip Downloader", menu)
        threading.Thread(target=self.tray_icon.run, daemon=True).start()

    def hide_to_tray(self):
        self.root.withdraw()

    def show_from_tray(self, icon=None, item=None):
        self.root.after(0, self._restore_window)

    def _restore_window(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()

    def on_close_window(self):
        # Ask or minimize to tray
        self.hide_to_tray()

    def quit_app(self, icon=None, item=None):
        self.stop_server()
        if self.tray_icon:
            self.tray_icon.stop()
        self.root.destroy()
        sys.exit(0)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ReClipApp()
    app.run()
