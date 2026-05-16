from __future__ import annotations

from typing import Callable

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QApplication, QMenu, QStyle, QSystemTrayIcon

import autostart


class Tray:
    def __init__(
        self,
        app: QApplication,
        on_show: Callable[[], None],
        on_hide: Callable[[], None],
        on_quit: Callable[[], None],
        icon: QIcon | None = None,
    ) -> None:
        if icon is None:
            icon = app.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon)
        self.icon = QSystemTrayIcon(icon)
        self.icon.setToolTip("Claude 快捷键 (Ctrl+Alt+H)")

        menu = QMenu()
        act_show = QAction("显示窗口", menu)
        act_show.triggered.connect(on_show)
        menu.addAction(act_show)

        act_hide = QAction("隐藏窗口", menu)
        act_hide.triggered.connect(on_hide)
        menu.addAction(act_hide)

        menu.addSeparator()

        self.act_autostart = QAction("开机自启动", menu, checkable=True)
        self.act_autostart.setChecked(autostart.is_enabled())
        self.act_autostart.toggled.connect(self._toggle_autostart)
        menu.addAction(self.act_autostart)

        menu.addSeparator()

        act_quit = QAction("退出", menu)
        act_quit.triggered.connect(on_quit)
        menu.addAction(act_quit)

        self.icon.setContextMenu(menu)
        self.icon.activated.connect(lambda reason:
                                    on_show() if reason == QSystemTrayIcon.ActivationReason.Trigger else None)
        self.icon.show()

    def _toggle_autostart(self, checked: bool) -> None:
        try:
            if checked:
                autostart.enable()
            else:
                autostart.disable()
        except Exception:
            # Roll back the checkbox if the operation failed
            self.act_autostart.blockSignals(True)
            self.act_autostart.setChecked(autostart.is_enabled())
            self.act_autostart.blockSignals(False)
