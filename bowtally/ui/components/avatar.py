# -*- coding: utf-8 -*-
"""Kreisförmiger Avatar mit den Initialen eines Namens."""
import zlib

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QLabel

from bowtally.ui import theme


def _palette() -> list[str]:
    t = theme.current()
    return [t["primary"], t["secondary"], theme.GOLD, theme.SUCCESS, theme.WARNING, theme.BRONZE]


def initials(name: str) -> str:
    """First letter of the first and of the last word, e.g. "Anna Alt" -> "AA"."""
    parts = [p for p in (name or "").replace(",", " ").split() if p]
    if not parts:
        return "?"
    return (parts[0][0] + (parts[-1][0] if len(parts) > 1 else "")).upper()


class InitialsAvatar(QLabel):
    """Filled circle with the initials; the colour is derived from the name, so the same name
    always gets the same colour (crc32, stable across runs unlike hash()). With `icon` (a name
    from theme.ICONS) the circle is the primary colour and shows that icon instead - for
    records that are not persons."""

    def __init__(self, name: str = "", size: int = 56, parent=None, icon: str | None = None):
        super().__init__(parent)
        self._name = name
        self._icon = icon
        self.setFixedSize(size, size)
        theme.notifier.changed.connect(self.update)      # Qt disconnects on destroy

    def set_name(self, name: str) -> None:
        self._name = name or ""
        self.update()

    def paintEvent(self, _event):
        palette = _palette()
        color = (QColor(palette[0]) if self._icon else
                 QColor(palette[zlib.crc32(self._name.encode("utf-8")) % len(palette)]))
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        p.drawEllipse(self.rect())
        if self._icon:
            size = int(self.height() * 0.5)
            pix = theme.pixmap(self._icon, "#ffffff", size)
            p.drawPixmap((self.width() - size) // 2, (self.height() - size) // 2, pix)
            p.end()
            return
        f = self.font()
        f.setBold(True)
        f.setPointSizeF(self.height() * 0.3)
        p.setFont(f)
        p.setPen(QColor("white"))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, initials(self._name))
        p.end()
