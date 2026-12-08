# -*- coding: utf-8 -*-
"""Settings dialog: club profile, design (colors), print, export path and behavior."""
from pathlib import Path
import json
import sys
from PySide6.QtCore import QProcess, Qt, QSize, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox, QDialog,
                               QFileDialog, QFormLayout, QFrame, QGridLayout,
                               QGroupBox, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPlainTextEdit, QPushButton, QTableWidget,
                               QTableWidgetItem,
                               QScrollArea, QSizePolicy, QSpinBox, QStackedWidget, QToolButton,
                               QVBoxLayout, QWidget)

from bowtally import config
from bowtally.ui.components.confirm_dialog import ConfirmDialog
from bowtally.ui.components.help_link import help_link
from bowtally.ui.components.form_field import PasswordField
from bowtally.ui.components.markdown_edit import MarkdownEdit
from bowtally.ui.components.search_bar import PLACEHOLDER as SEARCH_PLACEHOLDER
from bowtally.ui.dialogs.export_helper import open_path
from bowtally.ui.utils import whatsapp_windows as wa_win
from bowtally.services import ValidationError, inventory_service as inv
from bowtally.services import member_service as ms
from bowtally.services import settings_service as ss
from bowtally.ui import (burger_button, button, mark_dirty, restore_geom, save_geom, show_error,
                         theme)
from bowtally.ui.components.toast import Toast

CATEGORY_LABELS = {"ui": "Oberfläche", "print": "Druck", "behavior": "Verhalten",
                   "templates": "Textvorlagen", "advanced": "Protokollierung"}
HIDDEN_CATEGORIES = {"internal"}
MULTILINE_CATEGORIES = {"templates"}
CLUB_LABELS = {
    "club_name": "Vereinsname", "federation": "Verband", "club_number": "Verbandsnummer",
    "street": "Straße", "zip_code": "PLZ", "city": "Ort", "country": "Land",
    "phone": "Telefon", "email": "E-Mail", "website": "Webseite",
}
BANK_LABELS = {
    "bank_account_holder": "Kontoinhaber",
    "bank_iban": "IBAN",
    "bank_bic": "BIC",
    "bank_reference_template": "Verwendungszweck",
}
CONTACT_ROLES = {
    "first_board": "1. Vorsitzender/in",
    "second_board": "2. Vorsitzender/in",
    "treasurer": "Kassenwart/-in",
    "sports_dir": "Sportleiter/in",
    "secretary": "Schriftführer/in",
    "bow_ref": "Bogenreferent/in",
}
COMBO_LABELS = {
    ss.KEY_PRINT_ORIENTATION: {"portrait": "Hochformat", "landscape": "Querformat"},
    ss.KEY_UI_LANGUAGE: {"de": "Deutsch"},
    "waitlist_mode": {"block": "Gesperrt (kein Nachrücken)", "auto": "Automatisch (Warteliste)"},
    ss.KEY_WHATSAPP_TARGET: {"app": "WhatsApp-App (wa.me)", "web": "WhatsApp Web im Browser"},
    ss.KEY_LOG_LEVEL: {"info": "Info", "warning": "Warnung", "debug": "Debug"},
    "calendar_state": {"": "Nur bundesweite Feiertage", "BW": "Baden-Württemberg", "BY": "Bayern",
                       "BE": "Berlin", "BB": "Brandenburg", "HB": "Bremen", "HH": "Hamburg",
                       "HE": "Hessen", "MV": "Mecklenburg-Vorpommern", "NI": "Niedersachsen",
                       "NW": "Nordrhein-Westfalen", "RP": "Rheinland-Pfalz", "SL": "Saarland",
                       "SN": "Sachsen", "ST": "Sachsen-Anhalt", "SH": "Schleswig-Holstein",
                       "TH": "Thüringen"},
}
LABEL_OVERRIDES = {
    ss.KEY_PRINT_SHOW_LOGO: "Vereinslogo einfügen",
    ss.KEY_PRINT_SHOW_SCORES_PER_TARGET: "Einzelwertung einfügen",
    ss.KEY_UI_LANGUAGE: "Sprache",
    "calendar_state": "Feiertage (Bundesland)",
    ss.KEY_FONT_FAMILY: "Schriftart",
    ss.KEY_RESULT_AUTO_RANK: "automatisch neu berechnen",
    ss.KEY_PRINT_PAPER_SIZE: "Papiergröße",
    ss.KEY_PRINT_ORIENTATION: "Format",
    "announcement_payment_hint": "Überweisungshinweis",
    "announcement_group_hint": "Gruppenhinweis",
    "default_legal_notes": "Wichtige Hinweise",
    "waitlist_mode": "Warteliste bei Vollbelegung",
    ss.KEY_PARTICIPANTS_PER_GROUP: "Teilnehmer pro Gruppe",
    ss.KEY_LOG_LEVEL: "Logging-Modus",
}
HIDDEN_KEYS = {"print_announcement_logo_footer"}
NAV_KEYS = ["dashboard", "tournaments", "calendar", "archers",
            "helpers", "rules", "bow_classes", "inventory", "logbuch"]
NAV_LABELS = {
    "dashboard": "Dashboard", "logbuch": "Logbuch",
    "calendar": "Kalender", "archers": "Schützen", "helpers": "Mitglieder",
    "rules": "Regelwerke", "bow_classes": "Bogenklassen", "inventory": "Inventar",
    "tournaments": "Turniere",
}
NAV_LOCKED = {"dashboard"}     # cannot be hidden
VISIBLE_ROLE = Qt.ItemDataRole.UserRole + 1
# --- Layout-Konstanten für konsistentes UI ---
TAB_SPACING = 16              # Abstand zwischen GroupBoxen
GROUP_MARGIN = (12, 10, 12, 10)  # (l, t, r, b) für GroupBox
FORM_H_SPACING = 12           # Horizontaler Abstand in QFormLayout
FORM_V_SPACING = 8            # Vertikaler Abstand zwischen Form-Zeilen
SETTINGS_LABEL_W = 200        # fixed label column width so all tabs align
SETTINGS_COMBO_W = 220        # fixed width for combos / spinboxes / pickers
SIDEBAR_W = 260               # Sidebar-Breite (war 220)
COLOR_ORDER = ["_background", "_surface", "_border", "_text", "_text_secondary"]
BRAND_COLORS = {ss.KEY_COLOR_PRIMARY, ss.KEY_COLOR_SECONDARY, ss.KEY_COLOR_ACCENT}


def _valid_hex(text: str) -> bool:
    return text.startswith("#") and len(text) == 7 and QColor(text).isValid()


def _browse_export_path(edit: QLineEdit, parent=None):
    path = QFileDialog.getExistingDirectory(parent, "Standard-Exportpfad wählen",
                                            edit.text() or str(Path.home() / "Downloads"))
    if path:
        edit.setText(path)


class ColorField(QWidget):
    def __init__(self, value: str, parent=None):
        super().__init__(parent)
        self.edit = QLineEdit(value)
        self.edit.setMaxLength(7)
        self.edit.setFixedWidth(100)
        self.swatch = QPushButton()
        self.swatch.setFixedSize(44, 32)
        self.swatch.setToolTip("Farbe auswählen")
        self.swatch.clicked.connect(self._pick)
        self.edit.textChanged.connect(self._update_swatch)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.edit)
        lay.addWidget(self.swatch)
        lay.addStretch()
        self._update_swatch(value)

    def _update_swatch(self, text: str):
        if _valid_hex(text):
            self.swatch.setStyleSheet(f"background: {text}; border: 1px solid #8889; "
                                      "border-radius: 6px;")

    def _pick(self):
        color = QColorDialog.getColor(QColor(self.value()), self, "Farbe wählen")
        if color.isValid():
            self.edit.setText(color.name().upper())

    def value(self) -> str:
        return self.edit.text().strip()

    def set_value(self, value: str):
        self.edit.setText(value)


class _ResizeGrip(QFrame):
    def __init__(self, target):
        super().__init__()
        self._t = target
        self._y0 = self._h0 = 0
        self.setFixedHeight(6)
        self.setFrameShape(QFrame.Shape.HLine)
        self.setFrameShadow(QFrame.Shadow.Sunken)
        self.setCursor(Qt.CursorShape.SizeVerCursor)

    def mousePressEvent(self, e):
        self._y0 = int(e.globalPosition().y())
        self._h0 = self._t.height()

    def mouseMoveEvent(self, e):
        delta = int(e.globalPosition().y()) - self._y0
        self._t.setFixedHeight(max(60, self._h0 + delta))


def _with_grip(edit):
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    lay.addWidget(edit, 1)
    lay.addWidget(_ResizeGrip(w))
    w.setMinimumHeight(edit.minimumHeight() + 6)
    return w


class SettingsDialog(QDialog):
    _NAV_GROUPS = [
        ("VEREINSVERWALTUNG",  [("club", "Vereinsprofil"),
                                 ("contacts", "Vereinsvorstand"),
                                 ("bank", "Bankdaten"),
                                 ("fee_groups", "Beitragsgruppen"),
                                 ("membership_types", "Mitgliedschaftsarten")]),
        ("TURNIERVERWALTUNG",  [("behavior", "Allgemein"),
                                 ("print", "Textvorlagen"),
                                 ("email", "E-Mail-Vorlagen"),
                                 ("whatsapp", "WhatsApp-Vorlagen")]),
        ("SYSTEM",             [("general", "Allgemein"),
                                 ("backup", "Backup"),
                                 ("design", "Design"),
                                 ("advanced", "Erweitert")]),
    ]

    def __init__(self, apply_theme, parent=None):
        """apply_theme(colors: dict | None) applies a (preview) theme to the app."""
        super().__init__(parent)
        self.apply_theme = apply_theme
        self.setWindowTitle("Einstellungen")
        available = QApplication.primaryScreen().availableGeometry()
        self.resize(min(1387, int(available.width() * 0.9)), min(780, int(available.height() * 0.9)))
        restore_geom(self, "settings_v2")           # v2: sizes saved for the old, smaller default are ignored
        self.finished.connect(lambda: save_geom(self, "settings_v2"))
        self.settings = ss.all_settings()
        self.club_edits: dict = {}
        self.value_widgets: dict = {}

    # --- Layout-Helpers für konsistentes UI ---
    def _group_box(self, title: str) -> QGroupBox:
        """Standard-GroupBox mit einheitlichen Margins."""
        box = QGroupBox(title)
        box.setContentsMargins(*GROUP_MARGIN)
        return box

    def _form(self, parent=None) -> QFormLayout:
        """QFormLayout mit einheitlichen Spacings und Label-Breite.
        WICHTIG: Layout explizit auf Parent setzen, damit es in QGroupBox sichtbar ist."""
        lay = QFormLayout()
        if parent is not None:
            parent.setLayout(lay)
        lay.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        lay.setHorizontalSpacing(FORM_H_SPACING)
        lay.setVerticalSpacing(FORM_V_SPACING)
        lay.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        return lay

    def _add_row(self, form: QFormLayout, label: str, widget: QWidget, required=False):
        """Fügt Reihe mit einheitlicher Label-Breite hinzu."""
        if hasattr(widget, 'setFixedWidth') and isinstance(widget, (QComboBox, QSpinBox, QDoubleSpinBox)):
            widget.setFixedWidth(SETTINGS_COMBO_W)
        lbl = QLabel(label + (" *" if required else ""))
        lbl.setFixedWidth(SETTINGS_LABEL_W)
        lbl.setBuddy(widget)
        form.addRow(lbl, widget)

    def _button_row(self, *buttons, primary_last=True) -> QHBoxLayout:
        """Einheitliche Button-Reihe: Stretch, dann Buttons (Primary last)."""
        row = QHBoxLayout()
        row.addStretch()
        if primary_last:
            for b in buttons[:-1]:
                row.addWidget(b)
            row.addWidget(buttons[-1])
        else:
            for b in buttons:
                row.addWidget(b)
        return row

    def _group_box(self, title: str) -> QGroupBox:
        """Standard-GroupBox mit einheitlichen Margins."""
        box = QGroupBox(title)
        box.setContentsMargins(*GROUP_MARGIN)
        return box

        # Build all pages
        all_pages = [
            ("club",     self._club_tab()),
            ("contacts", self._contacts_tab()),
            ("bank",     self._bank_tab()),
            ("fee_groups", self._fee_groups_tab()),
            ("membership_types", self._membership_types_tab()),
            ("design",   self._design_tab()),
            ("behavior", self._category_tab("behavior", "print",
                                            extra=self._behavior_extra())),
            ("print",    self._print_tab()),
            ("email",    self._email_tab()),
            ("whatsapp", self._whatsapp_tab()),
            ("general", self._category_tab("ui", extra=self._general_tab())),
            ("backup",   self._backup_tab()),
            ("advanced", self._advanced_tab()),
        ]
        # Ensure all tabs have consistent spacing
        for _, widget in all_pages:
            if isinstance(widget, QWidget):
                layout = widget.layout()
                if layout:
                    layout.setSpacing(TAB_SPACING)
        self._stack = QStackedWidget()
        self._page_index: dict[str, int] = {}
        for key, widget in all_pages:
            self._page_index[key] = self._stack.count()
            self._stack.addWidget(widget)

        # Sidebar
        from bowtally.ui import theme as _th
        t = _th.current()
        sidebar = QWidget()
        sidebar.setFixedWidth(SIDEBAR_W)
        sidebar_lay = QVBoxLayout(sidebar)
        sidebar_lay.setContentsMargins(8, 8, 8, 8)
        sidebar_lay.setSpacing(6)

        self._settings_search = QLineEdit()
        self._settings_search.setPlaceholderText(SEARCH_PLACEHOLDER)
        self._settings_search.setClearButtonEnabled(True)
        QShortcut(QKeySequence.StandardKey.Find, self, self._settings_search.setFocus)
        sidebar_lay.addWidget(self._settings_search)

        self._settings_nav = QListWidget()
        self._settings_nav.setObjectName("settingsNav")
        self._settings_nav.setSpacing(1)
        self._results_list = QListWidget()
        self._results_list.setSpacing(2)
        self._nav_stack = QStackedWidget()
        self._nav_stack.addWidget(self._settings_nav)
        self._nav_stack.addWidget(self._results_list)
        sidebar_lay.addWidget(self._nav_stack, 1)

        header_font = QFont()
        header_font.setPointSize(8)
        header_font.setBold(True)
        self._nav_entries: list[tuple] = []  # (item, key_or_None)
        for group_title, items in self._NAV_GROUPS:
            hdr = QListWidgetItem(group_title)
            hdr.setFlags(Qt.ItemFlag.NoItemFlags)
            hdr.setFont(header_font)
            hdr.setForeground(QColor(t["text2"]))
            self._settings_nav.addItem(hdr)
            self._nav_entries.append((hdr, None))
            for key, label in items:
                item = QListWidgetItem("  " + label)
                item.setData(Qt.ItemDataRole.UserRole, key)
                self._settings_nav.addItem(item)
                self._nav_entries.append((item, key))

        self._settings_nav.currentItemChanged.connect(self._on_settings_nav)
        self._results_list.itemActivated.connect(self._on_settings_result)

        # Vertical separator
        vline = QFrame()
        vline.setFrameShape(QFrame.Shape.VLine)
        vline.setFrameShadow(QFrame.Shadow.Sunken)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(sidebar)
        body.addWidget(vline)
        body.addWidget(self._stack, 1)

        self._save_btn = button("Speichern", self._save_settings, "primary",
                                "Ungespeicherte Änderungen speichern")
        self._save_btn.setEnabled(False)
        close_btn = button("Schließen", self._close_dialog)
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(self._save_btn)
        btn_row.addWidget(close_btn)

        lay = QVBoxLayout(self)
        lay.addLayout(body, 1)
        lay.addLayout(btn_row)

        self._search_index = self._build_search_index()
        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(250)
        self._search_timer.timeout.connect(
            lambda: self._do_settings_search(self._settings_search.text()))
        self._settings_search.textChanged.connect(lambda: self._search_timer.start())
        self._select_settings_page("club")
        self._saved = self._state()
        self._connect_changes()

    def _on_settings_nav(self, current, _prev):
        if current is None:
            return
        key = current.data(Qt.ItemDataRole.UserRole)
        if key and key in self._page_index:
            self._stack.setCurrentIndex(self._page_index[key])

    def _build_search_index(self) -> list[dict]:
        index = []
        for _group_title, items in self._NAV_GROUPS:
            for nav_key, nav_label in items:
                if nav_key not in self._page_index:
                    continue
                page = self._stack.widget(self._page_index[nav_key])
                for group_box in page.findChildren(QGroupBox):
                    group_label = group_box.title()
                    for label in group_box.findChildren(QLabel):
                        text = label.text().strip()
                        if not text or text.startswith('<') or len(text) < 2:
                            continue
                        index.append({
                            'nav_key': nav_key, 'nav_label': nav_label,
                            'group_label': group_label, 'field_label': text,
                            'widget': label,
                            'searchable': f"{nav_label} {group_label} {text}".lower(),
                        })
                    for chk in group_box.findChildren(QCheckBox):
                        text = chk.text().strip()
                        if not text:
                            continue
                        index.append({
                            'nav_key': nav_key, 'nav_label': nav_label,
                            'group_label': group_label, 'field_label': text,
                            'widget': chk,
                            'searchable': f"{nav_label} {group_label} {text}".lower(),
                        })
        return index

    def _do_settings_search(self, text: str):
        text = text.strip()
        if len(text) < 2:
            for item, _ in self._nav_entries:
                item.setHidden(False)
            self._nav_stack.setCurrentWidget(self._settings_nav)
            return
        needle = text.lower()
        hits = [e for e in self._search_index if needle in e['searchable']]
        rl = self._results_list
        rl.clear()
        if not hits:
            item = QListWidgetItem("Keine Einstellungen gefunden")
            item.setFlags(Qt.ItemFlag.NoItemFlags)
            rl.addItem(item)
        else:
            for e in hits:
                item = QListWidgetItem(
                    f"{e['nav_label']} › {e['group_label']}\n{e['field_label']}")
                item.setData(Qt.ItemDataRole.UserRole, e)
                item.setSizeHint(QSize(0, 44))
                rl.addItem(item)
        self._nav_stack.setCurrentWidget(rl)

    def _on_settings_result(self, item: QListWidgetItem):
        e = item.data(Qt.ItemDataRole.UserRole)
        if e is None:
            return
        self._select_settings_page(e['nav_key'])
        self._highlight_label(e['widget'])

    def _highlight_label(self, widget):
        orig = widget.styleSheet()
        widget.setStyleSheet("background-color: #FFF176; border-radius: 3px;")
        t = QTimer(self)
        t.setSingleShot(True)
        t.timeout.connect(lambda: widget.setStyleSheet(orig))
        t.start(2000)

    def _select_settings_page(self, key: str):
        for item, k in self._nav_entries:
            if k == key:
                self._settings_nav.setCurrentItem(item)
                return

    def _nav_order_json(self) -> str:
        return json.dumps([
            {"key": self._nav_list_widget.item(i).data(Qt.ItemDataRole.UserRole),
             "visible": bool(self._nav_list_widget.item(i).data(VISIBLE_ROLE))}
            for i in range(self._nav_list_widget.count())
        ])

    def _state(self) -> dict:
        """All editable values, as the settings would be saved."""
        try:
            values = self._colors()
        except ValidationError:
            values = {}
        # Vereinsvorstand-Picker (QComboBox mit Qt-Property "_board_role") gehören in
        # club_profile, nicht in app_settings: hasattr() findet eine per setProperty()
        # gesetzte Qt-Property nie (das ist kein Python-Attribut), die Bedingung griff
        # also nie und die Picker landeten fälschlich als Rohwert in "values". Deshalb
        # hier ausschließen und weiter unten korrekt über .property() nach "club" leiten.
        values.update({k: self._value_of(w) for k, w in self.value_widgets.items()
                      if not (isinstance(w, QComboBox) and w.property("_board_role"))})
        club = {k: (e.toPlainText() if isinstance(e, (QPlainTextEdit, MarkdownEdit)) else e.text()).strip()
                for k, e in self.club_edits.items()
                if not isinstance(e, QComboBox)}
        for k, w in self.value_widgets.items():
            if isinstance(w, QComboBox) and w.property("_board_role"):
                club[k] = w.currentData()   # member_id (int) or None
        club["logo_path"] = self._logo_path
        return {"values": values, "club": club, "nav": self._nav_order_json(),
                "backup": self._backup_values()}

    def _update_save_btn(self):
        changed = self._state() != self._saved
        self._save_btn.setEnabled(changed)
        mark_dirty(self._save_btn, changed)

    def _save_settings(self):
        try:
            state = self._state()
            restart_reasons = []
            if state["values"].get(ss.KEY_FONT_FAMILY) != self._saved["values"].get(ss.KEY_FONT_FAMILY):
                restart_reasons.append("Schriftart")
            if state["nav"] != self._saved["nav"]:
                restart_reasons.append("Navigation")
            log_level = state["values"].get(ss.KEY_LOG_LEVEL, "info")
            was_debug = self._saved["values"].get(ss.KEY_LOG_LEVEL) == "debug"
            if log_level == "debug" and not was_debug \
                    and not self._confirm_debug_mode(self._saved["values"]):
                return
            # first: refuses an empty backup password before anything is saved (only if auto backup is on)
            self._save_backup_settings(password_required=self._backup_on_close.isChecked())
            ss.set_many(state["values"])
            ss.set_value("nav_order", state["nav"])
            ss.save_club_profile(state["club"])
            ss.apply_log_level(log_level)
        except Exception as exc:
            show_error(self, exc, "Einstellungen konnten nicht gespeichert werden")
            return
        self._saved = self._state()
        self._update_save_btn()
        if restart_reasons and ConfirmDialog.ask(
                self, "Neustart erforderlich",
                f"Die Änderung ({' und '.join(restart_reasons)}) gilt erst nach einem Neustart "
                "von BowTally. Jetzt neu starten?",
                "Jetzt neu starten", destructive=False, cancel_text="Später manuell"):
            self._restart_app()

    def _close_dialog(self):
        if self._may_close():
            self.accept()

    def reject(self):
        if self._may_close():
            super().reject()

    def _may_close(self) -> bool:
        """True if nothing is unsaved or the user chose to discard the changes."""
        if self._state() == self._saved:
            return True
        from bowtally.ui.components.confirm_dialog import ConfirmDialog
        if ConfirmDialog.ask(self, "Ungespeicherte Änderungen",
                             "Es gibt ungespeicherte Änderungen. Verwerfen und schließen?\n"
                             "„Abbrechen“ führt zurück zu den Einstellungen.",
                             "Verwerfen", destructive=True):
            self.apply_theme()     # drop the live preview
            return True
        return False

    def _connect_changes(self):
        for w in self.value_widgets.values():
            if isinstance(w, QCheckBox):
                w.toggled.connect(self._update_save_btn)
            elif isinstance(w, QComboBox):
                w.currentIndexChanged.connect(self._update_save_btn)
            elif isinstance(w, QSpinBox):
                w.valueChanged.connect(self._update_save_btn)
            elif isinstance(w, QLineEdit):
                w.textChanged.connect(self._update_save_btn)
            elif isinstance(w, (QPlainTextEdit, MarkdownEdit)):
                w.textChanged.connect(self._update_save_btn)
            elif hasattr(w, 'edit') and isinstance(w.edit, QLineEdit):
                w.edit.textChanged.connect(self._update_save_btn)
        for e in self.club_edits.values():
            e.textChanged.connect(self._update_save_btn)
        if hasattr(self, 'mode'):
            self.mode.currentIndexChanged.connect(self._update_save_btn)
        for f in getattr(self, 'color_fields', {}).values():
            f.edit.textChanged.connect(self._update_save_btn)
        if hasattr(self, '_backup_on_close'):
            self._backup_on_close.toggled.connect(self._update_save_btn)
        if hasattr(self, '_backup_keep_count'):
            self._backup_keep_count.valueChanged.connect(self._update_save_btn)
        if hasattr(self, '_backup_target_combo'):
            self._backup_target_combo.currentIndexChanged.connect(self._update_save_btn)
        if hasattr(self, '_backup_zip_password'):
            self._backup_zip_password.textChanged.connect(self._update_save_btn)
        if hasattr(self, '_nav_list_widget'):
            self._nav_list_widget.model().rowsMoved.connect(self._update_save_btn)

    @staticmethod
    def _flbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setFixedWidth(SETTINGS_LABEL_W)
        return lbl

    @staticmethod
    def _form(parent=None) -> QFormLayout:
        lay = QFormLayout(parent) if parent is not None else QFormLayout()
        lay.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        lay.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        lay.setHorizontalSpacing(12)
        return lay

    def _club_tab(self) -> QWidget:
        club = ss.get_club_profile()
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setSpacing(TAB_SPACING)

        # "Verein" box: full width
        verein_box = self._group_box("Verein")
        verein_form = self._form(verein_box)
        for key in ("club_name", "federation", "club_number"):
            edit = QLineEdit(club.get(key) or "")
            self.club_edits[key] = edit
            self._add_row(verein_form, CLUB_LABELS[key], edit)
        lay.addWidget(verein_box)

        # 2-column grid for remaining boxes
        club_grid = QGridLayout()
        club_grid.setSpacing(10)
        club_grid.setColumnStretch(0, 1)
        club_grid.setColumnStretch(1, 1)
        club_grid.setRowMinimumHeight(0, 160)

        for col, (box_title, keys) in enumerate([
            ("Adresse", ("street", "zip_code", "city", "country")),
            ("Kontakt", ("phone", "email", "website")),
        ]):
            box = self._group_box(box_title)
            form = self._form(box)
            for key in keys:
                edit = QLineEdit(club.get(key) or "")
                self.club_edits[key] = edit
                self._add_row(form, CLUB_LABELS[key], edit)
            club_grid.addWidget(box, 0, col)

        box_default_contact = self._group_box("Standard-Kontaktperson")
        form_dc = self._form(box_default_contact)
        self._default_contact_combo = QComboBox()
        self._default_contact_combo.setFixedWidth(SETTINGS_COMBO_W)
        for role_key, role_label in CONTACT_ROLES.items():
            self._default_contact_combo.addItem(role_label, role_key)
        stored_role = ss.get("default_contact_role", "treasurer")
        idx = self._default_contact_combo.findData(stored_role)
        if idx >= 0:
            self._default_contact_combo.setCurrentIndex(idx)
        self.value_widgets["default_contact_role"] = self._default_contact_combo
        self._add_row(form_dc, "Rolle", self._default_contact_combo)
        club_grid.addWidget(box_default_contact, 1, 0)

        box_logo = self._group_box("Logo")
        logo_lay = QHBoxLayout(box_logo)
        self._logo_path = club.get("logo_path") or ""
        self.logo_preview = QLabel()
        self.logo_preview.setFixedSize(LOGO_PREVIEW, LOGO_PREVIEW)
        self.logo_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.logo_preview.setFrameShape(QLabel.Shape.StyledPanel)
        logo_col = QVBoxLayout()
        row_btns = QHBoxLayout()
        row_btns.addWidget(button("Durchsuchen ...", self._browse_logo))
        row_btns.addWidget(button("Entfernen", self._remove_logo))
        row_btns.addStretch()
        logo_col.addLayout(row_btns)
        logo_col.addStretch()
        logo_lay.addLayout(logo_col, 1)
        logo_lay.addWidget(self.logo_preview)
        self._update_logo(self._logo_path)
        club_grid.addWidget(box_logo, 1, 1)

        lay.addLayout(club_grid)
        lay.addStretch()

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _contacts_tab(self) -> QWidget:
        club = ss.get_club_profile()
        inner = QWidget()
        grid = QGridLayout(inner)
        grid.setSpacing(10)
        roles = list(CONTACT_ROLES.items())
        for i, (role_key, role_label) in enumerate(roles):
            box = QGroupBox(role_label)
            form = self._form(box)
            # Member-Picker (ComboBox) für diese Rolle: nur Mitglieder mit der passenden Funktion
            member_combo = QComboBox()
            member_combo.setFixedWidth(SETTINGS_COMBO_W)
            member_combo.setMinimumHeight(22)
            member_combo.setProperty("_board_role", role_key)
            member_combo.addItem("Bitte wählen", None)
            function_name = ms.BOARD_ROLE_FUNCTIONS.get(role_key)
            if function_name:
                members = ms.list_members_with_function(function_name)
            else:
                members = ms.list_members(include_inactive=True, only_helpers=False)
            for member in members:
                member_combo.addItem(f"{member.last_name or ''}, {member.first_name or ''}", member.id)
            current_member_id = club.get(f"{role_key}_member_id")
            if current_member_id:
                idx = member_combo.findData(current_member_id)
                if idx >= 0:
                    member_combo.setCurrentIndex(idx)

            # Vor-/Nachname/Telefon/E-Mail als Textfelder (werden beim Speichern übernommen)
            fname_edit = QLineEdit(club.get(f"{role_key}_fname") or "")
            fname_edit.setPlaceholderText("Vorname")
            self.club_edits[f"{role_key}_fname"] = fname_edit
            lname_edit = QLineEdit(club.get(f"{role_key}_lname") or "")
            lname_edit.setPlaceholderText("Nachname")
            self.club_edits[f"{role_key}_lname"] = lname_edit
            phone_edit = QLineEdit(club.get(f"{role_key}_phone") or "")
            phone_edit.setPlaceholderText("Telefon")
            self.club_edits[f"{role_key}_phone"] = phone_edit
            email_edit = QLineEdit(club.get(f"{role_key}_email") or "")
            email_edit.setPlaceholderText("E-Mail")
            self.club_edits[f"{role_key}_email"] = email_edit

            # _fill_from_member selbst ist (wie die darunterliegenden Textfelder) eine
            # Closure über die Loop-Variablen: eine Funktion, die bei jeder Iteration neu
            # zugewiesen wird, zeigt zur Laufzeit (also beim späteren Klick) immer auf die
            # ZULETZT erzeugte Version. Daher Fabrikfunktion, die die Felder dieser Iteration
            # fest einfängt (vgl. _make_fill_handler unten) – sonst landen alle Picker-Werte
            # in den Feldern der letzten Rolle (Bogenreferent).
            def _make_fill_from_member(fn, ln, ph, em):
                def _fill(member_id):
                    from bowtally.database.engine import session_scope
                    from bowtally.database.models import Member
                    with session_scope() as s:
                        m = s.get(Member, member_id)
                        if m:
                            fn.setText(m.first_name or "")
                            ln.setText(m.last_name or "")
                            ph.setText(m.phone or "")
                            em.setText(m.email or "")
                        else:
                            fn.clear(); ln.clear()
                            ph.clear(); em.clear()
                return _fill

            fill_from_member = _make_fill_from_member(fname_edit, lname_edit, phone_edit, email_edit)
            if current_member_id:
                fill_from_member(current_member_id)

            # Bei Auswahl im Picker: Textfelder aus dem Mitglied befüllen
            # Capture current iteration's variables to avoid closure bug
            def _make_fill_handler(cb, fill, fn, ln, ph, em):
                return lambda _=0: fill(cb.currentData()) if cb.currentData() else (
                    fn.clear(), ln.clear(), ph.clear(), em.clear()
                )
            member_combo.currentIndexChanged.connect(
                _make_fill_handler(member_combo, fill_from_member,
                                   fname_edit, lname_edit, phone_edit, email_edit)
            )
            self.value_widgets[f"{role_key}_member_id"] = member_combo
            self.club_edits[f"{role_key}_email"] = email_edit

            # Layout: Picker oben, dann Felder
            self._add_row(form, "Mitglied", member_combo)
            self._add_row(form, "Vorname", fname_edit)
            self._add_row(form, "Nachname", lname_edit)
            self._add_row(form, "Telefon", phone_edit)
            self._add_row(form, "E-Mail", email_edit)

            row, col = divmod(i, 2)
            grid.addWidget(box, row, col)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowMinimumHeight(0, 180)
        grid.setRowMinimumHeight(1, 180)
        grid.setRowMinimumHeight(2, 180)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _browse_logo(self):
        path, _ = QFileDialog.getOpenFileName(self, "Logo auswählen", "",
                                              "Bilder (*.png *.jpg *.jpeg)")
        if not path:
            return
        self._logo_path = str(ss.store_logo(path))
        self._update_logo(self._logo_path)

    def _remove_logo(self):
        self._logo_path = ""
        self._update_logo("")

    def _update_logo(self, path: str):
        pix = QPixmap(path) if path else QPixmap()
        if pix.isNull():
            self.logo_preview.setText("Kein Logo" if not path else "Datei nicht lesbar")
            self.logo_preview.setPixmap(QPixmap())
        else:
            self.logo_preview.setPixmap(pix.scaled(LOGO_PREVIEW - 8, LOGO_PREVIEW - 8,
                                                   Qt.AspectRatioMode.KeepAspectRatio,
                                                   Qt.TransformationMode.SmoothTransformation))
        if hasattr(self, "_saved"):      # not while the dialog is still being built
            self._update_save_btn()

    # ------------------------------------------------------------ tab 2
    def _design_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        values = {st.key: st.value for st in self.settings}
        self.mode = QComboBox()
        self.mode.setFixedWidth(SETTINGS_COMBO_W)
        for key, label in ss.THEME_MODE_LABELS.items():
            self.mode.addItem(label, key)
        self.mode.setCurrentIndex(max(0, self.mode.findData(
            values.get(ss.KEY_UI_THEME_MODE) or "system")))
        self.mode.currentIndexChanged.connect(self._preview)
        mode_box = QGroupBox("Darstellung")
        mode_row = self._form(mode_box)
        mode_row.addRow(self._flbl("Darstellung"), self.mode)
        lay.addWidget(mode_box)

        self.color_fields: dict[str, ColorField] = {}
        boxes = {"brand": self._form(), "light": self._form(), "dark": self._form()}
        # print colors live in Turnierverwaltung -> Allgemein, see _print_colors_box()
        colors = sorted((st for st in self.settings if st.value_type == "color"
                         and not st.key.startswith("print_")),
                        key=lambda st: next((i for i, suffix in enumerate(COLOR_ORDER)
                                             if st.key.endswith(suffix)), len(COLOR_ORDER)))
        for st in colors:
            field = ColorField(st.value or ss.DEFAULTS.get(st.key, "#000000"))
            self.color_fields[st.key] = field
            group = ("brand" if st.key in BRAND_COLORS else
                     "dark" if st.key.startswith("color_dark_") else "light")
            boxes[group].addRow((st.description or st.key).replace(" (Dunkel)", ""), field)
        cols = QHBoxLayout()
        brand_box = QGroupBox("Markenfarben (beide Modi)")
        brand_box.setLayout(boxes["brand"])
        lay.addWidget(brand_box)
        for group, title in (("light", "Hell"), ("dark", "Dunkel")):
            box = QGroupBox(title)
            box.setLayout(boxes[group])
            cols.addWidget(box)
        lay.addLayout(cols)
        btns = QHBoxLayout()
        btns.addWidget(button("Vorschau anwenden", self._preview, "primary"))
        btns.addWidget(button("Zurücksetzen auf Standard", lambda: self._reset_colors()))
        btns.addStretch()
        lay.addLayout(btns)
        lay.addStretch()
        return w

    def _colors(self) -> dict[str, str]:
        bad = [k for k, f in self.color_fields.items() if not _valid_hex(f.value())]
        if bad:
            raise ValidationError("Ungültiger Farbwert (Format #RRGGBB): " + ", ".join(bad))
        values = {k: f.value() for k, f in self.color_fields.items()}
        values[ss.KEY_UI_THEME_MODE] = self.mode.currentData()
        return values

    def _preview(self):
        try:
            self.apply_theme(self._colors())
        except ValidationError as exc:
            show_error(self, exc)

    def _reset_colors(self, prefix: str = "color_"):
        """prefix "color_": app theme (Design tab), "print_color_": PDF print colors."""
        for key, field in self.color_fields.items():
            if key.startswith(prefix) and key in ss.DEFAULTS:
                field.set_value(ss.DEFAULTS[key])
        if prefix == "color_":
            self._preview()

    def _print_colors_box(self) -> QGroupBox:
        """Print colors; saved with the Speichern button like the theme colors."""
        box = QGroupBox("Druckfarben (PDF-Ausdrucke)")
        form = self._form(box)
        for st in self.settings:
            if st.value_type == "color" and st.key.startswith("print_"):
                field = ColorField(st.value or ss.DEFAULTS.get(st.key, "#000000"))
                self.color_fields[st.key] = field
                label = self._flbl(st.description or st.key)
                label.setWordWrap(True)
                form.addRow(label, field)
        form.addRow("", button("Zurücksetzen auf Standard",
                               lambda: self._reset_colors("print_color_")))
        return box

    # ------------------------------------------------------------ tab 2b (bank) / tabs 4+5
    def _bank_tab(self) -> QWidget:
        club = ss.get_club_profile()
        w = QWidget()
        lay = QVBoxLayout(w)
        box = QGroupBox("Bankverbindung")
        form = self._form(box)
        for key, label in BANK_LABELS.items():
            edit = QLineEdit(club.get(key) or "")
            if key == "bank_iban":
                edit.setPlaceholderText("DE00 0000 0000 0000 0000 00")
            if key == "bank_reference_template":
                edit.setPlaceholderText("z. B. 3D Turnier 2027, {name}, {bow_class}")
            self.club_edits[key] = edit
            form.addRow(self._flbl(label), edit)
        form.addRow("", help_link("Einstellungen & Stammdaten", "bankdaten"))
        lay.addWidget(box)
        lay.addStretch()
        return w

    def _general_tab(self) -> QWidget:
        """Boxes below the Oberfläche box; no own margins, so all boxes are equally wide."""
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._nav_box())

        # Update-Prüfung
        box_update = QGroupBox("Update-Prüfung")
        form_update = self._form(box_update)
        self._update_check = QCheckBox("Beim Start nach Updates suchen")
        self._update_check.setChecked(ss.get_bool("update_check_enabled"))
        self._update_check.toggled.connect(
            lambda v: ss.set_value("update_check_enabled", "true" if v else "false"))

        from bowtally.updater.update_service import UpdateService
        service = UpdateService(config.APP_DATA_DIR)
        btn_manual = button("Jetzt prüfen", lambda: self._manual_update_check(service))
        self._last_check_label = QLabel(f"Letzte Prüfung: {service.last_check_str()}")
        self._last_check_label.setObjectName("pageSubtitle")
        right_col = QVBoxLayout()
        right_col.addWidget(btn_manual, alignment=Qt.AlignRight)
        right_col.addWidget(self._last_check_label, alignment=Qt.AlignRight)
        check_row = QHBoxLayout()
        check_row.addWidget(self._update_check, alignment=Qt.AlignVCenter)
        check_row.addStretch()
        check_row.addLayout(right_col)
        form_update.addRow("", check_row)
        lay.addWidget(box_update)

        # Speicherorte
        box_export = QGroupBox("Speicherorte")
        form_export = self._form(box_export)
        path_row = QHBoxLayout()
        path_row.setContentsMargins(0, 0, 0, 0)
        path_edit = QLineEdit(ss.get("default_export_path") or "")
        path_edit.setPlaceholderText("Leer lassen für Downloads-Ordner")
        path_edit.setMinimumWidth(SETTINGS_COMBO_W)
        path_btn = QPushButton("Durchsuchen …")
        path_btn.clicked.connect(lambda: _browse_export_path(path_edit, self))
        path_row.addWidget(path_edit, 1)
        path_row.addWidget(path_btn)
        path_widget = QWidget()
        path_widget.setLayout(path_row)
        form_export.addRow(self._flbl("Standard-Exportpfad"), path_widget)
        self.value_widgets["default_export_path"] = path_edit
        lay.addWidget(box_export)

        lay.addStretch()
        return w

    def _manual_update_check(self, service):
        from bowtally.updater.update_dialog import run_manual_check
        run_manual_check(self, service)
        self._last_check_label.setText(f"Letzte Prüfung: {service.last_check_str()}")

    def _backup_tab(self) -> QWidget:
        from bowtally.services import backup_service as bs
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setSpacing(TAB_SPACING)

        # ---- Box 1: Backup-Einstellungen
        settings_box = self._group_box("Backup-Einstellungen")
        settings_form = self._form(settings_box)
        self._backup_on_close = QCheckBox("Automatisches Backup beim Beenden der App")
        self._backup_on_close.setChecked(ss.get_bool("backup_on_close"))
        self._backup_keep_count = QSpinBox()
        self._backup_keep_count.setRange(1, 999)
        self._backup_keep_count.setValue(int(ss.get("backup_keep_count", "30") or 30))
        self._backup_keep_count.setSuffix(" Backups")
        self._backup_keep_count.setToolTip("So viele Backups bleiben je Ordner erhalten; "
                                           "ältere werden beim nächsten Backup gelöscht")
        self._backup_keep_count.setFixedWidth(SETTINGS_COMBO_W)
        self._backup_zip_password = PasswordField()
        self._backup_zip_password.setPlaceholderText("Pflichtfeld")
        # Pre-fill with stored password (from keyring or base64 fallback)
        from bowtally.services import backup_service as bs
        stored_pw = bs._get_password("backup_zip_password")
        if stored_pw:
            self._backup_zip_password.setText(stored_pw)
        suggest_btn = button("Passwort vorschlagen", lambda: self._suggest_backup_password(),
                             tooltip="Zufälliges Passwort erzeugen")
        password_row = QHBoxLayout()
        password_row.setContentsMargins(0, 0, 0, 0)
        password_row.addWidget(self._backup_zip_password, 1)
        password_row.addWidget(suggest_btn)
        password_widget = QWidget()
        password_widget.setLayout(password_row)
        self._add_row(settings_form, "Automatisch beim Beenden", self._backup_on_close)
        self._add_row(settings_form, "Anzahl aufbewahren", self._backup_keep_count)
        self._add_row(settings_form, "Backup-Passwort *", password_widget)
        settings_form.addRow("", help_link("Backup & Updates", "backup-passwort",
                                           "Mehr dazu in der Hilfe: Backup-Passwort"))
        lay.addWidget(settings_box)

        # ---- Box 2: Backup-Speicherort (QToolBox statt StackedWidget)
        target_box = self._group_box("Backup-Speicherort")
        target_lay = QVBoxLayout(target_box)
        self._backup_target_combo = QComboBox()
        self._backup_target_combo.setFixedWidth(SETTINGS_COMBO_W)
        self._backup_target_combo.addItem("Lokal", "local")
        self._backup_target_combo.addItem("Netzwerk (NAS / Freigabe)", "network")
        self._backup_target_combo.addItem("Nextcloud", "nextcloud")
        saved = ss.get("backup_target") or (
            "nextcloud" if ss.get("backup_nextcloud_url") else "local")
        idx = self._backup_target_combo.findData(saved)
        self._backup_target_combo.setCurrentIndex(max(0, idx))
        self._add_row(self._form(target_box), "Speicherart", self._backup_target_combo)

        # QToolBox statt StackedWidget für bessere UX
        self._backup_toolbox = QToolBox()
        self._backup_toolbox.setMinimumHeight(300)

        # Page 0: local
        local_w = QWidget()
        local_lay = QVBoxLayout(local_w)
        local_lay.setContentsMargins(0, 8, 0, 0)
        local_form = self._form()
        self._backup_path_edit = QLineEdit(ss.get("backup_local_path") or "")
        self._backup_path_edit.setPlaceholderText("Pfad zum Backup-Ordner …")
        browse_btn = self._menu_icon_button(lambda: self._browse_backup_path())
        path_row = QHBoxLayout()
        path_row.setContentsMargins(0, 0, 0, 0)
        path_row.setSpacing(8)
        path_row.addWidget(self._backup_path_edit, 1)
        path_row.addWidget(self._menu_icon_button(lambda: self._browse_backup_path()))
        path_widget = QWidget()
        path_widget.setLayout(path_row)
        self._add_row(self._form(local_w), "Verzeichnispfad", path_widget)
        local_lay.addLayout(local_form)
        local_btns = self._button_row(
            button("Verbindung testen", lambda: self._test_backup(bs, "local"),
                   tooltip="Schreibzugriff auf Verzeichnis prüfen"),
            button("Backup jetzt erstellen", lambda: self._do_backup_now(bs, "local"), "primary",
                   "Datenbank als JSON sichern")
        )
        self._add_row(self._form(local_w), "", local_btns)
        self._backup_toolbox.addItem(local_w, "Lokal")

        # Page 1: network
        net_w = QWidget()
        net_lay = QVBoxLayout(net_w)
        net_lay.setContentsMargins(0, 8, 0, 0)
        net_form = self._form()
        self._net_path_edit = QLineEdit(ss.get("backup_network_path") or "")
        self._net_path_edit.setPlaceholderText(r"\\server\backup")
        self._add_row(self._form(net_w), "Netzwerkpfad", self._net_path_edit)
        self._net_auth_check = QCheckBox("Anmeldung erforderlich")
        self._net_auth_check.setChecked(ss.get_bool("backup_network_requires_auth"))
        self._add_row(self._form(net_w), "", self._net_auth_check)
        self._net_auth_widget = QWidget()
        net_auth_form = self._form(self._net_auth_widget)
        net_auth_form.setContentsMargins(0, 0, 0, 0)
        self._net_user = QLineEdit(ss.get("backup_network_user") or "")
        self._net_pass = PasswordField()
        self._add_row(net_auth_form, "Benutzername", self._net_user)
        self._add_row(net_auth_form, "Passwort", self._net_pass)
        self._set_net_auth_editable(self._net_auth_check.isChecked())
        self._net_auth_check.toggled.connect(self._set_net_auth_editable)
        self._add_row(self._form(net_w), "", self._net_auth_widget)
        net_btns = self._button_row(
            button("Verbindung testen", lambda: self._test_backup(bs, "network"),
                   tooltip="Netzwerkpfad auf Erreichbarkeit prüfen"),
            button("Backup jetzt erstellen", lambda: self._do_backup_now(bs, "network"), "primary",
                   "Datenbank als JSON auf Netzlaufwerk sichern")
        )
        self._add_row(self._form(net_w), "", net_btns)
        self._backup_toolbox.addItem(net_w, "Netzwerk")

        # Page 2: nextcloud
        nc_w = QWidget()
        nc_lay = QVBoxLayout(nc_w)
        nc_lay.setContentsMargins(0, 8, 0, 0)
        nc_form = self._form()
        self._nc_url = QLineEdit(ss.get("backup_nextcloud_url") or "")
        self._nc_url.setPlaceholderText("https://ihre-nextcloud.de")
        self._nc_user = QLineEdit(ss.get("backup_nextcloud_user") or "")
        self._nc_pass = QLineEdit(bs._get_password("backup_nextcloud_password"))
        self._nc_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self._nc_path = QLineEdit(ss.get("backup_nextcloud_path") or "BowTally/Backups")
        self._nc_path.setPlaceholderText("/BowTally/Backups")
        self._add_row(self._form(nc_w), "Server-URL", self._nc_url)
        self._add_row(self._form(nc_w), "Benutzername", self._nc_user)
        self._add_row(self._form(nc_w), "Passwort", self._nc_pass)
        self._add_row(self._form(nc_w), "Zielpfad", self._nc_path)
        nc_lay.addLayout(nc_form)
        nc_btns = self._button_row(
            button("Verbindung testen", lambda: self._test_backup(bs, "nextcloud"),
                   tooltip="WebDAV-Verbindung zu Nextcloud prüfen"),
            button("Backup jetzt erstellen", lambda: self._do_backup_now(bs, "nextcloud"), "primary",
                   "Backup in Nextcloud hochladen")
        )
        self._add_row(self._form(nc_w), "", nc_btns)
        self._backup_toolbox.addItem(nc_w, "Nextcloud")

        lay.addWidget(self._backup_toolbox)

        # ---- Box 3: Wiederherstellen
        restore_box = self._group_box("Wiederherstellen")
        restore_lay = QVBoxLayout(restore_box)
        restore_lay.addWidget(QLabel("Wähle eine lokale Backup-Datei (.zip):",
                                     objectName="pageSubtitle"))
        restore_btns = self._button_row(
            button("Backup wiederherstellen", lambda: self._do_restore(bs),
                   "danger", "Backup-ZIP auswählen und Datenbank ersetzen")
        )
        restore_lay.addLayout(restore_btns)
        lay.addWidget(target_box)
        lay.addWidget(restore_box)
        lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _suggest_backup_password(self, show_password: QCheckBox):
        import secrets
        alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"  # no 0/O/1/l/I
        self._backup_zip_password.setText("".join(secrets.choice(alphabet) for _ in range(20)))
        show_password.setChecked(True)

    def _browse_backup_path(self):
        path = QFileDialog.getExistingDirectory(self, "Backup-Ordner auswählen",
                                                self._backup_path_edit.text())
        if path:
            self._backup_path_edit.setText(path)

    def _backup_values(self) -> dict:
        return {
            "backup_on_close": "true" if self._backup_on_close.isChecked() else "false",
            "backup_keep_count": str(self._backup_keep_count.value()),
            "backup_target": self._backup_target_combo.currentData(),
            "backup_local_path": self._backup_path_edit.text().strip(),
            "backup_network_path": self._net_path_edit.text().strip(),
            "backup_network_requires_auth":
                "true" if self._net_auth_check.isChecked() else "false",
            "backup_network_user": self._net_user.text().strip(),
            "backup_nextcloud_url": self._nc_url.text().strip(),
            "backup_nextcloud_user": self._nc_user.text().strip(),
            "backup_nextcloud_path": self._nc_path.text().strip(),
            "backup_network_password": self._net_pass.text(),
            "backup_nextcloud_password": self._nc_pass.text(),
            "backup_zip_password": self._backup_zip_password.text(),
        }

    def _save_backup_settings(self, password_required: bool = True):
        from bowtally.services import backup_service as bs
        values = self._backup_values()
        if password_required and not values["backup_zip_password"]:
            raise ValidationError("Bitte unter Backup ein Backup-Passwort festlegen.")
        bs._set_password("backup_zip_password", values.pop("backup_zip_password"))
        bs._set_password("backup_network_password", values.pop("backup_network_password"))
        bs._set_password("backup_nextcloud_password", values.pop("backup_nextcloud_password"))
        ss.set_many(values)

    def _test_backup(self, bs, target: str):
        from bowtally.ui.components.toast import Toast
        try:
            self._save_backup_settings()
            if target == "local":
                bs.test_local(self._backup_path_edit.text().strip())
            elif target == "network":
                bs.test_network(
                    self._net_path_edit.text().strip(),
                    self._net_auth_check.isChecked(),
                    self._net_user.text().strip(),
                    self._net_pass.text(),
                )
            else:
                bs.test_nextcloud(
                    self._nc_url.text().strip(),
                    self._nc_user.text().strip(),
                    self._nc_pass.text(),
                    self._nc_path.text().strip(),
                )
        except Exception as exc:
            Toast.show(self, str(exc), Toast.ERROR)
            return
        Toast.show(self, "Verbindung erfolgreich", Toast.SUCCESS)

    def _do_backup_now(self, bs, target: str):
        from bowtally.ui.components.toast import Toast
        try:
            self._save_backup_settings()
            if target == "local":
                result = bs.backup_local()
                Toast.show(self, f"Backup erstellt: {result}", Toast.SUCCESS)
            elif target == "network":
                result = bs.backup_network()
                Toast.show(self, f"Backup erstellt: {result}", Toast.SUCCESS)
            else:
                bs.backup_nextcloud()
                Toast.show(self, "Backup zu Nextcloud hochgeladen", Toast.SUCCESS)
        except Exception as exc:
            show_error(self, exc, "Backup fehlgeschlagen")

    def _do_restore(self, bs):
        path, _ = QFileDialog.getOpenFileName(self, "Backup auswählen", "",
                                               "BowTally-Backup (*.zip)")
        if not path:
            return
        from bowtally.ui.components.confirm_dialog import ConfirmDialog
        if not ConfirmDialog.ask(self, "Datenbank wiederherstellen?",
                                 "Die aktuelle Datenbank wird durch das Backup ersetzt.\n"
                                 "Dieser Vorgang kann nicht rückgängig gemacht werden.",
                                 "Wiederherstellen", destructive=True):
            return
        password, prompt = None, ""
        while True:
            try:
                bs.restore(path, password)
                break
            except bs.BackupPasswordRequired:
                prompt = "Passwort des Backups:"
            except bs.BackupPasswordWrong:
                prompt = "Das Passwort ist falsch. Bitte erneut eingeben:"
            except Exception as exc:
                show_error(self, exc, "Wiederherstellung fehlgeschlagen")
                return
            dialog = QInputDialog(self)
            dialog.setWindowTitle("Backup-Passwort")
            dialog.setLabelText(prompt)
            dialog.setTextEchoMode(QLineEdit.EchoMode.Password)
            dialog.setCancelButtonText("Abbrechen")
            if not dialog.exec():
                return
            password = dialog.textValue()
        if ConfirmDialog.ask(self, "Backup wiederhergestellt",
                             "Die Daten wurden wiederhergestellt. Die App muss neu gestartet "
                             "werden, damit sie wirksam werden.",
                             "Jetzt neu starten", destructive=False, cancel_text="Später"):
            self._restart_app()

    @staticmethod
    def _restart_app():
        frozen = getattr(sys, "frozen", False)      # installed exe: no "-m" needed
        args = [] if frozen else ["-m", "bowtally.main"]
        QProcess.startDetached(sys.executable, args)
        QApplication.instance().quit()

    def _print_tab(self) -> QWidget:
        club = ss.get_club_profile()
        edit_course = MarkdownEdit(club.get("course_description") or "")
        edit_course.setMinimumHeight(120)
        edit_course.setPlaceholderText(
            "z. B. Waldparcours ca. 4 km, festes Schuhwerk erforderlich")
        self.club_edits["course_description"] = edit_course
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.addWidget(help_link("Einstellungen & Stammdaten", "textvorlagen"))

        groups: dict[str, QFormLayout] = {}
        for st in self.settings:
            if st.value_type == "color" or st.key == ss.KEY_UI_THEME_MODE \
                    or st.key in HIDDEN_KEYS \
                    or st.category != "templates" \
                    or st.category in HIDDEN_CATEGORIES:
                continue
            if st.category not in groups:
                box = QGroupBox(CATEGORY_LABELS.get(st.category, st.category or "Allgemein"))
                lay.addWidget(box)
                groups[st.category] = self._form(box)
                lbl = self._flbl("Parcours-Beschreibung")
                lbl.setWordWrap(True)
                groups["templates"].addRow(lbl, _with_grip(edit_course))
            widget = self._widget_for(st)
            self.value_widgets[st.key] = widget
            display = _with_grip(widget) if isinstance(widget, (QPlainTextEdit, MarkdownEdit)) else widget
            label = self._flbl(LABEL_OVERRIDES.get(st.key) or st.description or st.key)
            label.setWordWrap(True)
            label.setToolTip(st.key)
            groups[st.category].addRow(label, display)

        lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    # ------------------------------------------------------------ inventory categories box
    def _behavior_extra(self) -> QWidget:
        """Inventory categories and print colors side by side."""
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 0, 0, 0)
        categories, colors = self._inventory_categories_box(), self._print_colors_box()
        # same size as the print colors: no height of its own (the row is as high as the
        # colors, both fill it) and at least their width
        categories.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Ignored)
        categories.setMinimumWidth(colors.minimumSizeHint().width())
        row.addWidget(categories, 1)
        row.addWidget(colors, 1)
        return w

    def _set_net_auth_editable(self, on: bool):
        """The credentials stay in place; they are only writable with "Anmeldung erforderlich"."""
        for edit in (self._net_user, self._net_pass):
            edit.setReadOnly(not on)

    # ------------------------------------------------------------ fee groups
    def _fee_groups_tab(self) -> QWidget:
        """Fee groups are stored right away; they do not use the Speichern button."""
        page = QWidget()
        lay = QVBoxLayout(page)
        box = QGroupBox("Beitragsgruppen")
        box_lay = QVBoxLayout(box)
        box_lay.addWidget(QLabel(
            "Beitragsgruppen stehen im Mitglied unter <b>Beitrag</b> zur Auswahl; der Betrag "
            "wird dann übernommen.", objectName="pageSubtitle", wordWrap=True))
        box_lay.addWidget(help_link("Mitglieder", "beitragsgruppen"))
        self._fee_group_table = QTableWidget(0, 3)
        t = self._fee_group_table
        t.setHorizontalHeaderLabels(["Beitragsgruppe", "Beitrag", "Zahlungsintervall"])
        t.verticalHeader().hide()
        t.setShowGrid(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        t.horizontalHeader().setStretchLastSection(True)
        # Header linksbündig
        t.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        t.itemDoubleClicked.connect(lambda _i: self._edit_fee_group())
        box_lay.addWidget(t, 1)
        buttons = QHBoxLayout()
        buttons.addWidget(button("Neu", self._add_fee_group, "primary"))
        buttons.addWidget(button("Bearbeiten", self._edit_fee_group))
        buttons.addWidget(button("Löschen", self._delete_fee_group))
        buttons.addStretch()
        box_lay.addLayout(buttons)
        lay.addWidget(box, 1)
        self._reload_fee_groups()
        return page

    def _reload_fee_groups(self):
        groups = ms.list_fee_groups()
        t = self._fee_group_table
        t.setRowCount(len(groups))
        self._fee_groups = {g.id: g for g in groups}
        for row, g in enumerate(groups):
            mtype_name = g.membership_type.name if g.membership_type else "-"
            for col, text in enumerate([g.name, f"{float(g.amount):.2f} €".replace(".", ","),
                                        f"{g.interval or '–'} ({mtype_name})"]):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, g.id)
                if col == 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight
                                          | Qt.AlignmentFlag.AlignVCenter)
                t.setItem(row, col, item)
        t.resizeColumnsToContents()

    def _selected_fee_group(self):
        row = self._fee_group_table.currentRow()
        item = self._fee_group_table.item(row, 0) if row >= 0 else None
        return None if item is None else self._fee_groups.get(item.data(Qt.ItemDataRole.UserRole))

    def _ask_fee_group(self, title: str, group=None):
        """Small dialog with name, amount, interval and membership type; returns their values or None."""
        from bowtally.ui.components.form_field import CurrencyField, Form
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(500, 350)  # larger default size
        form = Form(label_width=140, combo_width=180)
        form.add("name", "Beitragsgruppe", QLineEdit(), required=True)
        form.add("amount", "Beitrag", CurrencyField())
        interval = QComboBox()
        interval.addItem("(ohne)", None)
        for value in ms.PAYMENT_INTERVAL_CHOICES:
            interval.addItem(value, value)
        form.add("interval", "Zahlungsintervall", interval)
        membership_cb = QComboBox()
        membership_cb.addItem("(ohne)", None)
        for mt in ms.list_membership_types():
            membership_cb.addItem(mt.name, mt.id)
        form.add("membership_type_id", "Mitgliedschaftsart", membership_cb)
        form.set_values({"name": group.name if group else "",
                         "amount": float(group.amount) if group else 0.0,
                         "interval": group.interval if group else None,
                         "membership_type_id": group.membership_type_id if group else None})
        baseline = form.snapshot()
        buttons = QHBoxLayout()
        buttons.addStretch()
        save = button("Speichern", None, "primary")
        save.setEnabled(False)
        form.changed.connect(lambda: save.setEnabled(form.snapshot() != baseline))
        save.clicked.connect(lambda: dialog.accept() if form.validate() else None)
        buttons.addWidget(save)
        buttons.addWidget(button("Abbrechen", dialog.reject))
        lay = QVBoxLayout(dialog)
        lay.addWidget(form)
        lay.addLayout(buttons)
        if not dialog.exec():
            return None
        return form.values()

    def _add_fee_group(self):
        values = self._ask_fee_group("Neue Beitragsgruppe")
        if values:
            self._save_fee_group(values)

    def _edit_fee_group(self):
        group = self._selected_fee_group()
        if group is None:
            return
        values = self._ask_fee_group("Beitragsgruppe bearbeiten", group)
        if values:
            self._save_fee_group(values, group.id)

    def _save_fee_group(self, values: dict, group_id: int | None = None):
        try:
            ms.save_fee_group(values["name"], values["amount"], group_id, values["interval"],
                              values.get("membership_type_id"))
        except ValidationError as exc:
            show_error(self, exc, "Beitragsgruppe konnte nicht gespeichert werden")
            return
        self._reload_fee_groups()

    def _delete_fee_group(self):
        group = self._selected_fee_group()
        if group is None:
            return
        group_id, name = group.id, group.name
        used = ms.count_members_in_fee_group(name)
        hint = (f"\n\n{used} Mitglied(er) sind dieser Gruppe zugeordnet; der Eintrag bleibt dort "
                "stehen, lässt sich aber nicht mehr auswählen." if used else "")
        if not ConfirmDialog.ask(self, "Beitragsgruppe löschen?", f"„{name}“ wird gelöscht.{hint}",
                                 "Löschen", destructive=True):
            return
        ms.delete_fee_group(group_id)
        self._reload_fee_groups()

    # ---------------------------------------------------------------- membership types
    def _membership_types_tab(self) -> QWidget:
        """Membership types are stored right away; they do not use the Speichern button."""
        page = QWidget()
        lay = QVBoxLayout(page)
        box = QGroupBox("Mitgliedschaftsarten")
        box_lay = QVBoxLayout(box)
        box_lay.addWidget(QLabel(
            "Mitgliedschaftsarten stehen im Mitglied unter <b>Mitgliedsart</b> zur Auswahl und "
            "können einer Beitragsgruppe zugeordnet werden.", objectName="pageSubtitle",
            wordWrap=True))
        self._membership_type_table = QTableWidget(0, 3)
        t = self._membership_type_table
        t.setHorizontalHeaderLabels(["Mitgliedschaftsart", "Beschreibung", "Typ"])
        t.verticalHeader().hide()
        t.setShowGrid(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        t.setSelectionMode(QTableWidget.SelectionMode.ExtendedSelection)
        t.horizontalHeader().setStretchLastSection(True)
        # Header linksbündig
        t.horizontalHeader().setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        t.itemDoubleClicked.connect(lambda _i: self._edit_membership_type())
        box_lay.addWidget(t, 1)
        buttons = QHBoxLayout()
        buttons.addWidget(button("Neu", self._add_membership_type, "primary"))
        buttons.addWidget(button("Bearbeiten", self._edit_membership_type))
        buttons.addWidget(button("Löschen", self._delete_membership_type))
        buttons.addStretch()
        box_lay.addLayout(buttons)
        lay.addWidget(box, 1)
        self._reload_membership_types()
        return page

    def _reload_membership_types(self):
        types = ms.list_membership_types(include_inactive=True)
        t = self._membership_type_table
        t.setRowCount(len(types))
        self._membership_types = {mt.id: mt for mt in types}
        colors = theme.current()
        for row, mt in enumerate(types):
            is_builtin = getattr(mt, "is_builtin", False)
            type_label = "Standard" if is_builtin else "Benutzerdefiniert"
            for col, text in enumerate([mt.name, mt.description or "–", type_label]):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, mt.id)
                if col == 2:
                    # same convention as Bogenklassen: Standard = muted (grau), Benutzerdefiniert = primary (blau)
                    item.setForeground(QColor(colors["text2"] if is_builtin else colors["primary"]))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                t.setItem(row, col, item)
        t.resizeColumnsToContents()

    def _selected_membership_type(self):
        row = self._membership_type_table.currentRow()
        item = self._membership_type_table.item(row, 0) if row >= 0 else None
        return None if item is None else self._membership_types.get(item.data(Qt.ItemDataRole.UserRole))

    def _ask_membership_type(self, title: str, mt=None):
        from bowtally.ui.components.form_field import Form
        from bowtally.ui.components.markdown_edit import MarkdownEdit
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(500, 350)  # larger default size
        form = Form(label_width=140, combo_width=180)
        form.add("name", "Mitgliedschaftsart", QLineEdit(), required=True)
        description = MarkdownEdit()
        description.setMinimumHeight(80)  # ~3 lines
        form.add("description", "Beschreibung", description)
        form.set_values({"name": mt.name if mt else "", "description": mt.description if mt else ""})
        baseline = form.snapshot()
        buttons = QHBoxLayout()
        buttons.addStretch()
        save = button("Speichern", None, "primary")
        save.setEnabled(False)
        form.changed.connect(lambda: save.setEnabled(form.snapshot() != baseline))
        save.clicked.connect(lambda: dialog.accept() if form.validate() else None)
        buttons.addWidget(save)
        buttons.addWidget(button("Abbrechen", dialog.reject))
        lay = QVBoxLayout(dialog)
        lay.addWidget(form)
        lay.addLayout(buttons)
        if not dialog.exec():
            return None
        return form.values()

    def _add_membership_type(self):
        values = self._ask_membership_type("Neue Mitgliedschaftsart")
        if values:
            self._save_membership_type(values)

    def _edit_membership_type(self):
        mt = self._selected_membership_type()
        if mt is None:
            return
        if getattr(mt, "is_builtin", False):
            Toast.show(self, "Standard-Mitgliedschaftsarten können nicht bearbeitet werden.", Toast.WARNING)
            return
        values = self._ask_membership_type("Mitgliedschaftsart bearbeiten", mt)
        if values:
            self._save_membership_type(values, mt.id)

    def _save_membership_type(self, values: dict, mt_id: int | None = None):
        try:
            ms.save_membership_type(values["name"], values["description"], mt_id)
        except ValidationError as exc:
            show_error(self, exc, "Mitgliedschaftsart konnte nicht gespeichert werden")
            return
        self._reload_membership_types()

    def _delete_membership_type(self):
        mt = self._selected_membership_type()
        if mt is None:
            return
        if getattr(mt, "is_builtin", False):
            Toast.show(self, "Standard-Mitgliedschaftsarten können nicht gelöscht werden.", Toast.WARNING)
            return
        if not ConfirmDialog.ask(self, "Mitgliedschaftsart löschen?",
                                 f"„{mt.name}“ wird deaktiviert und steht nicht mehr zur Auswahl.",
                                 "Löschen", destructive=True):
            return
        ms.delete_membership_type(mt.id)
        self._reload_membership_types()

    def _inventory_categories_box(self) -> QGroupBox:
        """Categories are stored right away; they do not use the Speichern button."""
        box = QGroupBox("Inventarkategorien")
        box_lay = QVBoxLayout(box)
        box_lay.addWidget(help_link("Inventar & Kalender", "inventarkategorien"))
        self._category_list = QListWidget()
        box_lay.addWidget(self._category_list, 1)
        buttons = QHBoxLayout()
        buttons.addWidget(button("Neu", self._add_category, "primary"))
        buttons.addWidget(button("Umbenennen", self._rename_category))
        buttons.addWidget(button("Löschen", self._delete_category))
        buttons.addStretch()
        box_lay.addLayout(buttons)
        self._reload_categories()
        return box

    def _reload_categories(self):
        self._category_list.clear()
        for category in inv.list_categories():
            item = QListWidgetItem(category.name)
            item.setData(Qt.ItemDataRole.UserRole, category.id)
            self._category_list.addItem(item)

    def _ask_text(self, title: str, label: str, text: str = "", items: list | None = None):
        """Text or list choice with a German cancel button; None if cancelled."""
        dialog = QInputDialog(self)
        dialog.setWindowTitle(title)
        dialog.setLabelText(label)
        dialog.setCancelButtonText("Abbrechen")
        if items is None:
            dialog.setTextValue(text)
        else:
            dialog.setComboBoxItems(items)
        return dialog.textValue() if dialog.exec() else None

    def _add_category(self):
        name = self._ask_text("Neue Kategorie", "Name der Kategorie:")
        if name is not None:
            self._save_category(name)

    def _rename_category(self):
        item = self._category_list.currentItem()
        if item is None:
            return
        name = self._ask_text("Kategorie umbenennen", "Neuer Name:", item.text())
        if name is not None:
            self._save_category(name, item.data(Qt.ItemDataRole.UserRole))

    def _save_category(self, name: str, category_id: int | None = None):
        try:
            inv.save_category(name, category_id)
        except ValidationError as exc:
            show_error(self, exc)
        self._reload_categories()

    def _delete_category(self):
        item = self._category_list.currentItem()
        if item is None:
            return
        category_id = item.data(Qt.ItemDataRole.UserRole)
        move_to = None
        count = inv.count_items_in_category(category_id)
        if count:
            others = {c.name: c.id for c in inv.list_categories() if c.id != category_id}
            if not others:
                show_error(self, ValidationError(
                    f"Die Kategorie wird noch von {count} Artikel(n) verwendet. "
                    "Lege zuerst eine zweite Kategorie an, in die sie verschoben werden können."))
                return
            target = self._ask_text("Kategorie löschen",
                                    f"{count} Artikel verwenden „{item.text()}“.\n"
                                    "In welche Kategorie sollen sie verschoben werden?",
                                    items=list(others))
            if target is None:
                return
            move_to = others[target]
        elif not ConfirmDialog.ask(self, "Kategorie löschen?", f"„{item.text()}“ wird gelöscht.",
                                   "Löschen", destructive=True):
            return
        try:
            inv.delete_category(category_id, move_to)
        except ValidationError as exc:
            show_error(self, exc)
        self._reload_categories()

    # ------------------------------------------------------------ email templates tab
    def _email_tab(self) -> QWidget:
        values = {st.key: st.value or "" for st in self.settings}
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setSpacing(10)
        lay.addWidget(help_link("Referenz", "platzhalter-email", "Platzhalter in der Hilfe"))
        for title, subj_key, body_key in (
            ("Anmeldebestätigung", "email_reg_subject", "email_reg_body"),
            ("Zahlungserinnerung", "email_payment_subject", "email_payment_body"),
            ("Startunterlagen", "email_docs_subject", "email_docs_body"),
            ("Ergebnisversand", "email_results_subject", "email_results_body"),
            ("Wartelisten-Nachrücker", "email_waitlist_subject", "email_waitlist_body"),
            ("Helfer-Bestätigung", "email_helper_subject", "email_helper_body"),
            ("Datenauskunft (Mitglieder)", "email_data_request_subject", "email_data_request_body"),
            ("Turnier-Ankündigung", "email_tpl_tournament_announce_subject",
             "email_tpl_tournament_announce_body"),
        ):
            box = QGroupBox(title)
            form = self._form(box)
            subj = QLineEdit(values.get(subj_key, ""))
            body = MarkdownEdit(values.get(body_key, ""))
            body.setMinimumHeight(120)
            self.value_widgets[subj_key] = subj
            self.value_widgets[body_key] = body
            form.addRow(self._flbl("Betreff"), subj)
            form.addRow(self._flbl("Text"), _with_grip(body))
            lay.addWidget(box)
        lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _whatsapp_tab(self) -> QWidget:
        """Like the e-mail tab, but one text per template (WhatsApp has no subject)."""
        values = {st.key: st.value or "" for st in self.settings}
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setSpacing(10)
        note = QLabel("WhatsApp öffnet einen Chat mit vorausgefülltem Text (wa.me); gesendet "
                      "wird erst in WhatsApp. Anhänge sind nicht möglich – Ergebnisversand und "
                      "Turnier-Ankündigung gibt es deshalb nur per E-Mail. Es gelten die "
                      "Platzhalter der E-Mail-Vorlagen.", objectName="pageSubtitle")
        note.setWordWrap(True)
        lay.addWidget(note)
        target_box = QGroupBox("Öffnen mit")
        target_form = self._form(target_box)
        target = QComboBox()
        target.setFixedWidth(SETTINGS_COMBO_W)
        for value in ss.OPTIONS[ss.KEY_WHATSAPP_TARGET]:
            target.addItem(COMBO_LABELS[ss.KEY_WHATSAPP_TARGET][value], value)
        target.setCurrentIndex(max(0, target.findData(values.get(ss.KEY_WHATSAPP_TARGET) or "app")))
        target.setToolTip("WhatsApp-App: der Browser übergibt an WhatsApp Desktop; das klappt nur, "
                          "wenn Windows dem Link whatsapp:// die App zugeordnet hat. "
                          "WhatsApp Web: öffnet web.whatsapp.com direkt im Browser.")
        self.value_widgets[ss.KEY_WHATSAPP_TARGET] = target
        target_form.addRow(self._flbl("WhatsApp öffnen mit"), target)
        if wa_win.is_windows():
            self._wa_status = QLabel()
            self._wa_status.setWordWrap(True)
            assign = button("App zuordnen …", self._assign_whatsapp_desktop,
                            tooltip="Öffnet die Windows-Einstellungen bei den Standard-Apps von "
                                    "WhatsApp Desktop; dort bei WHATSAPP die WhatsApp-App wählen")
            assign.setFixedWidth(SETTINGS_COMBO_W)          # as wide as the combo above
            row = QHBoxLayout()
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(assign)
            row.addWidget(self._wa_status, 1)
            holder = QWidget()
            holder.setLayout(row)
            target_form.addRow(self._flbl("Linktyp whatsapp"), holder)
            target_form.addRow("", help_link("WhatsApp", "whatsapp-app",
                                             "Wie ordne ich WhatsApp Desktop zu?"))
            self._refresh_whatsapp_status()
            QApplication.instance().applicationStateChanged.connect(self._on_app_state)
        lay.addWidget(target_box)
        lay.addWidget(help_link("Referenz", "platzhalter-email", "Platzhalter in der Hilfe"))
        for title, key in (
            ("Anmeldebestätigung", ss.KEY_WHATSAPP_TPL_CONFIRMATION),
            ("Zahlungserinnerung", ss.KEY_WHATSAPP_TPL_PAYMENT),
            ("Startunterlagen", ss.KEY_WHATSAPP_TPL_DOCS),
            ("Wartelisten-Nachrücker", ss.KEY_WHATSAPP_TPL_WAITLIST),
            ("Helfer-Bestätigung", ss.KEY_WHATSAPP_TPL_HELPER),
            ("Datenauskunft (Mitglieder)", ss.KEY_WHATSAPP_TPL_DATA_REQUEST),
        ):
            box = QGroupBox(title)
            form = self._form(box)
            body = MarkdownEdit(values.get(key, ""))
            body.setMinimumHeight(120)
            self.value_widgets[key] = body
            form.addRow(self._flbl("Text"), _with_grip(body))
            lay.addWidget(box)
        lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _refresh_whatsapp_status(self):
        if not wa_win.whatsapp_desktop_installed():
            text, color = "WhatsApp Desktop ist nicht installiert – WhatsApp Web verwenden.", "warning"
        elif wa_win.whatsapp_link_assigned():
            text, color = "Zugeordnet: WhatsApp-Links öffnen WhatsApp Desktop.", "success"
        else:
            text, color = "Nicht zugeordnet: WhatsApp-Links öffnen keine App.", "accent"
        self._wa_status.setText(text)
        self._wa_status.setStyleSheet(f"color: {theme.current()[color]};")

    def _on_app_state(self, state):
        if state == Qt.ApplicationState.ApplicationActive and hasattr(self, "_wa_status"):
            self._refresh_whatsapp_status()       # back from Windows Settings

    def _assign_whatsapp_desktop(self):
        from bowtally.ui.components.toast import Toast
        if not wa_win.open_default_app_settings():
            Toast.show(self, "Die Windows-Einstellungen konnten nicht geöffnet werden.",
                       Toast.WARNING)

    def _category_tab(self, *categories: str, extra: QWidget | None = None) -> QWidget:
        inner = QWidget()
        lay = QVBoxLayout(inner)
        groups: dict[str, QFormLayout] = {}
        for st in self.settings:
            if st.value_type == "color" or st.key == ss.KEY_UI_THEME_MODE \
                    or st.key in HIDDEN_KEYS \
                    or st.category not in categories or st.category in HIDDEN_CATEGORIES:
                continue
            if st.category not in groups:
                box = QGroupBox(CATEGORY_LABELS.get(st.category, st.category or "Allgemein"))
                groups[st.category] = self._form(box)
                lay.addWidget(box)
            widget = self._widget_for(st)
            self.value_widgets[st.key] = widget
            display = _with_grip(widget) if isinstance(widget, (QPlainTextEdit, MarkdownEdit)) else widget
            label = self._flbl(LABEL_OVERRIDES.get(st.key) or st.description or st.key)
            label.setWordWrap(True)
            label.setToolTip(st.key)
            groups[st.category].addRow(label, display)
        if extra is not None:
            lay.addWidget(extra)
        lay.addStretch()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(inner)
        return scroll

    def _advanced_tab(self) -> QWidget:
        page = self._category_tab("advanced")
        hint = QLabel(f"Die Logdatei liegt unter {config.LOG_PATH}", objectName="pageSubtitle")
        hint.setWordWrap(True)
        hint.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout = page.widget().findChild(QGroupBox).layout()
        layout.addRow("", button("Logfile öffnen", lambda: open_path(self, config.LOG_PATH),
                                 tooltip="app.log mit dem Standardprogramm öffnen"))
        layout.addRow(hint)
        layout.addRow(help_link("Einstellungen & Stammdaten", "erweitert"))
        return page

    def _confirm_debug_mode(self, saved_values: dict) -> bool:
        """Debug is risky: asks before it is switched on; on refusal the combo goes back."""
        if ConfirmDialog.ask(
                self, "Debug-Modus aktivieren?",
                "Der Debug-Modus schreibt sehr ausführliche Protokolle in die Datei app.log. "
                "Die Datei wächst schnell und kann personenbezogene Daten und Dateipfade "
                "enthalten.\n\nAktiviere ihn nur auf Anweisung des Supports.",
                "Debug aktivieren", destructive=False):
            return True
        combo = self.value_widgets[ss.KEY_LOG_LEVEL]
        combo.setCurrentIndex(max(0, combo.findData(saved_values[ss.KEY_LOG_LEVEL])))
        return False

    def _widget_for(self, st):
        value = st.value or ""
        if st.value_type == "boolean":
            w = QCheckBox()
            w.setChecked(value.lower() in ("1", "true", "yes", "ja"))
        elif st.value_type == "integer":
            w = QSpinBox()
            w.setRange(-1_000_000, 1_000_000)
            if st.key == ss.KEY_PARTICIPANTS_PER_GROUP:
                w.setRange(1, 999)
                w.setToolTip("Im Turnier-Assistenten: Startgruppen = maximale Teilnehmerzahl "
                             "geteilt durch diesen Wert (aufgerundet)")
            w.setValue(int(value or 0))
            w.setFixedWidth(SETTINGS_COMBO_W)
        elif st.category in MULTILINE_CATEGORIES:
            w = MarkdownEdit(value)
            w.setMinimumHeight(120)
        elif st.key in ss.OPTIONS:
            w = QComboBox()
            display = COMBO_LABELS.get(st.key, {})
            for val in ss.OPTIONS[st.key]:
                w.addItem(display.get(val, val), val)
            idx = w.findData(value) if value else -1
            if value and idx < 0:       # keep a value saved earlier (e.g. a free-text font name)
                w.addItem(value, value)
                idx = w.count() - 1
            w.setCurrentIndex(idx if idx >= 0 else 0)
            w.setFixedWidth(SETTINGS_COMBO_W)
        elif st.value_type == "path":
            w = QWidget()
            w.edit = QLineEdit(value)
            row = QHBoxLayout(w)
            row.setContentsMargins(0, 0, 0, 0)
            row.addWidget(w.edit)
            row.addWidget(self._menu_icon_button(lambda _=False, e=w.edit: self._browse_path(e)))
        else:
            w = QLineEdit(value)
        return w

    @staticmethod
    def _menu_icon_button(slot) -> QPushButton:
        """Schmaler Button mit Hamburger-Icon (≡) für die Pfadauswahl."""
        return burger_button("Durchsuchen", slot)

    def _nav_box(self) -> QGroupBox:
        box = QGroupBox("Navigation")
        lay = QVBoxLayout(box)
        self._nav_list_widget = QListWidget()
        self._nav_list_widget.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self._nav_list_widget.setDefaultDropAction(Qt.DropAction.MoveAction)
        self._nav_list_widget.setAlternatingRowColors(True)
        raw = ss.get("nav_order") or ""
        try:
            saved = json.loads(raw) if raw else []
        except Exception:
            saved = []
        # handle both old string format and new dict format
        if saved and isinstance(saved[0], str):
            saved = [{"key": k, "visible": True} for k in saved]
        vis_map = {e["key"]: e.get("visible", True) for e in saved if isinstance(e, dict)}
        ordered = [e["key"] for e in saved if isinstance(e, dict) and e["key"] in NAV_LABELS]
        ordered += [k for k in NAV_KEYS if k not in ordered]
        for key in ordered:
            self._add_nav_item(key, vis_map.get(key, True))
        self._nav_list_widget.setMinimumHeight(len(ordered) * 38 + 8)   # all rows visible, the page scrolls
        reset_btn = button("Standardreihenfolge wiederherstellen", self._reset_nav_order)
        hint = QLabel("Änderungen werden nach Neustart der App wirksam.",
                      objectName="pageSubtitle")
        lay.addWidget(self._nav_list_widget)
        lay.addWidget(reset_btn)
        lay.addWidget(hint)
        return box

    def _add_nav_item(self, key: str, visible: bool) -> None:
        t = theme.current()
        muted = t["text2"]
        locked = key in NAV_LOCKED
        item = QListWidgetItem()
        item.setData(Qt.ItemDataRole.UserRole, key)
        item.setData(VISIBLE_ROLE, visible)
        item.setSizeHint(QSize(0, 36))
        self._nav_list_widget.addItem(item)
        self._nav_list_widget.setItemWidget(item, self._make_nav_row(key, visible, locked))

    def _make_nav_row(self, key: str, visible: bool, locked: bool) -> QWidget:
        t = theme.current()
        muted = t["text2"]
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(4, 0, 4, 0)
        h.setSpacing(6)
        grip = QLabel()
        grip.setPixmap(theme.pixmap("grip", muted, 16))
        h.addWidget(grip)
        lbl = QLabel(NAV_LABELS[key])
        if not visible:
            lbl.setStyleSheet(f"color:{muted};")
        h.addWidget(lbl, 1)
        eye_btn = QToolButton()
        eye_icon = "eye" if visible else "eye-off"
        eye_color = t["primary"] if visible else muted
        eye_btn.setIcon(QIcon(theme.pixmap(eye_icon, eye_color, 16)))
        if locked:
            eye_btn.setEnabled(False)
            eye_btn.setToolTip("Dieser Eintrag kann nicht ausgeblendet werden")
        else:
            eye_btn.setToolTip("Ausblenden" if visible else "Einblenden")
            eye_btn.clicked.connect(lambda _=False, k=key: self._toggle_nav_visibility(k))
        h.addWidget(eye_btn)
        return w

    def _toggle_nav_visibility(self, key: str) -> None:
        for i in range(self._nav_list_widget.count()):
            item = self._nav_list_widget.item(i)
            if item.data(Qt.ItemDataRole.UserRole) == key:
                new_vis = not bool(item.data(VISIBLE_ROLE))
                item.setData(VISIBLE_ROLE, new_vis)
                locked = key in NAV_LOCKED
                self._nav_list_widget.setItemWidget(item, self._make_nav_row(key, new_vis, locked))
                self._update_save_btn()
                return

    def _reset_nav_order(self):
        self._nav_list_widget.clear()
        for key in NAV_KEYS:
            self._add_nav_item(key, True)
        self._update_save_btn()

    def _browse_path(self, edit: QLineEdit):
        path, _ = QFileDialog.getOpenFileName(self, "Datei auswählen", edit.text())
        if path:
            edit.setText(path)

    @staticmethod
    def _value_of(w) -> str:
        if isinstance(w, QCheckBox):
            return "true" if w.isChecked() else "false"
        if isinstance(w, QSpinBox):
            return str(w.value())
        if isinstance(w, QComboBox):
            data = w.currentData()
            return data if data is not None else w.currentText()
        if isinstance(w, QLineEdit):
            return w.text().strip()
        if isinstance(w, (QPlainTextEdit, MarkdownEdit)):
            return w.toPlainText().strip()
        return w.edit.text().strip()

    # ------------------------------------------------------------ save
    def _save(self):
        self._close_dialog()
