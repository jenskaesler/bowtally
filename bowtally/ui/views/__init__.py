# -*- coding: utf-8 -*-
"""Base class for list pages: context header with search, data table with empty state,
action bar for the selection and an optional side drawer for create/edit."""
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QHBoxLayout, QMenu, QVBoxLayout, QWidget

from bowtally.ui import theme
from bowtally.ui.components.action_bar import ActionBar
from bowtally.ui.components.data_table import DataTable
from bowtally.ui.components.drawer import SideDrawer
from bowtally.ui.components.empty_state import EmptyState
from bowtally.ui.components.form_field import Form
from bowtally.ui.components.page_header import PageHeader
from bowtally.ui.components.search_bar import SearchBar
from bowtally.ui.context import context

_CONTEXT_ICONS = {
    "Als Standard setzen": "check",
    "Fällige Beiträge erzeugen": "euro",
    "Importieren": "inbox",
    "Bearbeiten": "edit",
    "Klasse ändern": "edit",
    "Kopieren": "copy",
    "Löschen": "trash",
    "Entfernen": "trash",
    "Öffnen": "arrow-right",
    "Turnier öffnen": "arrow-right",
    "Wieder aktivieren": "check-circle",
    "Aktivieren": "check-circle",
    "Deaktivieren": "eye-off",
    "Als inaktiv markieren": "eye-off",
    "Turnierregeln exportieren": "file",
    "Exportieren": "file",
    "Helferliste drucken": "file",
    "Aus Mitgliederkartei": "users",
    "Neuer Helfer": "plus",
    "Neuer Preis": "plus",
    "ICS importieren": "download",
    "ICS exportieren": "upload",
    "Bestätigung per E-Mail senden": "mail",
    "Als bestätigt markieren": "check-circle",
    "Bestätigung zurücksetzen": "x-circle",
    "Anmeldung bestätigen": "check-circle",
    "Zahlung als eingegangen markieren": "money",
    "Zahlung als ausstehend markieren": "clock",
    "Einchecken": "check",
    "Einchecken rückgängig": "x-circle",
    "Als DNS markieren (nicht gestartet)": "alert",
    "Als zurückgezogen markieren": "x",
    'Auf „Gemeldet" zurücksetzen': "clock",
    "Gebühr zuweisen": "money",
    "Gruppe ändern": "users",
    "Datenauskunft per E-Mail senden": "mail",
    "Anmeldebestätigung per E-Mail senden": "mail",
    "Zahlungserinnerung per E-Mail senden": "mail",
    "Startunterlagen per E-Mail senden": "mail",
    "Anmeldebestätigung per WhatsApp senden": "chat",
    "Zahlungserinnerung per WhatsApp senden": "chat",
    "Startunterlagen per WhatsApp senden": "chat",
    "Bestätigung per WhatsApp senden": "chat",
    "Datenauskunft per WhatsApp senden": "chat",
}

# new = blue (theme primary), edit = yellow, delete = red (theme accent); other icons keep the default color
_ICON_COLORS = {"plus": lambda t: t["primary"], "edit": lambda t: "#E0A800",
                "trash": lambda t: t["accent"]}


def menu(parent, entries) -> QMenu:
    """entries: (text, callback, enabled) or None for a separator.

    Icon comes from the _CONTEXT_ICONS mapping by menu text. Destructive entries
    (Löschen/Entfernen) are moved to the end of the menu.
    """
    m = QMenu(parent)
    destructive = []
    rest = []
    for e in entries:
        if e is None:
            rest.append(e)
            continue
        text = e[0]
        (destructive if text.split(" …")[0] in ("Löschen", "Entfernen") else rest).append(e)
    ordered = rest + ([None] + destructive if destructive else [])
    for i, e in enumerate(ordered):
        if e is None:
            if m.actions() and not m.actions()[-1].isSeparator() and i < len(ordered) - 1:
                m.addSeparator()
            continue
        text, callback, enabled = (list(e) + [True])[:3]
        act = QAction(text, m)
        act.setEnabled(enabled)
        icon_name = _CONTEXT_ICONS.get(text.split(" …")[0])
        if icon_name:
            color = _ICON_COLORS.get(icon_name)
            act.setIcon(theme.icon(icon_name, color and color(theme.current())))
        act.triggered.connect(callback)
        m.addAction(act)
    return m


BAR_BOTTOM_MARGIN = 16      # control bar -> list: with layout spacing 10 the 26 px under a ListView header
TABS_BAR_MARGIN = 6         # control bar -> filter tabs: a tab brings about 10 px of its own padding


def table_key(title: str) -> str:
    """QSettings key of a table's column setup, e.g. "Wertungszettel-Vorlagen" ->
    "wertungszettel_vorlagen"."""
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        title = title.lower().replace(a, b)
    return "".join(ch if ch.isalnum() else "_" for ch in title).strip("_")


class ListView(QWidget):
    def __init__(self, title: str, headers: list, empty: EmptyState,
                 form: Form | None = None, search_placeholder: str = "",
                 multi_select: bool = True, sortable: bool = True, reorderable: bool = False,
                 parent=None, table_key_: str | None = None):
        """headers: labels or Column objects (see DataTable); every list view gets
        configurable columns, stored under `table_key_` (default: derived from the title)."""
        super().__init__(parent)
        self.header = PageHeader(title)
        self.search = SearchBar(search_placeholder)
        self.search.searchChanged.connect(lambda term: self.table.apply_filter(term))
        self.header.add(self.search)
        self.table = DataTable(headers, empty, multi_select, sortable, reorderable,
                               table_key=table_key_ or table_key(title))
        self.table.selectionChanged.connect(self.on_selection)
        self.table.contextMenuRequested.connect(self._context_menu)
        self.action_bar = ActionBar()
        self.drawer = SideDrawer(form) if form is not None else None
        if self.drawer is not None:
            self.drawer.saveRequested.connect(self.save_form)

        main = QVBoxLayout()
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(10)
        main.addWidget(self.header)
        main.addWidget(self.table, 1)
        main.addWidget(self.action_bar)
        self.main_layout = main
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)
        lay.addLayout(main, 1)
        if self.drawer is not None:
            lay.addWidget(self.drawer)

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh()

    # ------------------------------------------------------------ to override
    def refresh(self) -> None:
        raise NotImplementedError

    def on_selection(self, ids: list) -> None:
        self.action_bar.set_actions("", [])

    def context_entries(self, row_id) -> list:
        return []

    def new_item(self) -> None:
        pass

    def save_form(self) -> None:
        pass

    # ------------------------------------------------------------ shared behavior
    @property
    def tournament_closed(self) -> bool:
        t = context.tournament()
        return bool(t and t.phase == "closed")

    def _context_menu(self, row_id, pos):
        entries = self.context_entries(row_id)
        if entries:
            menu(self, entries).exec(pos)

    def selection_info(self, n: int, singular: str, plural: str) -> str:
        return f"1 {singular} ausgewählt" if n == 1 else f"{n} {plural} ausgewählt"

    # global shortcuts (dispatched by the main window)
    def shortcut_new(self):
        self.new_item()

    def shortcut_find(self):
        self.search.setFocus()
        self.search.selectAll()

    def shortcut_save(self):
        if self.drawer is not None and self.drawer.is_open():
            self.save_form()

    def close_drawer(self) -> bool:
        return self.drawer is None or self.drawer.request_close()
