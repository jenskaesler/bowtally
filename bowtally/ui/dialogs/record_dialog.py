# -*- coding: utf-8 -*-
"""Base modal dialog for creating / editing a single record.

Subclass pattern:
    def __init__(self, record=None, parent=None):
        self._record = record           # set before super()
        super().__init__(title, ...)
        if record:
            self.form.set_values({...})
        self._baseline = self.form.snapshot()
        self.saved_id = None

    def _setup_form(self):              # add fields + optionally append to _body_layout
        self.form.add(...)

    def _do_save(self) -> bool:
        ...save...; self.saved_id = ...; return True
"""
from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import (QApplication, QDialog, QFrame, QHBoxLayout, QLabel,
                               QPlainTextEdit, QScrollArea, QTextEdit, QVBoxLayout, QWidget)

from bowtally.ui import button, mark_dirty
from bowtally.ui.components.confirm_dialog import ConfirmDialog
from bowtally.ui.components.form_field import Form
from bowtally.ui.constants import SETTINGS_COMBO_W, SETTINGS_LABEL_W

SIZE_VERSION = 2
_DISCARD_TITLE = "Änderungen verwerfen?"
_DISCARD_TEXT = "Es gibt ungespeicherte Änderungen. Trotzdem schließen?"


class RecordDialog(QDialog):
    def __init__(self, title: str, read_only: bool = False,
                 read_only_hint: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(400)

        self._read_only = read_only
        self._baseline: tuple = ()
        self._dirty_wired = False
        self.saved_id = None    # set by _do_save(); also used by _record_id to update (not duplicate) on re-save

        self.form = Form(label_width=SETTINGS_LABEL_W, combo_width=SETTINGS_COMBO_W)

        body = QWidget()
        self._body_layout = QVBoxLayout(body)
        self._body_layout.setContentsMargins(0, 0, 0, 0)
        self._body_layout.setSpacing(10)
        self._body_layout.addWidget(self.form)

        self._setup_form()

        if read_only:
            self.form.set_read_only(True)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(body)
        self._body, self._scroll = body, scroll

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setObjectName("separator")

        self._save_btn = button("Speichern", self._on_save, "primary")
        self._save_btn.setEnabled(False)
        close_btn = button("Schließen", self._on_close)

        self._footer_layout = QHBoxLayout()
        self._footer_layout.addStretch()
        self._footer_layout.addWidget(self._save_btn)
        self._footer_layout.addWidget(close_btn)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)
        if read_only_hint:
            hint_lbl = QLabel(read_only_hint, objectName="readOnlyHint")
            hint_lbl.setWordWrap(True)
            hint_lbl.setContentsMargins(8, 6, 8, 6)
            lay.addWidget(hint_lbl)
        lay.addWidget(scroll, 1)
        lay.addWidget(sep)
        lay.addLayout(self._footer_layout)

    def set_header(self, card: QWidget, grow_default: bool = True) -> None:
        """Profile card above the form or tabs, fixed (not scrolled), below a read-only hint.
        Call right after super().__init__(). The default height of the dialog grows by the card
        (default sizes were chosen without it) unless `grow_default` is off."""
        lay = self.layout()
        lay.insertWidget(lay.indexOf(self._scroll), card)
        if grow_default:
            width, height = getattr(self, "_default_size", (560, 0))
            self._default_size = (width, height + card.sizeHint().height() + lay.spacing())

    @property
    def _size_name(self) -> str:
        """Key of the saved size; a subclass sets a new name to make a new default size apply."""
        return type(self).__name__

    def showEvent(self, event):
        super().showEvent(event)
        s = QSettings("BowTally", "BowTally")
        if s.value("dialogs/size_version", 0, type=int) < SIZE_VERSION:
            s.remove("dialogs")     # sizes saved before the content-based default would hide fields
            s.setValue("dialogs/size_version", SIZE_VERSION)
        key = f"dialogs/{self._size_name}"
        w = s.value(f"{key}/width", type=int)
        h = s.value(f"{key}/height", type=int)
        if w and h:
            self.resize(w, h)
        else:
            dw, dh = getattr(self, "_default_size", (560, 0))
            chrome = self.sizeHint() - self._scroll.sizeHint()    # margins, hint, separator, footer
            body = self._body.sizeHint()
            screen = QApplication.primaryScreen().availableGeometry()
            self.resize(min(max(dw, body.width() + chrome.width()), int(screen.width() * 0.9)),
                        min(max(dh, body.height() + chrome.height()), int(screen.height() * 0.9)))
        p = self.parent()
        if p:
            pg = p.window().geometry()
            sg = self.geometry()
            self.move(pg.x() + (pg.width() - sg.width()) // 2,
                      pg.y() + (pg.height() - sg.height()) // 2)
        self.form.focus_first()
        if not self._dirty_wired:       # subclasses add more forms while building, so wire on first show
            self._dirty_wired = True
            for form in self.findChildren(Form):
                form.changed.connect(self._update_dirty)
        self._update_dirty()

    @property
    def _record_id(self):
        """Id to save against: the id from a previous save in this session, else the
        original record's id (None for a brand-new record). Use this instead of
        `self._record.id if self._record else None` in _do_save() so that saving again
        after the form stayed open updates the same record instead of creating a duplicate."""
        if self.saved_id is not None:
            return self.saved_id
        record = getattr(self, "_record", None)
        return record.id if record is not None else None

    def _update_dirty(self):
        dirty = self._is_dirty()
        mark_dirty(self._save_btn, dirty)
        self._save_btn.setEnabled(dirty and not self._read_only)

    def done(self, result):
        s = QSettings("BowTally", "BowTally")
        key = f"dialogs/{self._size_name}"
        s.setValue(f"{key}/width", self.width())
        s.setValue(f"{key}/height", self.height())
        super().done(result)

    def set_left_footer_widget(self, widget) -> None:
        """Insert a widget at the left of the footer row (before the stretch)."""
        self._footer_layout.insertWidget(0, widget)

    def _setup_form(self) -> None:
        """Override to add fields to self.form and optional widgets to self._body_layout."""

    def _do_save(self) -> bool:
        """Override: save the record; return True on success, False to stay open."""
        return False

    def _is_dirty(self) -> bool:
        return not self._read_only and self.form.snapshot() != self._baseline

    def _on_save(self):
        if not self.form.validate():
            return
        if self._do_save():
            # Stays open: reset the dirty baseline to the just-saved state instead of closing.
            self._baseline = self.form.snapshot()
            self._update_dirty()

    def _on_close(self):
        if self._is_dirty() and not ConfirmDialog.ask(
                self, _DISCARD_TITLE, _DISCARD_TEXT, "Verwerfen", destructive=False):
            return
        self.accept() if self.saved_id is not None else self.reject()

    def closeEvent(self, event):
        if self._is_dirty() and not ConfirmDialog.ask(
                self, _DISCARD_TITLE, _DISCARD_TEXT, "Verwerfen", destructive=False):
            event.ignore()
            return
        s = QSettings("BowTally", "BowTally")
        key = f"dialogs/{self._size_name}"
        s.setValue(f"{key}/width", self.width())
        s.setValue(f"{key}/height", self.height())
        # Closing via the window's X button (not the Schließen button) must still report
        # whether something was saved, like _on_close() does, so callers checking
        # `dlg.exec() and dlg.saved_id` keep working regardless of how the dialog closed.
        self.setResult(QDialog.DialogCode.Accepted if self.saved_id is not None
                       else QDialog.DialogCode.Rejected)
        event.accept()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not isinstance(QApplication.focusWidget(), (QTextEdit, QPlainTextEdit)):
                if not self._read_only:
                    self._on_save()
                return
        elif event.key() == Qt.Key.Key_Escape:
            self._on_close()
            return
        super().keyPressEvent(event)
