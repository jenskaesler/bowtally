# -*- coding: utf-8 -*-
"""Member management (global): master data, membership, sports data, bank data, functions,
helper history, notes and files."""
from datetime import date

from PySide6.QtCore import QSettings, QSize, Qt, Signal
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDoubleSpinBox,
                               QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit,
                               QPlainTextEdit, QTabWidget, QTableWidget,
                               QTableWidgetItem, QToolButton, QVBoxLayout, QWidget)

from bowtally.io.importer import MEMBER_IMPORT_FIELDS
from bowtally.services import member_service as ms
from bowtally.services import settings_service as ss
from bowtally.services import tournament_service as ts
from bowtally.services.settings_service import (KEY_EMAIL_TPL_DATA_REQUEST,
                                                KEY_WHATSAPP_TPL_DATA_REQUEST)
from bowtally.services import ValidationError
from bowtally.ui import burger_button, busy, button, show_error, theme
from bowtally.ui.components.action_bar import Action
from bowtally.ui.components.confirm_dialog import ConfirmDialog
from bowtally.ui.components.data_table import (Cell, ROW_HEIGHT, optional, optional_columns,
                                               optional_values)
from bowtally.ui.components.empty_state import EmptyState
from bowtally.ui.components.form_field import DateField, Form, email_validator
from bowtally.ui.components.toast import Toast
from bowtally.ui.constants import SETTINGS_COMBO_W, SETTINGS_LABEL_W
from bowtally.ui.components.files_panel import FilesPanel
from bowtally.ui.components.half_height import keep_half_height
from bowtally.ui.components.member_header import MemberHeaderCard
from bowtally.ui.components.status_chip import (CHIP_ROLE, MEMBER_PAYMENT_KINDS, ChipDelegate,
                                                membership_chip)
from bowtally.ui.dialogs.export_helper import export_menu, open_path
from bowtally.ui.dialogs.import_dialog import run_import
from bowtally.ui.dialogs.record_dialog import RecordDialog
from bowtally.ui.utils.mailto import open_mailto
from bowtally.ui.utils.whatsapp import normalize_phone, open_whatsapp
from bowtally.ui.views import ListView, menu

HEADERS = ["Mitgliedsnummer", "Name", "Ort", "E-Mail", "Status", "Mitgliedsart", "Turnierhelfer"]
# existing data fields that can be shown on demand (header right-click)
MEMBER_OPTIONAL = [
    (optional("first_name", "Vorname"), lambda m: m.first_name),
    (optional("last_name", "Nachname"), lambda m: m.last_name),
    (optional("street", "Straße"), lambda m: m.street),
    (optional("postal_code", "PLZ"), lambda m: m.postal_code),
    (optional("phone", "Telefon"), lambda m: m.phone),
    (optional("birthday", "Geburtstag"), lambda m: m.birthday),
    (optional("member_since", "Mitglied seit"), lambda m: m.member_since),
    (optional("cancelled_on", "Gekündigt zum"), lambda m: m.cancelled_on),
    (optional("info_by_mail", "Info per E-Mail"), lambda m: m.info_by_mail),
    (optional("consent_given", "Einwilligung"), lambda m: m.consent_given),
    (optional("consent_date", "Einwilligung am"), lambda m: m.consent_date),
    (optional("account_holder", "Kontoinhaber"), lambda m: m.account_holder),
    (optional("iban", "IBAN"), lambda m: m.iban),
    (optional("bic", "BIC"), lambda m: m.bic),
    (optional("bank_name", "Bank"), lambda m: m.bank_name),
    (optional("sepa_direct_debit", "SEPA-Lastschrift"), lambda m: m.sepa_direct_debit),
    (optional("sepa_mandate_ref", "Mandatsreferenz"), lambda m: m.sepa_mandate_ref),
    (optional("sepa_mandate_date", "Mandat vom"), lambda m: m.sepa_mandate_date),
    (optional("notes", "Notizen"), lambda m: m.notes),
    (optional("department", "Abteilung"), lambda m: m.department),
    (optional("association_name", "Verband"), lambda m: m.association_name),
    (optional("fee_group", "Beitragsgruppe"), lambda m: m.fee_group),
    (optional("payment_status", "Zahlungsstatus"), lambda m: m.payment_status),
    (optional("disciplines", "Disziplinen"), lambda m: m.disciplines),
    (optional("team", "Mannschaft"), lambda m: m.team),
]
# Base data only: bank, fee, sports qualification data and birthday never leave the app
# through exports
EXPORT_HEADERS = ["Mitgliedsnummer", "Nachname", "Vorname", "Straße", "PLZ", "Ort", "Telefon",
                  "E-Mail", "Mitglied seit", "Gekündigt am", "Status", "Mitgliedsart", "Abteilung",
                  "Turnierhelfer"]
AUTO_ENTRY_TIP = "Automatisch erfasster Einsatz, nicht änderbar"
HELPER_TIP = "Erst „Helfer“ ankreuzen (Stammdaten → Rollen)"
FUNCTION_TIP = "Erst „Zusatzfunktion“ ankreuzen (Stammdaten → Rollen)"
_HEADER_ALIGN = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter


def _hours_text(hours) -> str:
    return "–" if hours is None else f"{hours:.1f}".replace(".", ",")


def _iban_validator(value) -> str | None:
    return None if ms.is_valid_iban(value) else "Die IBAN ist ungültig"


class _HistoryEntryDialog(RecordDialog):
    """Add / edit a manual helper history entry, optionally linked to an existing tournament."""
    _default_size = (760, 520)
    _size_name = "HistoryEntryDialog_v2"

    def __init__(self, member_id: int, entry=None, parent=None):
        self._member_id, self._entry = member_id, entry
        super().__init__("Einsatz bearbeiten" if entry else "Einsatz hinzufügen", parent=parent)
        if entry:
            self.form.set_values({"tournament_id": entry.tournament_id,
                                  "tournament_name": entry.tournament_name, "date": entry.date,
                                  "role": entry.role, "hours": entry.hours})
        self._baseline = self.form.snapshot()
        self.form.fields["tournament_id"].widget.currentIndexChanged.connect(self._prefill)

    def _prefill(self):
        t = self._tournaments.get(self.form.values()["tournament_id"])
        if t:
            self.form.fields["tournament_name"].set_value(t.name)
            self.form.fields["date"].set_value(t.date)

    def _setup_form(self):
        hours = QDoubleSpinBox()
        hours.setDecimals(1)
        hours.setRange(0, 999)
        combo = QComboBox()
        combo.addItem("(kein Turnier)", None)
        self._tournaments = {t.id: t for t in ts.list_tournaments()}
        for t in self._tournaments.values():
            combo.addItem(f"{t.name} ({t.date:%d.%m.%Y})" if t.date else t.name, t.id)
        self.form.add("tournament_id", "Turnier (optional)", combo)
        self.form.add("tournament_name", "Turniername", QLineEdit(), required=True)
        self.form.add("date", "Datum", DateField())
        self.form.add("role", "Rolle/Aufgabe", QLineEdit())
        self.form.add("hours", "Stunden", hours)

    def _do_save(self) -> bool:
        try:
            if self._entry:
                ms.update_history(self._entry.id, self.form.values())
            else:
                ms.add_history(self._member_id, self.form.values())
        except Exception as exc:
            show_error(self, exc, "Einsatz konnte nicht gespeichert werden")
            return False
        return True


def _choice_combo(choices: list[str], editable: bool = True) -> QComboBox:
    """Combo with the suggested values; editable, so an exception can be typed."""
    combo = QComboBox()
    combo.setEditable(editable)
    combo.addItems(choices)
    if editable:
        combo.setCurrentText("")
    return combo


def _multi_choice_combo(choices: list[str]) -> QComboBox:
    """Combo with checkable items for multi-selection. Stores as comma-separated string.

    QComboBox closes its popup on every item click by default (its internal view
    connects clicks straight to hidePopup()), which makes a checkable list look like
    it only accepts one pick per dropdown-open. We intercept mouse releases on the
    popup's viewport ourselves, toggle the checkbox there, and swallow the event so
    the popup stays open for further picks."""
    from PySide6.QtCore import QEvent, Qt, Signal
    from PySide6.QtGui import QStandardItemModel, QStandardItem
    from PySide6.QtWidgets import QTreeView

    class MultiSelectCombo(QComboBox):
        valueChanged = Signal(str)

        def __init__(self, choices, parent=None):
            super().__init__(parent)
            self.setEditable(True)
            self.lineEdit().setReadOnly(True)
            self.lineEdit().setPlaceholderText("Bitte wählen…")
            self._model = QStandardItemModel()
            self.setModel(self._model)

            # QTreeView (not the default QListView) so checkable items paint a checkbox.
            tree_view = QTreeView()
            tree_view.setHeaderHidden(True)
            tree_view.setRootIsDecorated(False)
            tree_view.setItemsExpandable(False)
            tree_view.setIndentation(0)
            tree_view.setUniformRowHeights(True)
            tree_view.setMinimumWidth(340)
            self.setView(tree_view)
            tree_view.viewport().installEventFilter(self)

            for choice in choices:
                item = QStandardItem(choice)
                item.setCheckable(True)
                item.setCheckState(Qt.CheckState.Unchecked)
                self._model.appendRow(item)

            sep = QStandardItem()
            sep.setFlags(Qt.ItemFlag.NoItemFlags)
            self._model.appendRow(sep)

            clear_item = QStandardItem("Alles abwählen")
            clear_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            clear_item.setData("__clear_all__", Qt.ItemDataRole.UserRole)
            self._model.appendRow(clear_item)

            select_all_item = QStandardItem("Alle auswählen")
            select_all_item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
            select_all_item.setData("__select_all__", Qt.ItemDataRole.UserRole)
            self._model.appendRow(select_all_item)

            self._model.itemChanged.connect(self._on_item_changed)
            # No row is ever "current": an editable QComboBox re-syncs the line edit to
            # the model's display text at currentIndex whenever that row's data changes.
            # With the default currentIndex 0, checking/unchecking the first item overwrote
            # our own comma-joined text with just that one item's label; index -1 never
            # matches any row, so that auto-sync never fires (matching every other row,
            # which already differs from currentIndex 0 and was never affected).
            self.setCurrentIndex(-1)

        def eventFilter(self, obj, event):
            if obj is not self.view().viewport():
                return super().eventFilter(obj, event)
            et = event.type()
            if et == QEvent.Type.MouseButtonPress:
                # Qt's own view wires "pressed" straight to hidePopup(); swallowing the
                # press (not just the later release) stops that signal from ever firing,
                # which is what caused the popup to flicker/half-close on every click.
                return True
            if et in (QEvent.Type.MouseButtonRelease, QEvent.Type.MouseButtonDblClick):
                index = self.view().indexAt(event.pos())
                if index.isValid():
                    self._activate(self._model.itemFromIndex(index))
                return True   # keep the popup open regardless of where it was clicked
            return super().eventFilter(obj, event)

        def _activate(self, item):
            if item is None:
                return
            role = item.data(Qt.ItemDataRole.UserRole)
            if role == "__clear_all__":
                self._set_all(Qt.CheckState.Unchecked)
            elif role == "__select_all__":
                self._set_all(Qt.CheckState.Checked)
            elif item.isCheckable():
                item.setCheckState(Qt.CheckState.Unchecked
                                   if item.checkState() == Qt.CheckState.Checked
                                   else Qt.CheckState.Checked)

        def _set_all(self, state):
            for row in range(self._model.rowCount()):
                m = self._model.item(row)
                if m and m.isCheckable():
                    m.setCheckState(state)

        def _on_item_changed(self, _item):
            self._update_display()
            self.valueChanged.emit(self.current_data())

        def _update_display(self):
            checked = [self._model.item(row).text() for row in range(self._model.rowCount())
                      if self._model.item(row) and self._model.item(row).isCheckable()
                      and self._model.item(row).checkState() == Qt.CheckState.Checked]
            text = ", ".join(checked)
            self.lineEdit().setText(text)
            self.lineEdit().setCursorPosition(0)   # show the start, not the (scrolled-to) end
            self.lineEdit().setToolTip(text)        # full list on hover if it doesn't all fit

        def current_data(self) -> str:
            return ", ".join([
                self._model.item(row).text()
                for row in range(self._model.rowCount())
                if self._model.item(row) and self._model.item(row).isCheckable()
                and self._model.item(row).checkState() == Qt.CheckState.Checked
            ])

        def set_current_data(self, value: str):
            vals = [v.strip() for v in (value or "").split(",") if v.strip()]
            self._model.blockSignals(True)
            for row in range(self._model.rowCount()):
                m = self._model.item(row)
                if m and m.isCheckable():
                    m.setCheckState(Qt.CheckState.Checked if m.text() in vals
                                    else Qt.CheckState.Unchecked)
            self._model.blockSignals(False)
            self._update_display()

    combo = MultiSelectCombo(choices)
    combo.setMinimumWidth(340)
    return combo


def _fee_group_combo() -> QComboBox:
    """Fee groups from the settings; item data = (amount, interval). A stored name that no
    longer exists is added as a plain entry, so the member keeps it."""
    combo = QComboBox()
    combo.addItem("(keine)", None)
    for g in ms.list_fee_groups():
        combo.addItem(g.name, (float(g.amount), g.interval))
    return combo


def _money(value) -> str:
    return f"{float(value or 0):.2f} €".replace(".", ",")


class _FunctionEntryDialog(RecordDialog):
    """Add / edit one club office of a member."""
    _default_size = (640, 420)

    def __init__(self, member_id: int, entry=None, parent=None):
        self._member_id, self._entry = member_id, entry
        super().__init__("Funktion bearbeiten" if entry else "Funktion hinzufügen", parent=parent)
        if entry:
            self.form.set_values({"function": entry.function, "area": entry.area,
                                  "start_date": entry.start_date, "end_date": entry.end_date,
                                  "notes": entry.notes})
        self._baseline = self.form.snapshot()

    def _setup_form(self):
        self.form.add("function", "Funktion", _choice_combo(ms.FUNCTION_CHOICES), required=True)
        self.form.add("area", "Zuständigkeitsbereich", QLineEdit())
        self.form.add("start_date", "Von", DateField())
        self.form.add("end_date", "Bis", DateField())
        notes = QPlainTextEdit()
        notes.setTabChangesFocus(True)
        notes.setFixedHeight(notes.fontMetrics().lineSpacing() * 4 + 22)     # four lines
        self.form.add("notes", "Notizen", notes)

    def _do_save(self) -> bool:
        try:
            if self._entry:
                ms.update_function(self._entry.id, self.form.values())
            else:
                ms.add_function(self._member_id, self.form.values())
        except Exception as exc:
            show_error(self, exc, "Funktion konnte nicht gespeichert werden")
            return False
        return True


class _PaymentEntryDialog(RecordDialog):
    """Add / edit one fee payment of a member."""
    _default_size = (620, 420)

    def __init__(self, member_id: int, entry=None, parent=None):
        self._member_id, self._entry = member_id, entry
        super().__init__("Zahlung bearbeiten" if entry else "Zahlung hinzufügen", parent=parent)
        self.form.set_values(
            {"date": entry.date, "amount": float(entry.amount or 0), "status": entry.status,
             "period": entry.period, "notes": entry.notes}
            if entry else {"date": date.today(), "status": "bezahlt"})
        self._baseline = self.form.snapshot()

    def _setup_form(self):
        amount = QDoubleSpinBox()
        amount.setDecimals(2)
        amount.setRange(0, 99999)
        amount.setSuffix(" €")
        self.form.add("date", "Datum", DateField(), required=True)
        self.form.add("amount", "Betrag", amount)
        self.form.add("status", "Status", _choice_combo(ms.PAYMENT_STATUS_CHOICES, editable=False))
        self.form.add("period", "Zeitraum", QLineEdit())
        self.form.fields["period"].widget.setPlaceholderText("z. B. 2026 oder 1. Halbjahr 2026")
        self.form.add("notes", "Notizen", QLineEdit())

    def _do_save(self) -> bool:
        try:
            if self._entry:
                ms.update_payment(self._entry.id, self.form.values())
            else:
                ms.add_payment(self._member_id, self.form.values())
        except Exception as exc:
            show_error(self, exc, "Zahlung konnte nicht gespeichert werden")
            return False
        return True


class MemberDialog(RecordDialog):
    """Create / edit a member: profile card above tabs; every tab is a two-column grid of boxes
    (like the settings dialog), each box with its own Form."""
    _default_size = (1240, 900)        # every tab (and the tab bar) fits without scrolling
    _size_name = "MemberDialog_v5"
    _LABEL_W, _COMBO_W = 150, 180

    def __init__(self, record=None, parent=None):
        self._record = record
        self._loading = True       # while values are set, the consent date is not prefilled
        self._club = ss.get_club_profile()
        super().__init__("Neues Mitglied" if record is None else record.full_name, parent=parent)
        if record is None:
            values = {"member_number": ms.next_member_number(), "membership_status": "aktiv",
                      "payment_status": "offen", "sport_active": True}
        else:
            values = {k: getattr(record, k) for k in (*ms.TEXT_FIELDS, *ms.DATE_FIELDS,
                                                      *ms.BOOL_FIELDS, *ms.FLOAT_FIELDS)}
            values["fee_amount"] = float(values["fee_amount"] or 0)
        self.set_header(self._header, grow_default=False)     # the default size counts it already
        values.update(self._club_association())      # the club profile wins over stored values
        stored_group = values.get("fee_group")
        if stored_group and self._fee_group.findText(stored_group) < 0:
            self._fee_group.addItem(stored_group, None)      # deleted group: keep the name
        self._fee_group.blockSignals(True)                   # stored values are not "a pick"
        for form in self._all_forms:
            form.set_values({k: v for k, v in values.items() if k in form.fields})
        self._fee_group.blockSignals(False)
        self._previous_group_index = self._fee_group.currentIndex()
        self._update_fee_hint()
        self._loading = False
        self._set_consent_row(self._field("consent_given").value())
        self._set_exempt_row(self._field("fee_exempt").value())
        self._set_helper_box(self._field("is_tournament_helper").value())
        self._set_function_box(self._field("additional_function").value())
        self._update_header()
        self._baseline = self._snapshot()
        self.saved_id: int | None = None
        self.saved_name: str = ""

    # ---------------------------------------------------------------- layout helpers
    def _new_form(self) -> Form:
        form = Form(label_width=self._LABEL_W, combo_width=self._COMBO_W)
        self._all_forms.append(form)
        form.changed.connect(self._update_header)
        return form

    def _boxed_page(self, columns: list) -> QWidget:
        """Two columns of titled boxes, like the settings dialog."""
        page = QWidget()
        grid = QGridLayout(page)
        grid.setContentsMargins(0, 8, 0, 0)
        grid.setSpacing(10)
        for col, boxes in enumerate(columns):
            for row, (title, form) in enumerate(boxes):
                box = QGroupBox(title)       # fills its grid cell: side by side = same height
                lay = QVBoxLayout(box)
                lay.setContentsMargins(12, 10, 12, 10)
                lay.addWidget(form)
                lay.addStretch(1)
                grid.addWidget(box, row, col)
                self._form_pages[form] = page
            grid.setColumnStretch(col, 1)
        grid.setRowStretch(max(len(c) for c in columns), 1)
        return page

    def _field(self, key: str):
        return next(f.fields[key] for f in self._all_forms if key in f.fields)

    def _form_of(self, key: str) -> Form:
        return next(f for f in self._all_forms if key in f.fields)

    def _values(self) -> dict:
        values = {k: v for form in self._all_forms for k, v in form.values().items()}
        # the fee group combo carries the amount as item data; stored is the name
        text = self._fee_group.currentText().strip()
        values["fee_group"] = text if self._fee_group.currentIndex() > 0 else None
        return values

    def _club_association(self) -> dict:
        """Federation data of the club profile; when it is filled, members follow it."""
        return {k: v for k, v in (("association_name", self._club.get("federation")),
                                  ("association_member_number", self._club.get("club_number")))
                if v}

    # ---------------------------------------------------------------- tabs
    def _setup_form(self):
        self._all_forms, self._form_pages = [], {}
        self._helper_on = self._function_on = False     # lists are writable with their checkbox
        self._hours: dict = {}                          # helper hours of this / last year
        self._body_layout.removeWidget(self.form)
        self.form.setParent(None)
        self.form = person = self._new_form()      # RecordDialog focuses this form first
        person.add("member_number", "Mitgliedsnummer", QLineEdit(), required=True, short=True)
        person.add("first_name", "Vorname", QLineEdit(), required=True)
        person.add("last_name", "Nachname", QLineEdit(), required=True)
        person.add("birthday", "Geburtstag", DateField())
        address = self._new_form()
        address.add("street", "Straße", QLineEdit())
        address.add("address_extra", "Adresszusatz", QLineEdit())
        address.fields["address_extra"].widget.setPlaceholderText("z. B. Hinterhaus, c/o")
        address.add("postal_code", "PLZ", QLineEdit(), short=True)
        address.add("city", "Ort", QLineEdit())
        contact = self._new_form()
        contact.add("phone", "Telefon", QLineEdit())
        contact.add("email", "E-Mail", QLineEdit(), validator=email_validator)
        contact.add("info_by_mail", "Info per E-Mail", QCheckBox("Vereinsinfos per E-Mail erhalten"))
        privacy = self._new_form()
        consent = QCheckBox("Einwilligung Datenverarbeitung")
        privacy.add("consent_given", "Einwilligung", consent)
        privacy.add("consent_date", "Einwilligung am", DateField())
        privacy.add("photo_consent", "Fotos", QCheckBox("Fotoveröffentlichung erlaubt"))
        consent.toggled.connect(self._on_consent_toggled)
        roles = self._new_form()
        helper = QCheckBox("Helfer")
        helper.setToolTip("Nur aktive Helfer lassen sich im Turnier aus der Mitgliederkartei "
                          "zuweisen")
        roles.add("is_tournament_helper", "Helfer", helper)
        function = QCheckBox("Zusatzfunktion")
        function.setToolTip("Amt oder Rolle im Verein (Vorsitzender, Kassierer, Trainer …): gibt "
                            "die Liste unter „Funktionen und Helfer“ zur Bearbeitung frei")
        roles.add("additional_function", "Funktion", function)
        helper.toggled.connect(self._set_helper_box)
        function.toggled.connect(self._set_function_box)
        base_page = self._boxed_page([[("Person", person), ("Datenschutz", privacy),
                                       ("Rollen", roles)],
                                      [("Anschrift", address), ("Kontakt", contact)]])

        membership = self._new_form()
        membership.add("membership_status", "Mitgliedsstatus",
                       _choice_combo(ms.MEMBERSHIP_STATUS_CHOICES))
        membership.add("membership_type", "Mitgliedsart", _choice_combo(ms.MEMBERSHIP_TYPE_CHOICES))
        membership.add("department", "Abteilung", _choice_combo(ms.DEPARTMENT_CHOICES))
        membership.add("member_since", "Mitglied seit", DateField())
        membership.add("cancelled_on", "Gekündigt zum", DateField())
        self.membership_form = membership
        # "activated" (not currentIndexChanged): fires on every user pick from the list, even
        # when the index doesn't change (e.g. the editable combo's blank state still reports
        # index 0 internally, so picking the first entry wouldn't otherwise fire anything).
        self.membership_form.fields["membership_type"].widget.activated.connect(
            self._on_membership_type_changed)
        federation = self._new_form()
        federation.add("association_name", "Verband", QLineEdit())
        federation.add("association_member_number", "Verbandsnummer", QLineEdit(), short=True)
        federation.add("dual_membership_note", "Doppelmitgliedschaft",
                       _choice_combo(["", *ms.DUAL_MEMBERSHIP_CHOICES], editable=False))
        if self._club_association():
            for key in ("association_name", "association_member_number"):
                federation.fields[key].set_read_only(True)
                federation.fields[key].widget.setToolTip(
                    "Kommt aus dem Vereinsprofil (Einstellungen → Vereinsprofil) und gilt für "
                    "alle Mitglieder")
        membership_page = self._boxed_page([[("Mitgliedschaft", membership)],
                                            [("Verband", federation)]])

        sports = self._new_form()
        # Disziplinen und Sportgerät: Multi-Select (Checkbox-Liste)
        # Wettkampfklasse: reines Dropdown (nicht editierbar)
        team_edit = QLineEdit()
        disciplines_combo = _multi_choice_combo(["3D", "Feld", "Halle", "WA 720", "WA 50m", "FITA"])
        equipment_combo = _multi_choice_combo(["Recurve", "Compound", "Blankbogen", "Langbogen", "Jagdrecurve", "Traditional"])
        sports.add("disciplines", "Disziplinen", disciplines_combo)
        sports.add("equipment", "Sportgerät", equipment_combo)
        # Form.add() just reset these to the form's default combo width; widen them back
        # (must happen after add(), otherwise add() overwrites it again).
        disciplines_combo.setFixedWidth(340)
        equipment_combo.setFixedWidth(340)
        sports.add("competition_class", "Wettkampfklasse", _choice_combo(["Herren", "Damen", "Jugend", "Junioren", "Master", "Senioren"], editable=False))
        sports.add("team", "Mannschaft", team_edit)
        sports.add("performance_level", "Leistungsniveau", _choice_combo(["Freizeit", "Landesliga", "Bundesliga", "Nationalkader", "International"], editable=True))
        sports.add("license_number", "Lizenz-/Passnummer", QLineEdit(), short=True)
        # Trainer: nur Mitglieder mit der Funktion "Trainer" - gespeichert als Name (Textfeld)
        trainer_combo = QComboBox()
        trainer_combo.setEditable(True)
        trainer_combo.addItem("Bitte wählen", "")
        for member in ms.list_members_with_function("Trainer"):
            trainer_combo.addItem(f"{member.last_name or ''}, {member.first_name or ''}",
                                  f"{member.last_name or ''}, {member.first_name or ''}")
        sports.add("coach", "Trainer", trainer_combo)
        qualifications = self._new_form()
        qualifications.add("competition_eligible", "Wettkampf", QCheckBox("Wettkampfberechtigung"))
        qualifications.add("sport_active", "Sportlich", QCheckBox("Sportlich aktiv"))
        qualifications.add("referee_qualified", "Kampfrichter",
                           QCheckBox("Kampfrichter-Qualifikation"))
        qualifications.add("range_officer_qualified", "Schießleiter",
                           QCheckBox("Schießleiter-Qualifikation"))
        sports_page = self._boxed_page([[("Sportliche Daten", sports)],
                                        [("Berechtigungen und Qualifikationen", qualifications)]])

        account = self.bank_form = self._new_form()
        copy_name = QToolButton(objectName="iconButton",
                                toolTip="Vor- und Nachname als Kontoinhaber übernehmen")
        copy_name.setIcon(theme.icon("copy", theme.current()["text2"]))
        copy_name.clicked.connect(self._copy_account_holder)
        account.add("account_holder", "Kontoinhaber", QLineEdit(), trailing=copy_name)
        account.add("iban", "IBAN", QLineEdit(), validator=_iban_validator)
        account.add("bic", "BIC (optional)", QLineEdit())
        account.add("bank_name", "Name der Bank", QLineEdit())
        sepa = self._new_form()
        sepa.add("sepa_direct_debit", "Einzugsermächtigung",
                 QCheckBox("Einzugsermächtigung erteilt"))
        sepa.add("sepa_mandate_ref", "Mandatsreferenz", QLineEdit())
        sepa.add("sepa_mandate_date", "Mandat erteilt am", DateField())
        bank_page = self._boxed_page([[("Konto", account)], [("SEPA-Lastschrift", sepa)]])

        fee = self._new_form()
        self._fee_group = _fee_group_combo()
        fee.add("fee_group", "Beitragsgruppe", self._fee_group)
        amount = QDoubleSpinBox()
        amount.setDecimals(2)
        amount.setRange(0, 99999)
        amount.setSuffix(" €")
        self._fee_reset = QToolButton(objectName="iconButton")
        self._fee_reset.setIcon(theme.icon("refresh", theme.current()["text2"]))
        self._fee_reset.clicked.connect(self._reset_fee_amount)
        fee.add("fee_amount", "Beitrag", amount, trailing=self._fee_reset)
        amount.valueChanged.connect(self._update_fee_hint)
        exempt = QCheckBox("Beitragsbefreiung")
        fee.add("fee_exempt", "Befreiung", exempt)
        fee.add("fee_exempt_reason", "Grund", QLineEdit())
        exempt.toggled.connect(self._on_exempt_toggled)
        self._previous_group_index = 0
        self._fee_group.currentIndexChanged.connect(self._on_fee_group_changed)
        method = self._new_form()
        method.add("payment_method", "Zahlungsart", _choice_combo(ms.PAYMENT_METHOD_CHOICES))
        method.add("payment_interval", "Zahlungsintervall",
                   _choice_combo(ms.PAYMENT_INTERVAL_CHOICES))
        fee_page = self._boxed_page([[("Beitrag", fee)], [("Zahlungsweise", method)]])
        fee_page.layout().setRowStretch(1, 0)          # the payments take the free height
        fee_page.layout().addWidget(self._build_payments(), 2, 0, 1, 2)
        fee_page.layout().setRowStretch(2, 1)

        self._header = MemberHeaderCard()
        self._tabs = QTabWidget()
        self._tabs.setIconSize(QSize(16, 16))
        self._files_panel = FilesPanel(
            None if self._record is None else self._record.id, "Mitglied", ms.list_member_files,
            ms.add_member_file, ms.remove_member_file, ms.member_file_path)
        notes_page = self._build_notes()
        self._all_forms.append(self.notes_form)
        self._form_pages[self.notes_form] = notes_page
        for icon, page, title in (("users", base_page, "Stammdaten"),
                                  ("money", bank_page, "Bankverbindung"),
                                  ("flag", membership_page, "Mitgliedschaft"),
                                  ("euro", fee_page, "Beitrag"),
                                  ("target", sports_page, "Sport"),
                                  ("badge", self._build_roles_tab(), "Funktionen und Helfer"),
                                  ("file", self._files_panel, "Dokumente"),
                                  ("edit", notes_page, "Notizen")):
            self._tabs.addTab(page, theme.tab_icon(icon), title)
        self._body_layout.addWidget(self._tabs)

    def _payment_status(self) -> str:
        """Follows the payments list; a new member starts as 'offen'."""
        return (self._record.payment_status or "offen") if self._record is not None else "offen"

    def _on_fee_group_changed(self, _index: int):
        """Picking a fee group takes over amount and interval, unless the member has values of
        their own (not 0 / empty and different from the previous group's)."""
        data = self._fee_group.currentData()
        previous = self._fee_group.itemData(self._previous_group_index)
        self._previous_group_index = self._fee_group.currentIndex()
        if data is None:
            self._update_fee_hint()
            return
        amount, interval = data
        prev_amount, prev_interval = previous or (0.0, None)
        current_amount = self._field("fee_amount").value()
        if not current_amount or current_amount == prev_amount:
            self._field("fee_amount").set_value(float(amount))
        current_interval = self._field("payment_interval").value()
        if interval and (not current_interval or current_interval == prev_interval):
            self._field("payment_interval").set_value(interval)
        self._update_fee_hint()

    def _on_membership_type_changed(self, _index: int):
        """When membership type is selected, check if it has an associated fee group
        and pre-fill the fee group and amount."""
        membership_type_name = self._field("membership_type").value()
        if not membership_type_name:
            return
        fee_group = ms.get_fee_group_for_membership_type(membership_type_name)
        if fee_group:
            idx = self._fee_group.findText(fee_group.name)
            if idx >= 0:
                self._fee_group.blockSignals(True)
                self._fee_group.setCurrentIndex(idx)
                self._fee_group.blockSignals(False)
                self._on_fee_group_changed(idx)

    def _update_fee_hint(self, *_):
        """The button next to the amount is live while the member deviates from the group."""
        data = self._fee_group.currentData()
        group_amount = data[0] if data else None
        own = float(self._field("fee_amount").value() or 0)
        deviates = group_amount is not None and abs(own - group_amount) > 0.004
        self._fee_reset.setEnabled(deviates)
        self._fee_reset.setToolTip(f"Weicht von der Beitragsgruppe ab – Gruppenbetrag "
                                   f"übernehmen ({_money(group_amount)})" if deviates
                                   else "Der Betrag entspricht der Beitragsgruppe")

    def _reset_fee_amount(self):
        data = self._fee_group.currentData()
        if data:
            self._field("fee_amount").set_value(float(data[0]))

    def _update_header(self, *_):
        if self._loading:
            return
        v = self._values()
        functions = ([f.function for f in ms.current_functions(self._record.id)]
                     if self._record is not None else [])
        self._header.set_member(v["first_name"], v["last_name"], v["member_number"], v["city"],
                                v["membership_status"], v["membership_type"],
                                v["is_tournament_helper"], functions, v["member_since"],
                                self._payment_status(), self._hours)

    def _set_consent_row(self, on: bool):
        self._field("consent_date").set_read_only(not on)

    def _set_exempt_row(self, on: bool):
        self._field("fee_exempt_reason").set_read_only(not on)

    def _on_exempt_toggled(self, on: bool):
        self._set_exempt_row(on)
        if not self._loading and not on:      # no reason without an exemption
            self._field("fee_exempt_reason").set_value(None)

    def _on_consent_toggled(self, on: bool):
        self._set_consent_row(on)
        if not self._loading:      # a click: prefill today / forget the date
            self._field("consent_date").set_value(date.today() if on else None)

    def _set_helper_box(self, on: bool):
        self._helper_on = bool(on)
        self._update_roles_visibility()
        if self._record is not None:
            self._update_history_buttons()

    def _set_function_box(self, on: bool):
        self._function_on = bool(on)
        self._update_roles_visibility()
        if self._record is not None:
            self._update_function_buttons()

    def _copy_account_holder(self):
        values = self._values()
        self.bank_form.fields["account_holder"].set_value(
            f"{values['first_name']} {values['last_name']}".strip())

    # ---------------------------------------------------------------- payments
    def _build_payments(self) -> QWidget:
        box = QGroupBox("Zahlungen")
        lay = QVBoxLayout(box)
        lay.setContentsMargins(12, 10, 12, 10)
        if self._record is None:
            lay.addWidget(QLabel("Zahlungen können nach dem ersten Speichern erfasst werden.",
                                 objectName="pageSubtitle"))
            return box
        self._payments = t = QTableWidget(0, 5)
        t.setHorizontalHeaderLabels(["Datum", "Betrag", "Status", "Zeitraum", "Notizen"])
        t.verticalHeader().hide()
        t.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
        t.setMinimumHeight(120)
        t.setShowGrid(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        t.horizontalHeader().setStretchLastSection(True)
        t.horizontalHeader().setDefaultAlignment(_HEADER_ALIGN)
        t.setItemDelegateForColumn(2, ChipDelegate(t))
        t.itemSelectionChanged.connect(self._update_payment_buttons)
        t.itemDoubleClicked.connect(lambda _i: self._edit_payment())
        self._btn_pay_edit = button("Bearbeiten", self._edit_payment)
        self._btn_pay_delete = button("Löschen", self._delete_payment)
        buttons = QHBoxLayout()
        buttons.addWidget(button("Zahlung hinzufügen", self._add_payment))
        buttons.addWidget(self._btn_pay_edit)
        buttons.addWidget(self._btn_pay_delete)
        buttons.addStretch()
        lay.addWidget(t, 1)
        lay.addLayout(buttons)
        self._reload_payments()
        return box

    def _reload_payments(self):
        self._payment_rows = {p.id: p for p in ms.list_payments(self._record.id)}
        t = self._payments
        t.setRowCount(len(self._payment_rows))
        for row, p in enumerate(self._payment_rows.values()):
            cells = [f"{p.date:%d.%m.%Y}", _money(p.amount), p.status, p.period or "–",
                     p.notes or "–"]
            for col, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, p.id)
                if col == 1:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight
                                          | Qt.AlignmentFlag.AlignVCenter)
                if col == 2:
                    item.setData(CHIP_ROLE, (p.status, MEMBER_PAYMENT_KINDS.get(p.status, "neutral")))
                t.setItem(row, col, item)
        t.resizeColumnsToContents()
        t.setColumnWidth(2, t.fontMetrics().horizontalAdvance("●  Rückstand") + 48)   # chip width
        self._update_payment_buttons()
        self._record = ms.get_member(self._record.id)      # the status follows the list
        self._update_header()

    def _selected_payment(self):
        row = self._payments.currentRow()
        item = self._payments.item(row, 0) if row >= 0 else None
        return self._payment_rows[item.data(Qt.ItemDataRole.UserRole)] if item else None

    def _update_payment_buttons(self):
        on = self._selected_payment() is not None
        self._btn_pay_edit.setEnabled(on)
        self._btn_pay_delete.setEnabled(on)

    def _add_payment(self):
        if _PaymentEntryDialog(self._record.id, parent=self).exec():
            self._reload_payments()

    def _edit_payment(self):
        entry = self._selected_payment()
        if entry is not None and _PaymentEntryDialog(self._record.id, entry, self).exec():
            self._reload_payments()

    def _delete_payment(self):
        entry = self._selected_payment()
        if entry is None or not ConfirmDialog.ask(
                self, "Zahlung löschen?", f"Die Zahlung vom {entry.date:%d.%m.%Y} wird gelöscht."):
            return
        try:
            ms.delete_payment(entry.id)
        except Exception as exc:
            show_error(self, exc, "Zahlung konnte nicht gelöscht werden")
            return
        self._reload_payments()

    # ---------------------------------------------------------------- functions + helper history
    def _build_roles_tab(self) -> QWidget:
        """One tab, two boxes: functions on top, helper history below. Each box, and the tab
        itself, only shows while its role checkbox (Stammdaten → Rollen) is on."""
        self._roles_page = page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 8, 0, 0)
        lay.setSpacing(10)
        self._fn_box = QGroupBox("Funktionen")
        self._hist_box = QGroupBox("Helferhistorie")
        for box, content in ((self._fn_box, self._build_functions()),
                            (self._hist_box, self._build_history())):
            box_lay = QVBoxLayout(box)
            box_lay.setContentsMargins(12, 10, 12, 10)
            box_lay.addWidget(content)
            lay.addWidget(box, 1)
        return page

    def _update_roles_visibility(self):
        self._fn_box.setVisible(self._function_on)
        self._hist_box.setVisible(self._helper_on)
        idx = self._tabs.indexOf(self._roles_page)
        if idx >= 0:
            self._tabs.setTabVisible(idx, self._function_on or self._helper_on)

    # ---------------------------------------------------------------- functions (club offices)
    def _build_functions(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        if self._record is None:
            lay.addWidget(QLabel("Funktionen können nach dem ersten Speichern gepflegt werden.",
                                 objectName="pageSubtitle"))
            lay.addStretch()
            return page
        self._functions = t = QTableWidget(0, 4)
        t.setHorizontalHeaderLabels(["Funktion", "Zuständigkeitsbereich", "Von", "Bis"])
        t.verticalHeader().hide()
        t.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
        t.setMinimumHeight(110)
        t.setShowGrid(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        t.horizontalHeader().setStretchLastSection(True)
        t.horizontalHeader().setDefaultAlignment(_HEADER_ALIGN)
        t.itemSelectionChanged.connect(self._update_function_buttons)
        t.itemDoubleClicked.connect(lambda _i: self._edit_function())
        self._btn_fn_edit = button("Bearbeiten", self._edit_function)
        self._btn_fn_delete = button("Löschen", self._delete_function)
        self._btn_fn_add = button("Funktion hinzufügen", self._add_function)
        buttons = QHBoxLayout()
        buttons.addWidget(self._btn_fn_add)
        buttons.addWidget(self._btn_fn_edit)
        buttons.addWidget(self._btn_fn_delete)
        buttons.addStretch()
        lay.addWidget(t, 1)
        lay.addLayout(buttons)
        self._reload_functions()
        return page

    def _reload_functions(self):
        self._function_rows = {f.id: f for f in ms.list_functions(self._record.id)}
        t = self._functions
        t.setRowCount(len(self._function_rows))
        fmt = lambda d: f"{d:%d.%m.%Y}" if d else "–"  # noqa: E731
        for row, f in enumerate(self._function_rows.values()):
            for col, text in enumerate([f.function, f.area or "–", fmt(f.start_date),
                                        fmt(f.end_date)]):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, f.id)
                if f.notes:
                    item.setToolTip(f.notes)
                t.setItem(row, col, item)
        t.resizeColumnsToContents()
        self._update_function_buttons()
        self._update_header()

    def _selected_function(self):
        row = self._functions.currentRow()
        item = self._functions.item(row, 0) if row >= 0 else None
        return self._function_rows[item.data(Qt.ItemDataRole.UserRole)] if item else None

    def _update_function_buttons(self):
        on = self._function_on and self._selected_function() is not None
        self._btn_fn_add.setEnabled(self._function_on)
        self._btn_fn_edit.setEnabled(on)
        self._btn_fn_delete.setEnabled(on)
        for btn in (self._btn_fn_add, self._btn_fn_edit, self._btn_fn_delete):
            btn.setToolTip("" if self._function_on else FUNCTION_TIP)

    def _add_function(self):
        if _FunctionEntryDialog(self._record.id, parent=self).exec():
            self._reload_functions()

    def _edit_function(self):
        entry = self._selected_function()
        if self._function_on and entry is not None and _FunctionEntryDialog(self._record.id, entry, self).exec():
            self._reload_functions()

    def _delete_function(self):
        entry = self._selected_function()
        if entry is None or not ConfirmDialog.ask(self, "Funktion löschen?",
                                                  f"„{entry.function}“ wird endgültig gelöscht."):
            return
        try:
            ms.delete_function(entry.id)
        except Exception as exc:
            show_error(self, exc, "Funktion konnte nicht gelöscht werden")
            return
        self._reload_functions()

    # ---------------------------------------------------------------- helper history
    def _build_history(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        if self._record is None:
            lay.addWidget(QLabel("Die Helferhistorie kann nach dem ersten Speichern gepflegt "
                                 "werden.", objectName="pageSubtitle"))
            return page
        self._history = QTableWidget(0, 4)
        t = self._history
        t.setHorizontalHeaderLabels(["Turnier", "Datum", "Rolle/Aufgabe", "Stunden"])
        t.verticalHeader().hide()
        t.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
        t.setMinimumHeight(110)
        t.setShowGrid(False)
        t.setAlternatingRowColors(True)
        t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        t.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        t.horizontalHeader().setStretchLastSection(True)
        t.horizontalHeader().setDefaultAlignment(_HEADER_ALIGN)
        t.itemSelectionChanged.connect(self._update_history_buttons)
        self._btn_edit = button("Bearbeiten", self._edit_entry)
        self._btn_delete = button("Löschen", self._delete_entry)
        self._btn_add_entry = button("Einsatz hinzufügen", self._add_entry)
        buttons = QHBoxLayout()
        buttons.addWidget(self._btn_add_entry)
        buttons.addWidget(self._btn_edit)
        buttons.addWidget(self._btn_delete)
        buttons.addStretch()
        lay.addWidget(t, 1)
        lay.addLayout(buttons)
        self._reload_history()
        return page

    def _reload_history(self):
        self._hours = ms.helper_hours(self._record.id)
        self._update_header()
        self._entries = {e.id: e for e in ms.list_history(self._record.id)}
        t = self._history
        t.setRowCount(len(self._entries))
        for row, e in enumerate(self._entries.values()):
            texts = [e.tournament_name, f"{e.date:%d.%m.%Y}" if e.date else "–",
                     e.role or "–", _hours_text(e.hours)]
            for col, text in enumerate(texts):
                item = QTableWidgetItem(text)
                item.setData(Qt.ItemDataRole.UserRole, e.id)
                if not ms.is_manual_entry(e):
                    item.setToolTip(AUTO_ENTRY_TIP)
                t.setItem(row, col, item)
        self._update_history_buttons()

    def _selected_entry(self):
        row = self._history.currentRow()
        item = self._history.item(row, 0) if row >= 0 else None
        return self._entries[item.data(Qt.ItemDataRole.UserRole)] if item else None

    def _update_history_buttons(self):
        entry = self._selected_entry()
        editable = self._helper_on and entry is not None and ms.is_manual_entry(entry)
        self._btn_add_entry.setEnabled(self._helper_on)
        self._btn_add_entry.setToolTip("" if self._helper_on else HELPER_TIP)
        for btn in (self._btn_edit, self._btn_delete):
            btn.setEnabled(editable)
            btn.setToolTip("" if editable else AUTO_ENTRY_TIP if self._helper_on else HELPER_TIP)

    def _add_entry(self):
        if _HistoryEntryDialog(self._record.id, parent=self).exec():
            self._reload_history()

    def _edit_entry(self):
        if _HistoryEntryDialog(self._record.id, self._selected_entry(), self).exec():
            self._reload_history()

    def _delete_entry(self):
        if not ConfirmDialog.ask(self, "Einsatz löschen?", "Der Einsatz wird endgültig gelöscht."):
            return
        try:
            ms.delete_history(self._selected_entry().id)
        except Exception as exc:
            show_error(self, exc, "Einsatz konnte nicht gelöscht werden")
            return
        self._reload_history()

    # ---------------------------------------------------------------- notes
    def _build_notes(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 0, 0)
        self.notes_form = Form()
        self.notes_form.set_labels_on_top()
        notes = QPlainTextEdit()
        self.notes_form.add("notes", "Notizen", notes)
        lay.addWidget(self.notes_form)
        lay.addStretch()
        keep_half_height(page, notes)
        return page

    # ---------------------------------------------------------------- save
    def _snapshot(self) -> tuple:
        return sum((form.snapshot() for form in self._all_forms), ())

    def _is_dirty(self) -> bool:
        return self._snapshot() != self._baseline

    def _on_save(self):
        for form in self._all_forms:
            if not form.validate():
                self._tabs.setCurrentWidget(self._form_pages[form])
                return
        if self._do_save():
            self._baseline = self._snapshot()
            self._update_dirty()

    def _do_save(self) -> bool:
        values = self._values()
        if not values["fee_exempt"]:
            values["fee_exempt_reason"] = None
        if not values["consent_given"]:
            values["consent_date"] = None
        if (values["iban"] or values["birthday"]) and not values["consent_given"] \
                and not ConfirmDialog.ask(
                    self, "Einwilligung fehlt",
                    "IBAN oder Geburtstag sind hinterlegt, aber die Einwilligung zur "
                    "Datenverarbeitung ist nicht angekreuzt.\n\nTrotzdem speichern?",
                    "Trotzdem speichern", destructive=False):
            return False
        try:
            with busy():
                member = (ms.create_member(values) if self._record_id is None
                          else ms.update_member(self._record_id, values))
        except Exception as exc:
            show_error(self, exc, "Mitglied konnte nicht gespeichert werden")
            return False
        self.saved_id, self.saved_name = member.id, f"{member.first_name} {member.last_name}"
        return True


class MembersView(ListView):
    def __init__(self, parent=None):
        empty = EmptyState("users", "Keine Mitglieder",
                           "Lege neue Mitglieder an oder importiere eine Mitgliederliste.",
                           "Neues Mitglied")
        super().__init__("Mitglieder", HEADERS + optional_columns(MEMBER_OPTIONAL), empty,
                         search_placeholder="Name oder Mitgliedsnummer …")
        empty.actionTriggered.connect(self.new_item)

        # Filter (linksbündig unter Titel/Subtitle)
        self._show_inactive = QCheckBox("Inaktive Mitglieder anzeigen")
        self._show_inactive.setChecked(
            QSettings("BowTally", "BowTally").value("members/show_inactive", False, type=bool))
        self._show_inactive.toggled.connect(self.refresh)
        self._show_inactive.toggled.connect(
            lambda v: QSettings("BowTally", "BowTally").setValue("members/show_inactive", v))
        self._payment_filter = QComboBox()
        self._payment_filter.addItem("Alle", None)
        for status in ms.PAYMENT_STATUS_CHOICES:
            self._payment_filter.addItem(status, status)
        self._payment_filter.currentIndexChanged.connect(lambda *_: self.refresh())
        filter_bar = QHBoxLayout()
        filter_bar.addWidget(self._show_inactive)
        filter_bar.addSpacing(16)
        filter_bar.addWidget(QLabel("Beitrag"))
        filter_bar.addWidget(self._payment_filter)
        filter_bar.addStretch()
        self.main_layout.insertLayout(1, filter_bar)

        burger_menu = menu(self, [
            ("Importieren", self._import, True),
            None,
            ("Fällige Beiträge erzeugen", self._create_due_payments, True),
        ])
        export_sub = export_menu(self, "mitglieder", self._export_sheets,
                                 lambda: len(self.table.visible_ids())
                                 if self.table.is_filtered() else None,
                                 extra_actions=(("Mitgliederliste als PDF", self._export_pdf),))
        export_sub.setTitle("Exportieren")
        export_action = burger_menu.insertMenu(burger_menu.actions()[0], export_sub)
        export_action.setIcon(theme.icon("file"))
        self.header.add(
            button("Neues Mitglied", self.new_item, "primary", "Neues Mitglied anlegen (Strg+N)"),
            burger_button("Weitere Aktionen", menu=burger_menu))
        self.table.activated.connect(self.edit_item)
        self._rows: dict[int, object] = {}

    # ---------------------------------------------------------------- data
    def refresh(self):
        with busy():
            members = ms.list_members(include_inactive=self._show_inactive.isChecked(),
                                      payment_status=self._payment_filter.currentData())
        self._rows = {m.id: m for m in members}
        self.table.set_rows([[
            m.member_number,
            m.full_name if m.active else f"{m.full_name} (inaktiv)",
            m.city or "",
            m.email or "",
            Cell(ms.member_status(m), chip=membership_chip(ms.member_status(m))),
            m.membership_type or "",
            "Ja" if m.is_tournament_helper else "-",
        ] + optional_values(MEMBER_OPTIONAL, m) for m in members], [m.id for m in members])
        self.header.set_subtitle(f"{len(members)} Mitglieder")
        self.on_selection(self.table.selected_ids())

    # ---------------------------------------------------------------- selection
    def _entries(self, row_id) -> list:
        m = self._rows[row_id]
        entries = [("Bearbeiten", self.edit_item)]
        if m.email:
            entries.append(("Datenauskunft per E-Mail senden", lambda: self._send_data_request(row_id)))
        if normalize_phone(m.phone):
            entries.append(("Datenauskunft per WhatsApp senden",
                            lambda: self._send_data_request_whatsapp(row_id)))
        entries.append(("Als inaktiv markieren" if m.active else "Wieder aktivieren",
                        lambda: self._set_active(row_id, not m.active)))
        return entries + [None, ("Löschen", self.delete_selected)]

    def context_entries(self, row_id):
        return self._entries(row_id) if row_id in self._rows else []

    def on_selection(self, ids: list):
        if not ids:
            self.action_bar.set_actions("", [])
            return
        actions = [Action("Bearbeiten", self.edit_item, tooltip="Mitglied bearbeiten"),
                   Action("Löschen", self.delete_selected, "danger")]
        self.action_bar.set_actions(self.selection_info(len(ids), "Mitglied", "Mitglieder"), actions)

    # ---------------------------------------------------------------- new / edit
    def new_item(self):
        self._open_dialog(MemberDialog(parent=self))

    def edit_item(self, *_):
        ids = self.table.selected_ids()
        if ids and ids[0] in self._rows:
            self._open_dialog(MemberDialog(self._rows[ids[0]], parent=self))

    def _open_dialog(self, dlg: MemberDialog):
        if dlg.exec() and dlg.saved_id:
            Toast.show(self, f"{dlg.saved_name} gespeichert", Toast.SUCCESS)
            self.refresh()
            self.table.select_ids([dlg.saved_id])

    # ---------------------------------------------------------------- actions
    def delete_selected(self):
        ids = [i for i in self.table.selected_ids() if i in self._rows]
        if not ids:
            return
        names = ", ".join(self._rows[i].full_name for i in ids)
        if not ConfirmDialog.ask(self, "Mitglied löschen?",
                                 f"{names}\n\nDas Mitglied wird endgültig gelöscht.",
                                 "Löschen", destructive=True):
            return
        blocked = []
        with busy():
            for i in ids:
                try:
                    ms.delete_member(i)
                except ValidationError:
                    blocked.append(i)
        if blocked and ConfirmDialog.ask(
                self, "Turnierdaten vorhanden",
                f"{len(blocked)} Mitglieder waren bereits bei Turnieren eingesetzt und können "
                "nicht gelöscht werden. Stattdessen als inaktiv markieren?",
                "Deaktivieren", destructive=False):
            for i in blocked:
                ms.set_active(i, False)
        if len(ids) > len(blocked):
            Toast.show(self, f"{len(ids) - len(blocked)} Mitglieder gelöscht", Toast.SUCCESS)
        self.refresh()

    def _create_due_payments(self):
        if not ConfirmDialog.ask(
                self, "Fällige Beiträge erzeugen?",
                "Für jedes aktive, nicht befreite Mitglied mit Beitrag wird eine offene Zahlung "
                "für die aktuelle Periode angelegt (Jahr, Halbjahr, Quartal oder Monat je nach "
                "Zahlungsintervall). Mitglieder, die für diese Periode schon eine Zahlung haben, "
                "werden übersprungen.", "Erzeugen", destructive=False):
            return
        with busy():
            r = ms.create_due_payments()
        Toast.show(self, f"{r['created']} Beiträge erzeugt, {r['existing']} waren schon da, "
                         f"{r['skipped']} ohne Beitrag/befreit", Toast.SUCCESS)
        self.refresh()

    def _set_active(self, member_id: int, active: bool):
        ms.set_active(member_id, active)
        self.refresh()

    def _send_data_request(self, member_id: int):
        m = self._rows[member_id]
        open_mailto(KEY_EMAIL_TPL_DATA_REQUEST, m.email, {
            "name": f"{m.first_name} {m.last_name}", "first_name": m.first_name,
            "last_name": m.last_name, "daten": ms.data_summary(member_id),
        }, self, as_draft=True)

    def _send_data_request_whatsapp(self, member_id: int):
        m = self._rows[member_id]
        open_whatsapp(KEY_WHATSAPP_TPL_DATA_REQUEST, m.phone, {
            "name": f"{m.first_name} {m.last_name}", "first_name": m.first_name,
            "last_name": m.last_name, "daten": ms.data_summary(member_id),
        }, self)

    # ---------------------------------------------------------------- import / export
    def _import(self):
        res = run_import(self, MEMBER_IMPORT_FIELDS, "Mitglieder importieren")
        if res is None:
            return
        records, strategy = res
        try:
            with busy():
                r = ms.import_members(records, strategy)
        except Exception as exc:
            show_error(self, exc, "Import fehlgeschlagen")
            return
        Toast.show(self, f"Import abgeschlossen: {r['created']} neu, {r['updated']} "
                         f"aktualisiert, {r['skipped']} übersprungen", Toast.SUCCESS)
        self.refresh()

    def _export_members(self, filtered: bool) -> list:
        ids = self.table.visible_ids() if filtered else list(self._rows)
        return [self._rows[i] for i in ids if i in self._rows]

    def _export_pdf(self):
        from bowtally.reports.member_list import build_member_list
        members = self._export_members(self.table.is_filtered())
        try:
            with busy():
                path = build_member_list(members)
        except Exception as exc:
            show_error(self, exc, "PDF konnte nicht erstellt werden")
            return
        Toast.show(self, f"Mitgliederliste erstellt: {path.name}", Toast.SUCCESS,
                   ("Öffnen", lambda: open_path(self, path)))

    def _export_sheets(self, filtered: bool):
        return [("Mitglieder", EXPORT_HEADERS, [
            [m.member_number, m.last_name, m.first_name, m.street, m.postal_code, m.city,
             m.phone, m.email, m.member_since, m.cancelled_on, ms.member_status(m),
             m.membership_type, m.department, "Ja" if m.is_tournament_helper else "Nein"]
            for m in self._export_members(filtered)])]
