from __future__ import annotations

from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import QAction, QColor, QFont, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMenu,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

import config
import shortcuts_data
import snap_manager

BG_COLOR = QColor(20, 20, 28, 204)  # alpha 204 ≈ 80%
BORDER_RADIUS = 12

ROW_STYLESHEET = """
QLabel#header {
    color: #9CDCFE;
    font-weight: 600;
    font-size: 11pt;
    padding: 6px 4px 2px 4px;
}
QLabel#keychip {
    background: rgba(50, 50, 62, 230);
    color: #FFFFFF;
    border: 1px solid rgba(120, 120, 140, 200);
    border-radius: 4px;
    padding: 2px 8px;
    font-family: 'Cascadia Mono','Consolas','Courier New';
    font-size: 10pt;
}
QLabel#desc {
    color: #DCDCDC;
    font-size: 10pt;
}
QLabel#title {
    color: #FFFFFF;
    font-weight: 700;
    font-size: 12pt;
    padding: 0px;
}
QPushButton#closebtn {
    background: transparent;
    color: #DDDDDD;
    border: none;
    font-size: 14pt;
    padding: 0 6px;
}
QPushButton#closebtn:hover { color: #FF6B6B; }
QScrollBar:vertical {
    background: transparent;
    width: 8px;
    margin: 4px 2px 4px 0;
}
QScrollBar::handle:vertical {
    background: rgba(140, 140, 160, 160);
    border-radius: 4px;
    min-height: 24px;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: transparent; }
"""


class ShortcutsWidget(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setWindowTitle("Claude 快捷键")

        self._drag_offset: QPoint | None = None
        self._cfg = config.load()
        size = self._cfg.get("size") or [380, 720]
        self.resize(QSize(int(size[0]), int(size[1])))

        self._build_ui()
        self._restore_position()

    # ---------- UI ----------
    def _build_ui(self) -> None:
        self.setStyleSheet(ROW_STYLESHEET)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        outer.setSpacing(6)

        # Title bar
        bar = QHBoxLayout()
        bar.setContentsMargins(2, 0, 2, 0)
        title = QLabel("Claude 快捷键")
        title.setObjectName("title")
        bar.addWidget(title)
        bar.addStretch(1)
        hint = QLabel("Ctrl+Alt+H 切换")
        hint.setStyleSheet("color: #888; font-size: 9pt;")
        bar.addWidget(hint)
        close_btn = QPushButton("✕")
        close_btn.setObjectName("closebtn")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setFixedSize(22, 22)
        close_btn.clicked.connect(self.hide)
        bar.addWidget(close_btn)
        outer.addLayout(bar)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.viewport().setStyleSheet("background: transparent;")

        content = QWidget()
        content.setStyleSheet("background: transparent;")
        col = QVBoxLayout(content)
        col.setContentsMargins(0, 0, 4, 0)
        col.setSpacing(2)

        try:
            categories = shortcuts_data.load_categories()
        except (OSError, ValueError) as exc:
            err = QLabel(f"无法加载 shortcuts.json: {exc}")
            err.setStyleSheet("color: #FF8888;")
            col.addWidget(err)
            categories = []

        for cat in categories:
            header = QLabel(cat.get("title", ""))
            header.setObjectName("header")
            col.addWidget(header)
            for item in cat.get("items", []):
                col.addWidget(self._build_row(item.get("keys", ""), item.get("desc", "")))

        col.addStretch(1)
        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

    def _build_row(self, keys: str, desc: str) -> QWidget:
        row = QWidget()
        row.setStyleSheet("background: transparent;")
        h = QHBoxLayout(row)
        h.setContentsMargins(4, 2, 4, 2)
        h.setSpacing(8)

        chip = QLabel(keys)
        chip.setObjectName("keychip")
        chip.setMinimumWidth(110)
        chip.setMaximumWidth(170)
        chip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chip.setSizePolicy(chip.sizePolicy().horizontalPolicy(), chip.sizePolicy().verticalPolicy())
        h.addWidget(chip, 0)

        text = QLabel(desc)
        text.setObjectName("desc")
        text.setWordWrap(True)
        text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        h.addWidget(text, 1)

        return row

    # ---------- Painting ----------
    def paintEvent(self, _event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(BG_COLOR)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(self.rect(), BORDER_RADIUS, BORDER_RADIUS)

    # ---------- Drag ----------
    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton and self._drag_offset is not None:
            self._drag_offset = None
            snap_manager.snap_to_edges(self)
            self._persist_position()
            event.accept()
        super().mouseReleaseEvent(event)

    # ---------- Context menu ----------
    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        act_hide = QAction("隐藏", menu)
        act_hide.triggered.connect(self.hide)
        menu.addAction(act_hide)

        menu.addSeparator()

        for label, dx, dy in (
            ("贴到左边", -10000, 0),
            ("贴到右边", 10000, 0),
            ("贴到顶部", 0, -10000),
            ("贴到底部", 0, 10000),
        ):
            act = QAction(label, menu)
            act.triggered.connect(lambda _=False, dx=dx, dy=dy: self._dock_to(dx, dy))
            menu.addAction(act)

        menu.exec(event.globalPos())

    def _dock_to(self, dx: int, dy: int) -> None:
        pos = self.pos()
        self.move(pos.x() + dx, pos.y() + dy)
        snap_manager.snap_to_edges(self)
        self._persist_position()

    # ---------- Public API ----------
    def toggle_visibility(self) -> None:
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.raise_()

    # ---------- Position persistence ----------
    def _restore_position(self) -> None:
        pos = self._cfg.get("pos")
        size = self.size()
        if pos and isinstance(pos, list) and len(pos) == 2:
            qp = QPoint(int(pos[0]), int(pos[1]))
            if snap_manager.position_on_any_screen(qp, size.width(), size.height()):
                self.move(qp)
                return
        self.move(snap_manager.default_position(size.width(), size.height()))

    def _persist_position(self) -> None:
        self._cfg["pos"] = [self.x(), self.y()]
        self._cfg["size"] = [self.width(), self.height()]
        config.save(self._cfg)

    def moveEvent(self, event) -> None:
        super().moveEvent(event)
        # Drag end already persists; movements from snap also pass through here harmlessly.

    def closeEvent(self, event) -> None:
        self._persist_position()
        super().closeEvent(event)
