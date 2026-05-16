from __future__ import annotations

import threading
from typing import Callable

from PySide6.QtCore import QObject, Signal


class HotkeyBridge(QObject):
    """Bridges background-thread hotkey events into the Qt main thread.

    Emit `toggled` from any thread; connected slots run via QueuedConnection.
    """

    toggled = Signal()


_started = False
_thread: threading.Thread | None = None


def start(bridge: HotkeyBridge, combo: str = "ctrl+alt+h",
          on_error: Callable[[Exception], None] | None = None) -> None:
    global _started, _thread
    if _started:
        return
    _started = True

    def run() -> None:
        try:
            import keyboard  # imported in worker thread to keep main import light
            keyboard.add_hotkey(combo, lambda: bridge.toggled.emit())
            keyboard.wait()
        except Exception as exc:  # pragma: no cover - environment dependent
            if on_error:
                on_error(exc)

    _thread = threading.Thread(target=run, name="hotkey-listener", daemon=True)
    _thread.start()
