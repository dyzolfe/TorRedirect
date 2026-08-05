# TorRedirect v1.0

A Windows system proxy redirector for local Tor services. It automatically routes global OS internet traffic through a SOCKS5 proxy using winreg and ctypes, and manages background execution via the system tray.

## Features

- **Global Proxy Toggle**: Routes Windows system traffic via SOCKS5 to a local Tor instance.
- **Background Monitoring**: Asynchronous process checking using `psutil` to verify Tor status.
- **Windows Startup**: Automatically registers or removes the application from the Windows registry.
- **State Persistence**: Saves proxy status and startup choices in a local JSON configuration.
- **System Tray Management**: Runs in the background and restores or closes the window via the tray icon.

