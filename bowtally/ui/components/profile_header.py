# -*- coding: utf-8 -*-
"""Profilkarte über den Tabs eines Bearbeiten-Dialogs: Avatar, Titel, Untertitel, Status-Chips."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from bowtally.ui.components.avatar import InitialsAvatar
from bowtally.ui.components.status_chip import StatusChip


class ProfileHeaderCard(QWidget):
    """`icon` (theme.ICONS name) gives records without a person an icon avatar; without it the
    avatar shows the initials of the title."""

    def __init__(self, icon: str | None = None, parent=None):
        super().__init__(parent, objectName="profileHeaderCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)   # QSS background on a QWidget
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(14)
        self._avatar = InitialsAvatar(size=56, icon=icon)
        self._name = QLabel(objectName="profileHeaderName")
        self._sub = QLabel(objectName="pageSubtitle")
        text = QVBoxLayout()
        text.setSpacing(2)
        text.addWidget(self._name)
        text.addWidget(self._sub)
        self._chips = QHBoxLayout()          # below the name: no overflow on narrow dialogs
        self._chips.setSpacing(6)
        self._chips.addStretch()
        text.addSpacing(4)
        text.addLayout(self._chips)
        self._stats = QHBoxLayout()          # figures at the top right (optional)
        self._stats.setSpacing(24)
        lay.addWidget(self._avatar, 0, Qt.AlignmentFlag.AlignTop)
        lay.addLayout(text, 1)
        lay.addLayout(self._stats)
        lay.setAlignment(self._stats, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignRight)

    def set_stats(self, stats: list[tuple[str, str]]) -> None:
        """stats: [(caption, value)], shown right-aligned at the top of the card."""
        while self._stats.count():
            item = self._stats.takeAt(0)
            if w := item.widget():
                w.setParent(None)
                w.deleteLater()
        for caption, value in stats:
            box = QWidget()
            box_lay = QVBoxLayout(box)
            box_lay.setContentsMargins(0, 0, 0, 0)
            box_lay.setSpacing(0)
            box_lay.addWidget(QLabel(value, objectName="profileHeaderStat",
                                     alignment=Qt.AlignmentFlag.AlignRight))
            box_lay.addWidget(QLabel(caption, objectName="pageSubtitle",
                                     alignment=Qt.AlignmentFlag.AlignRight))
            self._stats.addWidget(box)

    def set_profile(self, title: str, subtitle: str, chips: list[tuple[str, str]]) -> None:
        """chips: [(text, kind)] with the kinds of StatusChip."""
        self._avatar.set_name(title)
        self._name.setText(title)
        self._sub.setText(subtitle)
        self._sub.setVisible(bool(subtitle))
        while self._chips.count() > 1:          # the stretch stays last
            item = self._chips.takeAt(0)
            if w := item.widget():
                w.setParent(None)       # gone for findChildren right away
                w.deleteLater()
        for n, (text, kind) in enumerate(chips):
            self._chips.insertWidget(n, StatusChip(text, kind))
