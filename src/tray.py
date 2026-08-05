import os
from PIL import Image
import pystray
from PySide6.QtCore import QMetaObject, Qt, Q_ARG


class SystemTrayManager:
    def __init__(self, main_window):
        self.main_window = main_window
        self.icon = None
        self._create_tray()

    def _create_tray(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        icon_path = os.path.join(base_dir, "assets", "tray", "icon.png")

        if os.path.exists(icon_path):
            image = Image.open(icon_path)
        else:
            image = Image.new('RGB', (32, 32), color=(123, 44, 191))

        menu = pystray.Menu(
            pystray.MenuItem("Показать", self._show_window, default=True),
            pystray.MenuItem("Выход", self._exit_application)
        )

        self.icon = pystray.Icon("TorRedirect", image, "TorRedirect", menu)

    def run(self):
        self.icon.run_detached()

    def _show_window(self):
        QMetaObject.invokeMethod(self.main_window, "show", Qt.QueuedConnection)
        QMetaObject.invokeMethod(self.main_window, "activateWindow", Qt.QueuedConnection)

    def _exit_application(self):
        self.icon.stop()
        QMetaObject.invokeMethod(self.main_window, "close", Qt.QueuedConnection)
