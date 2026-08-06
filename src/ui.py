import sys
import psutil
import winreg
import os
from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QCheckBox
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QIcon

from src.config import load_settings, save_settings
from src.redirector import SystemRedirector


class TorProcessWorker(QThread):
    result_signal = Signal(bool)

    def run(self):
        tor_found = False
        try:
            for proc in psutil.process_iter(['name']):
                name = proc.info['name']
                if name and 'tor' in name.lower():
                    tor_found = True
                    break
        except Exception:
            pass
        self.result_signal.emit(tor_found)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.tor_status = None
        self.startup_checkbox = None
        self.enable_btn = None
        self.info = None
        self.worker = None

        self.old_position = None
        self.settings = load_settings()

        self.redirector = SystemRedirector(
            host=self.settings['tor_host'],
            port=self.settings['tor_port']
        )

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowSystemMenuHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setObjectName("window")
        self.setWindowIcon(QIcon(self.resource_path("assets/torredirect/TorRedirect.ico")))
        self.setFixedSize(480, 400)

        self.setup_ui()
        self.apply_style()
        self.check_tor()
        self.restore_proxy_state()

    def resource_path(self, relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")

        return os.path.join(base_path, relative_path)

    def setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        container = QFrame()
        container.setObjectName("container")

        layout = QVBoxLayout(container)
        layout.setContentsMargins(35, 25, 35, 25)

        top = QHBoxLayout()

        version_label = QLabel("TorRedirect v1")
        version_label.setObjectName("version")

        close = QPushButton("✕")
        close.setObjectName("close_button")
        close.setFixedSize(25, 25)
        close.clicked.connect(self.close)

        top.addWidget(version_label)
        top.addStretch()
        top.addWidget(close)

        title = QLabel("TorRedirect")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("card")
        card.setMinimumHeight(55)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 20, 15, 20)

        self.tor_status = QLabel("Tor: CHECKING...")
        self.tor_status.setAlignment(Qt.AlignCenter)
        self.tor_status.setObjectName("status_checking")
        card_layout.addWidget(self.tor_status)

        self.startup_checkbox = QCheckBox("Launch on Windows startup")
        self.startup_checkbox.setObjectName("startup_check")

        is_startup_enabled = self.settings.get('auto_start', False)
        self.startup_checkbox.setChecked(is_startup_enabled)
        self.startup_checkbox.toggled.connect(lambda checked: [
            self.settings.__setitem__('auto_start', checked),
            save_settings(self.settings),
            self.set_windows_startup(checked)
        ])

        if is_startup_enabled:
            self.set_windows_startup(True)

        buttons = QHBoxLayout()
        buttons.setSpacing(15)

        check = QPushButton("Check Service")
        check.setObjectName("btn_check")

        self.enable_btn = QPushButton("Enable Proxy")
        self.enable_btn.setObjectName("btn_toggle")

        check.clicked.connect(self.check_tor)
        self.enable_btn.clicked.connect(self.toggle_redirect)

        buttons.addWidget(check)
        buttons.addWidget(self.enable_btn)

        self.info = QLabel("System is ready")
        self.info.setObjectName("info_footer")
        self.info.setAlignment(Qt.AlignCenter)

        layout.addLayout(top)
        layout.addSpacing(10)
        layout.addWidget(title)
        layout.addSpacing(20)
        layout.addWidget(card)
        layout.addSpacing(20)
        layout.addLayout(buttons)
        layout.addSpacing(20)
        layout.addWidget(self.startup_checkbox, 0, Qt.AlignCenter)
        layout.addSpacing(15)
        layout.addWidget(self.info)

        outer.addWidget(container)

    def restore_proxy_state(self):
        if self.settings.get('proxy_active', False):
            if self.redirector.enable():
                self.enable_btn.setText("Disable Proxy")
                self.enable_btn.setObjectName("btn_toggle_active")
                self.update_widget_style(self.enable_btn)
                self.info.setText("System traffic automatically redirected")
            else:
                self.settings['proxy_active'] = False
                save_settings(self.settings)

    def get_current_app_path(self):
        if getattr(sys, 'frozen', False):
            return os.path.abspath(sys.executable)
        else:
            app_path = os.path.abspath(sys.argv[0])
            if app_path.endswith('.py'):
                pythonw_path = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
                return f'"{pythonw_path}" "{app_path}"'
            return f'"{app_path}"'

    def set_windows_startup(self, enabled: bool):
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE)
            if enabled:
                winreg.SetValueEx(key, "TorRedirect", 0, winreg.REG_SZ, self.get_current_app_path())
            else:
                try:
                    winreg.DeleteValue(key, "TorRedirect")
                except FileNotFoundError:
                    pass
            winreg.CloseKey(key)
        except Exception as e:
            print(f"Startup error: {e}")

    def update_widget_style(self, widget):
        widget.style().unpolish(widget)
        widget.style().polish(widget)
        widget.update()

    def check_tor(self):
        self.info.setText("Scanning active processes...")
        self.tor_status.setText("Tor: CHECKING...")
        self.tor_status.setObjectName("status_checking")
        self.update_widget_style(self.tor_status)

        self.worker = TorProcessWorker()
        self.worker.result_signal.connect(self.on_check_finished)
        self.worker.start()

    def on_check_finished(self, tor_found):
        if tor_found:
            self.tor_status.setText("Tor: ACTIVE")
            self.tor_status.setObjectName("status_active")
            self.info.setText("Tor service detected. You can now enable the proxy.")
        else:
            self.tor_status.setText("Tor: INACTIVE")
            self.tor_status.setObjectName("status_inactive")
            self.info.setText("Tor process not found. Please start Tor Service or Tor Browser.")
        self.update_widget_style(self.tor_status)

    def toggle_redirect(self):
        if self.enable_btn.text() == "Enable Proxy":
            if self.redirector.enable():
                self.enable_btn.setText("Disable Proxy")
                self.enable_btn.setObjectName("btn_toggle_active")
                self.update_widget_style(self.enable_btn)
                self.info.setText("System traffic successfully redirected")
                self.settings['proxy_active'] = True
                save_settings(self.settings)
            else:
                self.info.setText("Error: Failed to change system settings")
        else:
            self.redirector.disable()
            self.enable_btn.setText("Enable Proxy")
            self.enable_btn.setObjectName("btn_toggle")
            self.update_widget_style(self.enable_btn)
            self.info.setText("System settings reverted to default")
            self.settings['proxy_active'] = False
            save_settings(self.settings)

    def closeEvent(self, event):
        event.ignore()
        self.hide()

    def apply_style(self):
        self.setStyleSheet("""
        #window { 
            background: transparent; 
        }
        #container {
            background: qlineargradient(
                x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #050206,
                stop: 0.4 #0f0514,
                stop: 1 #18031f
            );
            border-radius: 16px;
            border: 1px solid rgba(157, 78, 221, 0.15);
        }
        QLabel { 
            font-family: "Segoe UI", "Inter", "Helvetica Neue", sans-serif;
            color: #f1f2f6; 
        }
        #version {
            color: rgba(255, 255, 255, 0.3);
            font-size: 11px;
            font-weight: 500;
            letter-spacing: 0.5px;
        }
        #title { 
            font-size: 32px; 
            font-weight: 800; 
            letter-spacing: -0.5px;
            color: #ffffff;
        }
        #subtitle {
            font-size: 13px;
            font-weight: 400;
            color: #857e95;
            margin-top: -5px;
        }
        #card {
            background-color: rgba(0, 0, 0, 0.45);
            border: 1px solid rgba(255, 255, 255, 0.04);
            border-radius: 12px;
        }
        #status_checking { 
            font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
            font-size: 20px; 
            font-weight: 700; 
            color: #a29bfe;
            letter-spacing: 0.5px;
        }
        #status_active { 
            font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
            font-size: 20px; 
            font-weight: 700; 
            color: #00ffa3;
            letter-spacing: 0.5px;
        }
        #status_inactive { 
            font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
            font-size: 20px; 
            font-weight: 700; 
            color: #ff4757;
            letter-spacing: 0.5px;
        }
        #proxy_box {
            background-color: rgba(157, 78, 221, 0.05);
            border: 1px solid rgba(157, 78, 221, 0.1);
            border-radius: 8px;
            margin-top: 8px;
        }
        #proxy_text {
            font-family: "JetBrains Mono", "Cascadia Code", "Consolas", monospace;
            font-size: 12px;
            font-weight: 600;
            color: #c77dff;
        }
        QPushButton {
            font-family: "Segoe UI", "Inter", sans-serif;
            font-size: 13px;
            font-weight: 600;
            color: #ffffff;
            border-radius: 10px;
            padding: 12px;
        }
        #btn_check {
            background-color: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.08);
        }
        #btn_check:hover {
            background-color: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.15);
        }
        #btn_toggle {
            background-color: #7b2cbf;
            border: 1px solid #9d4ede;
        }
        #btn_toggle:hover {
            background-color: #9d4ede;
        }
        #btn_toggle_active {
            background-color: #ff4757;
            border: 1px solid #ff6b81;
        }
        #btn_toggle_active:hover {
            background-color: #ff6b81;
        }
        #close_button { 
            background: transparent; 
            color: #857e95;
            font-size: 16px; 
            font-weight: 295;
            border-radius: 8px;
            border: none;
            padding: 0px;
        }
        
        #close_button:hover { 
            background-color: rgba(255, 71, 87, 0.2); 
            color: #ff4757; 
            border: 1px solid rgba(255, 71, 87, 0.3);
        }

        }
        #info_footer {
            font-size: 12px;
            font-weight: 400;
            color: #6d677c;
        }
        """)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.old_position = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_position:
            delta = event.globalPosition().toPoint() - self.old_position
            self.move(self.pos() + delta)
            self.old_position = event.globalPosition().toPoint()