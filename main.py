from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QApplication, QMessageBox

import hotkey_manager
from tray import Tray
from widget import ShortcutsWidget


def main() -> int:
    # DPI policy must be set before QApplication
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)  # hide-to-tray should not exit

    widget = ShortcutsWidget()
    widget.show()

    bridge = hotkey_manager.HotkeyBridge()
    bridge.toggled.connect(widget.toggle_visibility)

    def _hotkey_error(exc: Exception) -> None:
        # Surfaced once when the listener thread cannot register the hotkey.
        QMessageBox.warning(
            None,
            "Claude 快捷键",
            f"全局热键 Ctrl+Alt+H 注册失败:\n{exc}\n\n"
            "你仍可通过托盘菜单显示/隐藏窗口。某些系统需要以管理员身份运行。",
        )

    hotkey_manager.start(bridge, on_error=_hotkey_error)

    tray = Tray(
        app,
        on_show=lambda: (widget.show(), widget.raise_()),
        on_hide=widget.hide,
        on_quit=app.quit,
    )
    # Keep a reference so the tray icon is not GC'd
    app._tray = tray  # type: ignore[attr-defined]

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
