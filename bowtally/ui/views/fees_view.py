# -*- coding: utf-8 -*-
"""Entry fees of the active tournament: dialog CRUD, delete protection, load templates."""
from PySide6.QtWidgets import QDialog, QLineEdit, QPlainTextEdit, QVBoxLayout

from bowtally.services import tournament_service as ts
from bowtally.ui import button, busy, show_error, theme
from bowtally.ui.components.action_bar import Action
from bowtally.ui.components.confirm_dialog import ConfirmDialog
from bowtally.ui.components.data_table import Cell
from bowtally.ui.components.empty_state import EmptyState
from bowtally.ui.components.form_field import CurrencyField, Form
from bowtally.ui.components.toast import Toast
from bowtally.ui.context import context
from bowtally.ui.views import ListView
from bowtally.ui.views.participants_view import money

HEADERS = ["Bezeichnung", "Betrag", "Teilnehmer", "Beschreibung"]
CLOSED_HINT = "Das Turnier ist abgeschlossen, Änderungen sind gesperrt."
PHASE_LOCK_HINT = "Startgebühren können nach der Ausschreibungs-Phase nicht mehr geändert werden."


def _locked(t) -> tuple[bool, str]:
    """Returns (locked, hint)."""
    if t.status == "closed":
        return True, CLOSED_HINT
    if ts.phase_index(t.phase) > ts.phase_index("announcement"):
        return True, PHASE_LOCK_HINT
    return False, ""


class AmountField(CurrencyField):
    """Euro amount (mask __,__ €, grows to ____,__ €); blank counts as 0."""

    def __init__(self):
        super().__init__(allow_empty=False)


class FeeDialog(QDialog):
    """Add / edit one entry fee."""
    _default_size = (480, 400)

    def __init__(self, tournament_id: int, fee=None, parent=None):
        super().__init__(parent)
        self._fee = fee
        self._tournament_id = tournament_id
        title = "Neue Startgebühr" if fee is None else f"Gebühr bearbeiten: {fee.name}"
        self.setWindowTitle(title)
        if fee:
            self.form.set_values({"name": fee.name, "amount": fee.amount,
                                  "description": fee.description or ""})
        self._editing_id = fee.id if fee else None
        self._baseline = self.form.snapshot()

    def _setup_form(self):
        self.form.add("name", "Bezeichnung", QLineEdit(), required=True)
        self.form.add("amount", "Betrag", CurrencyField(allow_empty=False), required=True)
        desc = QPlainTextEdit()
        desc.setFixedHeight(70)
        self.form.add("description", "Beschreibung", desc)

    def _do_save(self) -> bool:
        vals = self.form.values()
        data = {
            "name": vals["name"],
            "amount": float(vals["amount"]),
            "description": vals["description"] or "",
        }
        try:
            with busy():
                fee = ts.save_fee(self._tournament_id, data, self._editing_id)
        except Exception as exc:
            from bowtally.ui import show_error
            show_error(self, exc, "Startgebühr konnte nicht gespeichert werden")
            return False
        self._fee = fee
        return True


class FeesView(ListView):
    def __init__(self, parent=None):
        empty = EmptyState("file", "Keine Startgebühren",
                           "Lege Startgebühren an oder übernimm die Vorlagen.",
                           "Vorlagen laden")
        super().__init__("Startgebühren", HEADERS, empty,
                         search_placeholder="Bezeichnung …")
        empty.actionTriggered.connect(self.load_templates)
        self.btn_templates = button("Vorlagen laden", self.load_templates,
                                    tooltip="Standard-Gebühren (Einstellungsvorlagen) kopieren")
        self.btn_new = button("Neue Gebühr", self.new_item, "primary",
                              "Neue Startgebühr anlegen (Strg+N)")
        self.header.add(self.btn_templates, self.btn_new)
        self.table.activated.connect(self.edit_item)
        self.tournament = None
        self._fees, self._usage = {}, {}
        self._editing_id = None

    def set_tournament(self, t):
        self.tournament = t
        self.refresh()

    def refresh(self):
        if self.tournament is None:
            return
        t = self.tournament = ts.get_tournament(self.tournament.id)
        fees = t.fees
        self._fees = {f.id: f for f in fees}
        self._usage = ts.fee_usage(t.id)
        self.table.set_rows([[f.name, Cell(f.amount, text=money(f.amount)),
                              self._usage.get(f.id, 0), f.description] for f in fees],
                          [f.id for f in fees])
        locked, _hint = _locked(t)
        self.btn_new.setEnabled(not locked)
        self.btn_templates = self.btn_templates if hasattr(self, 'btn_templates') else None
        self.header.set_subtitle(f"{len(fees)} Gebühren · werden in der Ausschreibung und "
                                 "der Einnahmenübersicht verwendet")
        self.on_selection(self.table.selected_ids())

    def _selected(self):
        return self._fees.get(self.table.selected_id())

    def on_selection(self, ids):
        f = self._selected()
        if f is None:
            self.action_bar.set_actions("", [])
            return
        used = self._usage.get(f.id, 0)
        locked, hint = _locked(self.tournament)
        self.action_bar.set_actions(f.name, [
            Action("Bearbeiten", self.edit_item, enabled=not locked,
                   tooltip=hint if locked else "Im Dialog bearbeiten"),
            Action("Löschen", self.delete_item, "danger", enabled=not used and not locked,
                   tooltip=f"Löschen nicht möglich: {used} Teilnehmern zugewiesen" if used
                   else hint if locked else "Startgebühr löschen (mit Rückfrage)")])

    def context_entries(self, row_id):
        used = self._usage.get(row_id, 0)
        return [("Bearbeiten", self.edit_item),
                ("Löschen", self.delete_item, not used,
                 f"{used} Teilnehmern zugewiesen" if used else "")]

    def new_item(self):
        dlg = FeeDialog(tournament_id=self.tournament.id, parent=self)
        if dlg.exec():
            self.refresh()
            self.table.select_ids([dlg._fee.id])

    def edit_item(self, *_):
        f = self._selected()
        if f is None:
            return
        dlg = FeeDialog(tournament_id=self.tournament.id, fee=f, parent=self)
        if dlg.exec():
            self.refresh()
            self.table.select_ids([dlg._fee.id])

    def delete_item(self):
        f = self._selected()
        if f is None or not ConfirmDialog.ask(self, "Startgebühr löschen?",
                                              f"„{f.name}“ wird gelöscht."):
            return
        try:
            ts.delete_fee(f.id)
        except Exception as exc:
            from bowtally.ui import show_error
            show_error(self, exc)
            return
        from bowtally.ui.components.toast import Toast
        Toast.show(self, f"Startgebühr „{f.name}“ gelöscht", Toast.SUCCESS)
        self.refresh()
        context.notify()

    def load_templates(self):
        if self.tournament is None:
            return
        if self._fees and not ConfirmDialog.ask(
                self, "Vorlagen laden?", "Es sind bereits Startgebühren vorhanden. Die Vorlagen "
                "werden zusätzlich angelegt.", "Vorlagen laden", destructive=False):
            return
        n = ts.load_fee_templates(self.tournament.id)
        from bowtally.ui.components.toast import Toast
        Toast.show(self, f"{n} Vorlagen übernommen", Toast.SUCCESS)
        self.refresh()
        context.notify()