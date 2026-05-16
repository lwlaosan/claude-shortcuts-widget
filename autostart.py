from __future__ import annotations

import sys
from pathlib import Path

APP_NAME = "ClaudeShortcutsWidget"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def _command() -> str:
    """The command to register at startup.

    - If running from a PyInstaller .exe: that .exe path.
    - If running from source: pythonw.exe + path to main.py (no console window).
    """
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'

    exe = sys.executable
    # Prefer pythonw.exe to avoid a console window on autostart
    pyw = Path(exe).with_name("pythonw.exe")
    interpreter = str(pyw) if pyw.exists() else exe
    script = Path(__file__).resolve().parent / "main.py"
    return f'"{interpreter}" "{script}"'


def enable() -> None:
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, _command())


def disable() -> None:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
            winreg.DeleteValue(key, APP_NAME)
    except FileNotFoundError:
        pass


def is_enabled() -> bool:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, APP_NAME)
            return bool(value)
    except FileNotFoundError:
        return False
