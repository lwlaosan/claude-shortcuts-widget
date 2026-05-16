from __future__ import annotations

from PySide6.QtCore import QPoint
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QWidget

SNAP_THRESHOLD = 30


def snap_to_edges(widget: QWidget) -> QPoint:
    """Snap widget to the nearest screen edge if within SNAP_THRESHOLD pixels.

    Uses availableGeometry so it respects the Windows taskbar.
    Returns the final position (already applied via widget.move).
    """
    g = widget.frameGeometry()
    screen = QGuiApplication.screenAt(g.center()) or QGuiApplication.primaryScreen()
    if screen is None:
        return widget.pos()

    sg = screen.availableGeometry()
    x, y = g.x(), g.y()
    w, h = g.width(), g.height()

    if abs(x - sg.left()) < SNAP_THRESHOLD:
        x = sg.left()
    elif abs(sg.right() - (x + w)) < SNAP_THRESHOLD:
        x = sg.right() - w

    if abs(y - sg.top()) < SNAP_THRESHOLD:
        y = sg.top()
    elif abs(sg.bottom() - (y + h)) < SNAP_THRESHOLD:
        y = sg.bottom() - h

    # Keep within screen bounds even when not snapping
    x = max(sg.left(), min(x, sg.right() - w))
    y = max(sg.top(), min(y, sg.bottom() - h))

    widget.move(x, y)
    return widget.pos()


def default_position(width: int, height: int) -> QPoint:
    """Right-side, vertically centered on the primary monitor."""
    screen = QGuiApplication.primaryScreen()
    sg = screen.availableGeometry()
    x = sg.right() - width - 20
    y = sg.top() + (sg.height() - height) // 2
    return QPoint(x, y)


def position_on_any_screen(pos: QPoint, width: int, height: int) -> bool:
    """True if the given top-left position lies on some currently connected screen."""
    for screen in QGuiApplication.screens():
        sg = screen.availableGeometry()
        # require at least the top-left corner inside an available area
        if sg.contains(pos) and sg.contains(QPoint(pos.x() + width - 1, pos.y() + height - 1)):
            return True
    return False
