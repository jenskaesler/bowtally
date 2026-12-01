# -*- coding: utf-8 -*-
"""Mehrzeiliges Textfeld mit Formatierungsleiste (fett, kursiv, unterstrichen, Listen,
Links, Bilder).

Drop-in für QPlainTextEdit: toPlainText() liefert den Text mit der Auszeichnung aus
services.markup, setPlainText() liest sie ein. Die Leiste sitzt im oberen Rand des Feldes.
Bilder liegen als Dateien unter <Datenordner>/text_images und werden per Name referenziert.
"""
import shutil
import uuid
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import (QDesktopServices, QIcon, QFont, QImage, QTextCharFormat,
                           QTextCursor, QTextImageFormat, QTextListFormat)
from PySide6.QtWidgets import (QApplication, QFileDialog, QHBoxLayout, QInputDialog, QTextEdit,
                               QToolButton, QWidget)

from bowtally.services import markup
from bowtally.ui import theme

_LIST_STYLES = {"ul": QTextListFormat.Style.ListDisc, "ol": QTextListFormat.Style.ListDecimal}
TOOLBAR_H = 32
_PAD = (10, 6)        # text inset like the QSS padding of the other inputs (x, y)
_IMAGE_DISPLAY_W = 420
_SOFT_BREAK = " "
_OBJECT = "￼"    # placeholder character of an inline image


class MarkdownEdit(QTextEdit):
    def __init__(self, text: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("markdownEdit")      # QSS: no padding, the margins below replace it
        self.setTabChangesFocus(True)
        self._bar = QWidget(self, objectName="mdToolbar")
        self._bar.setAutoFillBackground(True)
        lay = QHBoxLayout(self._bar)
        lay.setContentsMargins(6, 4, 6, 4)
        lay.setSpacing(4)
        self._buttons = {}
        for key, label, tip, slot, checkable in (
                ("b", "F", "Fett (Strg+B)", lambda: self._toggle("b"), True),
                ("i", "K", "Kursiv (Strg+I)", lambda: self._toggle("i"), True),
                ("u", "U", "Unterstrichen", lambda: self._toggle("u"), True),
                ("ul", "", "Aufzählung", lambda: self._list("ul"), True),
                ("ol", "", "Nummerierung", lambda: self._list("ol"), True),
                ("a", "", "Link einfügen (Strg+K); Strg+Klick öffnet einen Link",
                 self._insert_link, False),
                ("img", "", "Bild aus Datei einfügen; Screenshots lassen sich auch direkt "
                 "einfügen (Strg+V)", self._insert_image_file, False)):
            btn = QToolButton(objectName="mdButton", toolTip=tip, checkable=checkable)
            btn.setText(label)
            btn.setFixedSize(26, 22)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            f = btn.font()
            f.setBold(key == "b")
            f.setItalic(key == "i")
            f.setUnderline(key == "u")
            btn.setFont(f)
            btn.clicked.connect(slot)
            lay.addWidget(btn)
            self._buttons[key] = btn
        lay.addStretch()
        theme.notifier.changed.connect(self._update_icons)   # Qt disconnects on destroy
        self._update_icons()
        self._set_margins(True)
        self.cursorPositionChanged.connect(self._sync_buttons)
        self.currentCharFormatChanged.connect(self._sync_buttons)
        self.setPlainText(text)

    # ------------------------------------------------------------ value
    def setPlainText(self, text: str | None) -> None:       # noqa: N802 (Qt API)
        doc = self.document()
        doc.clear()
        cur = QTextCursor(doc)
        current_list = None
        for n, line in enumerate(markup.parse(text or "")):
            if n:
                cur.insertBlock()
            cur.setBlockFormat(cur.blockFormat().__class__())
            if line.kind == "p":
                current_list = None
            elif current_list is not None and current_list.format().style() == _LIST_STYLES[line.kind]:
                current_list.add(cur.block())
            else:
                current_list = cur.createList(_LIST_STYLES[line.kind])
            for span in line.spans:
                if span.image:
                    self._insert_image(cur, span.image, span.text)
                else:
                    cur.insertText(span.text, _format(span))
        cur.movePosition(QTextCursor.MoveOperation.Start)
        self.setTextCursor(cur)
        doc.setModified(False)

    def toPlainText(self) -> str:       # noqa: N802 (Qt API)
        lines, count = [], 0
        block = self.document().firstBlock()
        while block.isValid():
            spans = []
            it = block.begin()
            while not it.atEnd():
                frag = it.fragment()
                fmt = frag.charFormat()
                if fmt.isImageFormat():
                    img = fmt.toImageFormat()
                    spans.append(markup.Span(img.property(_ALT_PROPERTY) or "",
                                             image=Path(img.name()).name))
                    it += 1
                    continue
                for k, part in enumerate(frag.text().replace(_OBJECT, "").split(_SOFT_BREAK)):
                    if k:
                        spans.append(None)      # soft line break
                    span = markup.Span(part, fmt.font().bold(), fmt.fontItalic(),
                                       bool(fmt.property(_UNDERLINE_PROPERTY)),
                                       href=fmt.anchorHref() if fmt.isAnchor() else "")
                    prev = spans[-1] if spans else None
                    if prev is not None and not prev.image and \
                            (prev.b, prev.i, prev.u, prev.href) == (span.b, span.i, span.u, span.href):
                        spans[-1] = markup.Span(prev.text + part, span.b, span.i, span.u, span.href)
                    else:
                        spans.append(span)
                it += 1
            text_list = block.textList()
            style = text_list.format().style() if text_list else None
            count = count + 1 if style == _LIST_STYLES["ol"] else 0
            prefix = ("- " if style == _LIST_STYLES["ul"] else f"{count}. " if count else "")
            text = "".join("\n" if sp is None else markup.span_markup(sp) for sp in spans)
            lines.append(prefix + text if text.strip() else text)
            block = block.next()
        return "\n".join(lines)

    def setReadOnly(self, read_only: bool) -> None:       # noqa: N802 (Qt API)
        super().setReadOnly(read_only)
        self._bar.setVisible(not read_only)
        self._set_margins(not read_only)

    def _update_icons(self):
        t = theme.current()
        for key, name in _ICONS.items():
            icon = theme.icon(name, t["text"], selected_color=t["primary"])
            icon.addPixmap(theme.pixmap(name, t["primary"], 20), QIcon.Mode.Normal, QIcon.State.On)
            self._buttons[key].setIcon(icon)
            self._buttons[key].setIconSize(QSize(16, 16))

    def _set_margins(self, with_bar: bool):
        self.setViewportMargins(_PAD[0], _PAD[1] + (TOOLBAR_H if with_bar else 0), _PAD[0], _PAD[1])

    # ------------------------------------------------------------ toolbar
    def resizeEvent(self, e):
        super().resizeEvent(e)
        fw = self.frameWidth()
        self._bar.setGeometry(fw, fw, self.width() - 2 * fw, TOOLBAR_H)

    def keyPressEvent(self, e):
        if e.modifiers() & Qt.KeyboardModifier.ControlModifier and not self.isReadOnly():
            if e.key() in (Qt.Key.Key_B, Qt.Key.Key_I):
                self._toggle("b" if e.key() == Qt.Key.Key_B else "i")
                return
            if e.key() == Qt.Key.Key_K:
                self._insert_link()
                return
        super().keyPressEvent(e)

    def mouseReleaseEvent(self, e):
        super().mouseReleaseEvent(e)
        href = self.anchorAt(e.position().toPoint())
        if href and (e.modifiers() & Qt.KeyboardModifier.ControlModifier or self.isReadOnly()):
            QDesktopServices.openUrl(QUrl.fromUserInput(href))

    def _toggle(self, key: str):
        fmt = QTextCharFormat()
        if key == "b":
            fmt.setFontWeight(QFont.Weight.Normal if self.fontWeight() >= QFont.Weight.Bold
                              else QFont.Weight.Bold)
        elif key == "i":
            fmt.setFontItalic(not self.fontItalic())
        else:
            current = self.currentCharFormat()
            on = not bool(current.property(_UNDERLINE_PROPERTY))
            fmt.setProperty(_UNDERLINE_PROPERTY, on)
            fmt.setFontUnderline(on or current.isAnchor())     # a link stays underlined either way
        self.mergeCurrentCharFormat(fmt)
        self._sync_buttons()

    def _list(self, kind: str):
        cur = self.textCursor()
        current = cur.currentList()
        if current is not None and current.format().style() == _LIST_STYLES[kind]:
            block_fmt = cur.blockFormat()
            block_fmt.setIndent(0)
            block_fmt.setObjectIndex(-1)
            cur.setBlockFormat(block_fmt)
        else:
            cur.createList(_LIST_STYLES[kind])
        self._sync_buttons()

    def _sync_buttons(self, *_):
        fmt = self.currentCharFormat()
        current = self.textCursor().currentList()
        style = current.format().style() if current else None
        for key, on in (("b", fmt.font().bold()), ("i", fmt.fontItalic()),
                        ("u", bool(fmt.property(_UNDERLINE_PROPERTY))),
                        ("ul", style == _LIST_STYLES["ul"]),
                        ("ol", style == _LIST_STYLES["ol"])):
            self._buttons[key].setChecked(on)

    # ------------------------------------------------------------ links
    def _insert_link(self):
        cur = self.textCursor()
        current = cur.charFormat().anchorHref() if cur.charFormat().isAnchor() else ""
        dialog = QInputDialog(self)
        dialog.setWindowTitle("Link einfügen")
        dialog.setLabelText("Adresse (URL), leer entfernt den Link:")
        dialog.setTextValue(current)
        dialog.setOkButtonText("Einfügen")
        dialog.setCancelButtonText("Abbrechen")
        dialog.setMinimumWidth(dialog.sizeHint().width() * 4 // 3)
        if not dialog.exec():
            return
        url = dialog.textValue().strip()
        fmt = QTextCharFormat()
        if url:
            _set_anchor(fmt, url)
        else:                                   # empty address removes the link
            fmt.setAnchor(False)
            fmt.setAnchorHref("")
            fmt.setFontUnderline(False)
            fmt.setForeground(self.palette().text())
        if cur.hasSelection():
            cur.mergeCharFormat(fmt)
        elif url:
            cur.insertText(url, fmt)
            cur.insertText(" ", QTextCharFormat())
        self.setTextCursor(cur)

    # ------------------------------------------------------------ images
    def _insert_image_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Bild auswählen", "",
                                              "Bilder (*.png *.jpg *.jpeg *.gif *.bmp)")
        if path:
            name = store_image(path)
            self._insert_image(self.textCursor(), name)

    def insertFromMimeData(self, source):      # noqa: N802 (Qt API)
        """Screenshots from the clipboard become stored pictures; HTML is pasted as text."""
        if source.hasImage():
            image = QImage(source.imageData())
            if not image.isNull():
                target = markup.image_path(f"{uuid.uuid4().hex[:8]}_screenshot.png")
                target.parent.mkdir(parents=True, exist_ok=True)
                image.save(str(target), "PNG")
                self._insert_image(self.textCursor(), target.name)
                return
        if source.hasText():
            self.insertPlainText(source.text())
            return
        super().insertFromMimeData(source)

    def _insert_image(self, cur: QTextCursor, name: str, alt: str = ""):
        path = markup.image_path(name)
        image = QImage(str(path))
        if image.isNull():
            cur.insertText(alt or f"[Bild fehlt: {name}]")
            return
        fmt = QTextImageFormat()
        fmt.setName(str(path))
        fmt.setProperty(_ALT_PROPERTY, alt)
        scale = min(1.0, _IMAGE_DISPLAY_W / image.width()) if image.width() else 1.0
        fmt.setWidth(image.width() * scale)
        fmt.setHeight(image.height() * scale)
        cur.insertImage(fmt)


_ALT_PROPERTY = QTextCharFormat.Property.UserProperty + 1
_UNDERLINE_PROPERTY = QTextCharFormat.Property.UserProperty + 2     # explicit "u" mark, distinct
                                                                    # from a link's own underline
_ICONS = {"ul": "list", "ol": "list-ol", "a": "link", "img": "image"}


def store_image(source) -> str:
    """Copy a picture into the images folder; returns its stored name."""
    source = Path(source)
    target = markup.image_path(f"{uuid.uuid4().hex[:8]}_{source.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
    return target.name


def _set_anchor(fmt: QTextCharFormat, href: str) -> None:
    fmt.setAnchor(True)
    fmt.setAnchorHref(href)
    fmt.setFontUnderline(True)
    fmt.setForeground(QApplication.palette().link())


def _format(span: markup.Span) -> QTextCharFormat:
    fmt = QTextCharFormat()
    fmt.setFontWeight(QFont.Weight.Bold if span.b else QFont.Weight.Normal)
    fmt.setFontItalic(span.i)
    if span.u:
        fmt.setFontUnderline(True)
        fmt.setProperty(_UNDERLINE_PROPERTY, True)
    if span.href:
        _set_anchor(fmt, span.href)
    return fmt
