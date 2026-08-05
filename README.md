\# TorRedirect v1.0 🚀



\[!\[Python Version](https://shields.io)](https://python.org)

\[!\[Framework](https://shields.io)](https://qt.io)

\[!\[Platform](https://shields.io)](https://microsoft.com)

\[!\[License](https://shields.io)](LICENSE)



An elegant, cyber-themed Windows system proxy redirector tailored for local Tor services. It automatically routes your global Windows OS internet traffic through a SOCKS5 proxy while providing a sleek, modern, borderless GUI interface with system tray management.



\---



\## ✨ Features



\- \*\*Global Proxy Toggle\*\*: Easily route all your Windows system traffic through your local Tor instance.

\- \*\*Background Worker\*\*: Scans running OS processes via `psutil` asynchronously to check if the Tor daemon is alive without freezing the UI.

\- \*\*Windows Startup Integration\*\*: Toggle an elegant custom checkbox to easily register or unregister the app in the Windows Registry (`HKCU\\...\\Run`) for automated startup.

\- \*\*State Persistence\*\*: Remembers your proxy status and startup choices across system reboots using a local JSON configuration.

\- \*\*System Tray Management\*\*: Fully custom frameless window minimizing natively to the system tray (`pystray`), allowing background activity and safe teardown via custom tray context menus.



\---



\## 🛠️ Project Architecture



```text

TorRedirect/

│

├── main.py               # Application entry point and tray orchestration

│

├── src/

│   ├── config.py         # JSON-based settings storage \& path frozen resolutions

│   ├── redirector.py     # Registry manipulation for Windows proxy settings via winreg \& ctypes

│   ├── tray.py           # Native system tray background threads

│   └── ui.py             # Frameless MainWindow, Qt stylesheet (QSS) design \& workers

│

└── assets/

&#x20;   ├── tray/

&#x20;   │   └── icon.png      # System tray layout graphics

&#x20;   └── torredirect/

&#x20;       └── TorRedirect.ico # Executable custom icon asset

```



\---



\## 🚀 Installation \& Local Launch



1\. \*\*Clone the repository\*\*:

&#x20;  ```bash

&#x20;  git clone https://github.com

&#x20;  cd TorRedirect

&#x20;  ```



2\. \*\*Install core requirements\*\*:

&#x20;  Ensure you are running \*\*Python 3.10\*\* on Windows:

&#x20;  ```bash

&#x20;  pip install -r requirements.txt

&#x20;  ```



3\. \*\*Run via Interpreter\*\*:

&#x20;  ```bash

&#x20;  python main.py

&#x20;  ```



\---



\## 📦 Standalone Compilation (Nuitka)



The application can be compiled into a single, high-performance, compact executable binary (`.exe`) using \*\*Nuitka\*\*.



\### Prerequisites



Ensure compression modules are available on your system before beginning:

```bash

pip install zstandard

```



\*Note: Nuitka utilizes the \*\*Dependency Walker\*\* utility on Windows to parse native binaries. If your direct connection drops out, manually pull down `depends22\_x64.zip` from its official site and store it inside your local Nuitka cache location (`%LocalAppData%\\Nuitka\\Nuitka\\Cache\\downloads\\depends\\x86\_64\\`).\*



\### Compilation Command



Execute this line directly in your terminal:

```bash

python -m nuitka --standalone --onefile --windows-console-mode=disable --windows-icon-from-ico="assets/torredirect/TorRedirect.ico" --include-data-dir="assets=assets" main.py

```



Once done, find your final single artifact bundle ready to distribute inside your project workspace root or the `.dist` folder.



\---



\## 🔒 License



Distributed under the MIT License. See `LICENSE` for more information.



