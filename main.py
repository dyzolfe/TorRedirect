import sys
from PySide6.QtWidgets import QApplication
from src.ui import MainWindow
from src.tray import SystemTrayManager

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    window = MainWindow()
    window.show()

    tray = SystemTrayManager(window)
    tray.run()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
