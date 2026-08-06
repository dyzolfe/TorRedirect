import sys
import os
import ctypes

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon

from src.ui import MainWindow
from src.tray import SystemTrayManager


def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


def main():
    if sys.platform == "win32":
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "TorRedirect.App"
        )

    app = QApplication(sys.argv)

    app.setWindowIcon(
        QIcon(resource_path("assets/torredirect/TorRedirect.ico"))
    )

    app.setQuitOnLastWindowClosed(False)

    window = MainWindow()
    window.show()

    tray = SystemTrayManager(window)
    tray.run()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()