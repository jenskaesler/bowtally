# -*- coding: utf-8 -*-
"""Turnierkalender: Monat-, Wochen- und Tagesansicht mit Badge-Navigation und Hover-Vorschau.
BUG-01 fix: Tageszellen erhalten eindeutige Rasterpositionen (Wochenzeile × Wochentag).
BUG-02 fix: openTournament-Signal war bereits verdrahtet; Klick auf Badges funktioniert jetzt
            korrekt, da keine Zellen mehr überlagert werden.
CHG-09: Ansichtsmodi Monat / Woche / Tag mit Navigationsleiste.
CHG-10: Hover-Vorschaukarte mit 400 ms Verzögerung und Fade-out.
"""
import calendar
import re
from datetime import date, datetime, timedelta

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QFrame, QGraphicsDropShadowEffect, QGridLayout, QHBoxLayout,
    QLabel, QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from bowtally.services import calendar_service as cal
from bowtally.services import settings_service as ss
from bowtally.services import tournament_service as ts
from bowtally.ui import button, show_error
from bowtally.ui import theme
from bowtally.ui.components.status_chip import PHASE_KINDS

_MODE_KEY = "calendar_view_mode"
_MONTH_NAMES = ["Januar", "Februar", "März", "April", "Mai", "Juni",
                "Juli", "August", "September", "Oktober", "November", "Dezember"]
_DAY_ABBR = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
_KIND_TOKEN = {
    "muted": "text2", "neutral": "text2", "primary": "primary",
    "success": "success", "warning": "warning", "danger": "accent",
}
_MAX_BADGES = 3  # max badges shown per day cell before "+N weitere"


def _phase_color(phase: str) -> str:
    return _KIND_TOKEN.get(PHASE_KINDS.get(phase, "neutral"), "text2")


# ---------------------------------------------------------------------------
# Badge widget
# ---------------------------------------------------------------------------

class _Badge(QPushButton):
    """Compact coloured strip for one tournament inside a day cell."""
    hovered = Signal(object, object)   # tournament obj, global QPoint
    unhovered = Signal()

    def __init__(self, tournament, parent=None):
        super().__init__(parent)
        self.t = tournament
        self.setText(tournament.name)
        self.setObjectName("tournamentBadge")
        self._apply_color()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMaximumHeight(20)
        f = self.font()
        f.setPointSize(max(7, f.pointSize() - 2))
        self.setFont(f)

    def _apply_color(self):
        t = theme.current()
        tok = _phase_color(self.t.phase)
        c = t.get(tok, t["text"])
        s = t.get(tok + "_soft", t["surface"])
        self.setStyleSheet(
            f"QPushButton#tournamentBadge{{background:{s};color:{c};"
            f"border:1px solid {c};border-radius:3px;padding:1px 4px;text-align:left;}}"
            f"QPushButton#tournamentBadge:hover{{background:{c};color:{t['bg']};}}"
        )

    def enterEvent(self, e):
        super().enterEvent(e)
        self.hovered.emit(self.t, self.mapToGlobal(self.rect().center()))

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self.unhovered.emit()


# ---------------------------------------------------------------------------
# Hover card
# ---------------------------------------------------------------------------

class _HoverCard(QFrame):
    """Floating detail card shown on badge hover (child of CalendarView)."""
    openRequested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tid = None
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(self.hide)

        self.setObjectName("hoverCard")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFixedWidth(280)
        self.setAutoFillBackground(True)
        self.setStyleSheet("QFrame#hoverCard{background:palette(base);border:1px solid palette(mid);border-radius:8px;}")

        eff = QGraphicsDropShadowEffect(self)
        eff.setBlurRadius(12)
        eff.setOffset(0, 4)
        eff.setColor(QColor(0, 0, 0, 38))
        self.setGraphicsEffect(eff)

        self._phase_lbl = QLabel(objectName="pageSubtitle")
        self._name_lbl = QLabel()
        f = self._name_lbl.font()
        f.setBold(True)
        self._name_lbl.setFont(f)
        self._name_lbl.setWordWrap(True)
        sep = QFrame(frameShape=QFrame.Shape.HLine)
        self._detail_lbl = QLabel(objectName="pageSubtitle")
        self._detail_lbl.setWordWrap(True)
        self._open_btn = button("Turnier öffnen →", self._do_open, "primary")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(4)
        for w in (self._phase_lbl, self._name_lbl, sep, self._detail_lbl, self._open_btn):
            lay.addWidget(w)

        self.hide()

    def _do_open(self):
        if self._tid:
            self.openRequested.emit(self._tid)
        self.hide()

    def show_for(self, t, global_pos):
        """Position and show the card. Must be called on a child of CalendarView."""
        self._tid = t.id
        self._phase_lbl.setText(ts.PHASE_LABELS.get(t.phase, t.phase))
        self._name_lbl.setText(t.name)
        lines = [f"Datum: {t.date:%d.%m.%Y}"]
        if getattr(t, "location", None):
            lines.append(f"Ort: {t.location}")
        n_parts = sum(1 for p in t.participants
                      if p.registration_status not in ("withdrawn", "waitlisted"))
        lines.append(f"Teilnehmer: {n_parts}")
        self._detail_lbl.setText("\n".join(lines))
        self.adjustSize()

        # Convert global → parent-local coords, clip to parent bounds
        parent = self.parentWidget()
        if parent:
            lp = parent.mapFromGlobal(global_pos)
            x = lp.x() + 12
            y = lp.y() - self.height() // 2
            x = max(4, min(x, parent.width() - self.width() - 4))
            y = max(4, min(y, parent.height() - self.height() - 4))
            self.move(x, y)

        self.show()
        self.raise_()
        self._hide_timer.stop()

    def schedule_hide(self):
        self._hide_timer.start(150)

    def cancel_hide(self):
        self._hide_timer.stop()

    def enterEvent(self, e):
        super().enterEvent(e)
        self.cancel_hide()

    def leaveEvent(self, e):
        super().leaveEvent(e)
        self.schedule_hide()


# ---------------------------------------------------------------------------
# Day cell
# ---------------------------------------------------------------------------

def _new_tournament_menu(parent, d: date, emit, extra: list | None = None) -> None:
    """Right-click menu of a calendar day: create a tournament on that date."""
    from PySide6.QtGui import QCursor
    from bowtally.ui.views import menu
    menu(parent, [(f"Neues Turnier am {d:%d.%m.%Y}", lambda: emit(d), True), *(extra or [])]
         ).exec(QCursor.pos())


def _off_day(d: date, holidays: dict) -> str:
    """"holiday" | "weekend" | "" -> QSS property of the cell / mini-month day."""
    return "holiday" if d in holidays else "weekend" if d.weekday() >= 5 else ""


class _EventBadge(QLabel):
    """Imported date (ICS): neutral strip, not clickable; the tooltip shows the details."""

    def __init__(self, event, parent=None):
        super().__init__(event.title, parent, objectName="eventBadge")
        t = theme.current()
        self.setStyleSheet(f"QLabel#eventBadge{{background:{t['bg']};color:{t['text2']};"
                           f"border:1px dashed {t['border']};border-radius:3px;padding:1px 4px;}}")
        self.setMaximumHeight(20)
        f = self.font()
        f.setPointSize(max(7, f.pointSize() - 2))
        self.setFont(f)
        span = (f"{event.date:%d.%m.} – {event.end_date:%d.%m.%Y}" if event.end_date
                else f"{event.date:%d.%m.%Y}")
        self.setToolTip("\n".join(filter(None, [event.title, span, event.location,
                                                "Importierter Termin (Rechtsklick: löschen)"])))


class _DayCell(QFrame):
    tournamentClicked = Signal(int)
    newRequested = Signal(object)        # date
    eventDeleted = Signal()
    badgeHovered = Signal(object, object)
    badgeUnhovered = Signal()

    def __init__(self, d: date, tournaments: list, is_other_month: bool = False, parent=None,
                 events: list | None = None, holiday: str | None = None):
        super().__init__(parent)
        self.setObjectName("dayCell")
        self.setMinimumHeight(80)
        self._date = d
        self._events = events or []
        if holiday or d.weekday() >= 5:
            self.setProperty("offday", "holiday" if holiday else "weekend")
        self.setToolTip((f"{holiday}\n" if holiday else "")
                        + "Doppelklick oder Rechtsklick: neues Turnier an diesem Tag anlegen")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(3, 2, 3, 2)
        lay.setSpacing(1)

        head = QHBoxLayout()
        head.setContentsMargins(0, 0, 0, 0)
        if holiday:
            name = QLabel(holiday, objectName="holidayName")
            name.setToolTip(holiday)
            head.addWidget(name, 1)
        else:
            head.addStretch(1)
        num = QLabel(str(d.day))
        num.setObjectName("dayNumber")
        if is_other_month:
            num.setProperty("otherMonth", True)
        elif d == date.today():
            num.setProperty("today", True)
        head.addWidget(num, 0, Qt.AlignmentFlag.AlignRight)
        lay.addLayout(head)

        for t in tournaments[:_MAX_BADGES]:
            badge = _Badge(t)
            badge.clicked.connect(lambda _=False, tid=t.id: self.tournamentClicked.emit(tid))
            badge.hovered.connect(self.badgeHovered)
            badge.unhovered.connect(self.badgeUnhovered)
            lay.addWidget(badge)

        if len(tournaments) > _MAX_BADGES:
            more = QLabel(f"+{len(tournaments) - _MAX_BADGES} weitere",
                          objectName="pageSubtitle")
            lay.addWidget(more)
        for ev in self._events[:max(0, _MAX_BADGES - len(tournaments))]:
            lay.addWidget(_EventBadge(ev))

        lay.addStretch()

    def mouseDoubleClickEvent(self, e):
        self.newRequested.emit(self._date)

    def contextMenuEvent(self, e):
        extra = [(f"Termin „{ev.title}“ löschen", lambda ev=ev: self._delete_event(ev), True)
                 for ev in self._events]
        _new_tournament_menu(self, self._date, self.newRequested.emit, extra)

    def _delete_event(self, ev):
        from bowtally.ui.components.confirm_dialog import ConfirmDialog
        if ConfirmDialog.ask(self, "Termin löschen?", f"„{ev.title}“ wird aus dem Kalender "
                             "entfernt (ein erneuter ICS-Import legt ihn wieder an).", "Löschen",
                             destructive=True):
            cal.delete_event(ev.id)
            self.eventDeleted.emit()


# ---------------------------------------------------------------------------
# Year view helpers
# ---------------------------------------------------------------------------

class _MiniMonth(QFrame):
    monthClicked = Signal(int, int)
    dayClicked = Signal(object)
    newRequested = Signal(object)           # date
    badgeHovered = Signal(object, object)   # tournament, global QPoint
    badgeUnhovered = Signal()

    def __init__(self, year: int, month: int, by_date: dict, parent=None,
                 events: dict | None = None, holidays: dict | None = None):
        super().__init__(parent, objectName="miniMonth")
        events, holidays = events or {}, holidays or {}
        # a click on a tournament day waits for a possible double click (new tournament)
        self._click = QTimer(self, singleShot=True, interval=QApplication.doubleClickInterval())
        self._click.timeout.connect(lambda: self.dayClicked.emit(self._clicked))
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(2)

        hdr = QPushButton(_MONTH_NAMES[month - 1])
        hdr.setFlat(True)
        f = hdr.font(); f.setBold(True); hdr.setFont(f)
        hdr.clicked.connect(lambda: self.monthClicked.emit(year, month))
        lay.addWidget(hdr)

        grid_w = QWidget()
        grid = QGridLayout(grid_w)
        grid.setSpacing(1)
        grid.setContentsMargins(0, 0, 0, 0)

        for col, name in enumerate(_DAY_ABBR):
            lbl = QLabel(name[0])
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            f2 = lbl.font(); f2.setPointSize(max(6, f2.pointSize() - 2)); lbl.setFont(f2)
            grid.addWidget(lbl, 0, col)

        first_wd = date(year, month, 1).weekday()
        _, num_days = calendar.monthrange(year, month)
        t_col = theme.current()

        today = date.today()
        num_rows = (first_wd + num_days - 1) // 7 + 1
        for day in range(1, num_days + 1):
            slot = first_wd + day - 1
            d = date(year, month, day)
            lbl = QLabel(str(day))
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.contextMenuEvent = lambda _e, d2=d, w=lbl: _new_tournament_menu(
                w, d2, self.newRequested.emit)
            lbl.mouseDoubleClickEvent = lambda _e, d2=d: self._new_on(d2)
            tournaments = by_date.get(d, [])
            if tournaments:
                tok = _phase_color(tournaments[0].phase)
                color = t_col.get(tok, t_col["primary"])
                lbl.setStyleSheet(
                    f"background:{color};color:{t_col['bg']};border-radius:4px;")
                lbl.setCursor(Qt.CursorShape.PointingHandCursor)
                lbl.mousePressEvent = lambda _e, d2=d: self._day_pressed(d2)
                t0 = tournaments[0]
                lbl.enterEvent = lambda _e, t=t0, w=lbl: self.badgeHovered.emit(
                    t, w.mapToGlobal(w.rect().center()))
                lbl.leaveEvent = lambda _e: self.badgeUnhovered.emit()
            elif d == today:
                lbl.setStyleSheet(
                    f"background:{t_col['primary']};color:{t_col['on_primary']};"
                    f"border-radius:4px;font-weight:bold;")
            elif d in events:
                lbl.setStyleSheet(f"border:1px dashed {t_col['border']};border-radius:4px;")
                lbl.setToolTip("\n".join(ev.title for ev in events[d]))
                lbl.setCursor(Qt.CursorShape.PointingHandCursor)
                lbl.mousePressEvent = lambda _e, d2=d: self._day_pressed(d2)
            elif _off_day(d, holidays):
                lbl.setStyleSheet(f"background:{t_col['warning_soft' if d in holidays else 'bg']};"
                                  f"color:{t_col['text2']};border-radius:4px;")
            if d in holidays and d not in by_date:
                lbl.setToolTip(holidays[d])
            grid.addWidget(lbl, slot // 7 + 1, slot % 7)

        for c in range(7):
            grid.setColumnStretch(c, 1)
        for r in range(1, num_rows + 1):
            grid.setRowStretch(r, 1)
        lay.addWidget(grid_w, 1)

    def _day_pressed(self, d: date):
        if not self._click.isActive():      # the second press of a double click changes nothing
            self._clicked = d
            self._click.start()

    def _new_on(self, d: date):
        self._click.stop()
        self.newRequested.emit(d)


class _YearView(QWidget):
    monthClicked = Signal(int, int)
    dayClicked = Signal(object)
    newRequested = Signal(object)
    badgeHovered = Signal(object, object)
    badgeUnhovered = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._grid = QGridLayout(self)
        self._grid.setSpacing(8)

    def set_year(self, year: int, by_date: dict, events: dict | None = None,
                 holidays: dict | None = None):
        while self._grid.count():
            item = self._grid.takeAt(0)
            if w := item.widget():
                w.deleteLater()
        for i in range(12):
            row, col = divmod(i, 4)
            mm = _MiniMonth(year, i + 1, by_date, events=events, holidays=holidays)
            mm.monthClicked.connect(self.monthClicked)
            mm.dayClicked.connect(self.dayClicked)
            mm.newRequested.connect(self.newRequested)
            mm.badgeHovered.connect(self.badgeHovered)
            mm.badgeUnhovered.connect(self.badgeUnhovered)
            self._grid.addWidget(mm, row, col)
        for c in range(4):
            self._grid.setColumnStretch(c, 1)
        for r in range(3):
            self._grid.setRowStretch(r, 1)


# ---------------------------------------------------------------------------
# Main calendar view
# ---------------------------------------------------------------------------

class CalendarView(QWidget):
    openTournament = Signal(int)
    newTournament = Signal(object)       # preset date

    def __init__(self, parent=None):
        super().__init__(parent)
        self._tournaments: list = []
        self._by_date: dict = {}
        self._events: dict = {}            # date -> [CalendarEvent]
        self._holiday_cache: dict = {}     # year -> {date: name}
        self._anchor = date.today()
        self._mode = ss.get(_MODE_KEY, "month") or "month"

        # hover-card is a direct child so it floats over the scroll area
        self._hover_card = _HoverCard(self)
        self._hover_card.openRequested.connect(self._on_badge_click)
        self._hover_timer = QTimer(self)
        self._hover_timer.setSingleShot(True)
        self._hover_timer.timeout.connect(self._do_show_hover)
        self._pending_hover = None   # (tournament, global_pos)

        # --- nav bar -------------------------------------------------------
        self._btn_back = button("◀", self._go_back, tooltip="Zurück")
        self._btn_today = button("Heute", self._go_today, tooltip="Zum aktuellen Datum")
        self._btn_fwd = button("▶", self._go_forward, tooltip="Vor")
        self._title_lbl = QLabel()
        f = self._title_lbl.font()
        f.setBold(True)
        f.setPointSize(f.pointSize() + 1)
        self._title_lbl.setFont(f)

        self._btn_year = QPushButton("Jahr")
        self._btn_month = QPushButton("Monat")
        self._btn_week = QPushButton("Woche")
        self._btn_day = QPushButton("Tag")
        self._mode_grp = QButtonGroup(self)
        for i, (name, btn_w) in enumerate([("year", self._btn_year),
                                            ("month", self._btn_month),
                                            ("week", self._btn_week),
                                            ("day", self._btn_day)]):
            btn_w.setCheckable(True)
            btn_w.setObjectName("calModeBtn")
            self._mode_grp.addButton(btn_w, i)
        {"year": self._btn_year, "month": self._btn_month, "week": self._btn_week,
         "day": self._btn_day}.get(self._mode, self._btn_month).setChecked(True)
        self._mode_grp.idClicked.connect(self._on_mode_id)

        mode_bar = QHBoxLayout()
        mode_bar.setSpacing(0)
        mode_bar.setContentsMargins(0, 0, 0, 0)
        for btn_w in (self._btn_year, self._btn_month, self._btn_week, self._btn_day):
            mode_bar.addWidget(btn_w)

        nav = QHBoxLayout()
        nav.addWidget(self._btn_back)
        nav.addWidget(self._btn_today)
        nav.addWidget(self._btn_fwd)
        nav.addSpacing(12)
        nav.addWidget(self._title_lbl, 1)
        nav.addLayout(mode_bar)
        nav.addSpacing(8)
        nav.addWidget(button("ICS importieren", self._import_ics,
                             tooltip="Termine aus einer Kalender-Datei (.ics) übernehmen; "
                                     "sie erscheinen neben den Turnieren"))
        nav.addWidget(button("ICS exportieren", self._export_ics,
                             tooltip="Alle Turniere als Kalender-Datei exportieren"))

        # --- scroll area ---------------------------------------------------
        self._content = QWidget()
        self._content_lay = QVBoxLayout(self._content)
        self._content_lay.setContentsMargins(0, 4, 0, 4)
        self._content_lay.setSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self._content)

        main = QVBoxLayout(self)
        main.setContentsMargins(12, 8, 12, 8)
        main.setSpacing(8)
        main.addLayout(nav)
        main.addWidget(scroll, 1)

    # ── lifecycle ───────────────────────────────────────────────────────────

    def showEvent(self, e):
        super().showEvent(e)
        self.refresh()

    def refresh(self):
        self._tournaments = ts.list_tournaments()
        self._by_date = {}
        for t in self._tournaments:
            self._by_date.setdefault(t.date, []).append(t)
        self._events = cal.events_by_date(cal.list_events())
        self._holiday_cache = {}
        self._rebuild()

    def _holidays(self, *years: int) -> dict:
        out = {}
        for year in years:
            if year not in self._holiday_cache:
                self._holiday_cache[year] = cal.holidays(year)
            out.update(self._holiday_cache[year])
        return out

    def _cell(self, d: date, is_other_month: bool = False) -> "_DayCell":
        return _DayCell(d, self._by_date.get(d, []), is_other_month, events=self._events.get(d),
                        holiday=self._holidays(d.year).get(d))

    # ── navigation ──────────────────────────────────────────────────────────

    def _go_back(self):
        self._anchor = self._step(-1)
        self._rebuild()

    def _go_forward(self):
        self._anchor = self._step(1)
        self._rebuild()

    def _go_today(self):
        self._anchor = date.today()
        self._rebuild()

    def _step(self, n: int) -> date:
        a = self._anchor
        if self._mode == "year":
            return date(a.year + n, a.month, a.day)
        if self._mode == "month":
            m = a.month + n
            y = a.year + (m - 1) // 12
            m = (m - 1) % 12 + 1
            last = calendar.monthrange(y, m)[1]
            return date(y, m, min(a.day, last))
        if self._mode == "week":
            return a + timedelta(weeks=n)
        return a + timedelta(days=n)

    def _on_mode_id(self, idx: int):
        self._mode = ["year", "month", "week", "day"][idx]
        try:
            ss.set_value(_MODE_KEY, self._mode)
        except Exception:
            pass
        self._rebuild()

    # ── rebuild ─────────────────────────────────────────────────────────────

    def _rebuild(self):
        self._hover_card.hide()
        while self._content_lay.count():
            item = self._content_lay.takeAt(0)
            if w := item.widget():
                w.deleteLater()
        if self._mode == "year":
            self._build_year()
        elif self._mode == "month":
            self._build_month()
        elif self._mode == "week":
            self._build_week()
        else:
            self._build_day()
        self._hover_card.raise_()

    def _build_year(self):
        year = self._anchor.year
        self._title_lbl.setText(str(year))
        view = _YearView()
        view.set_year(year, self._by_date, self._events, self._holidays(year))
        view.monthClicked.connect(self._on_year_month_click)
        view.dayClicked.connect(self._on_year_day_click)
        view.newRequested.connect(self.newTournament)
        view.badgeHovered.connect(self._on_badge_hover)
        view.badgeUnhovered.connect(self._on_badge_unhover)
        self._content_lay.addWidget(view, 1)

    def _on_year_month_click(self, year: int, month: int):
        self._anchor = date(year, month, 1)
        self._mode = "month"
        self._btn_month.setChecked(True)
        try:
            ss.set_value(_MODE_KEY, "month")
        except Exception:
            pass
        self._rebuild()

    def _on_year_day_click(self, d: date):
        self._anchor = d
        self._mode = "day"
        self._btn_day.setChecked(True)
        try:
            ss.set_value(_MODE_KEY, "day")
        except Exception:
            pass
        self._rebuild()

    def _build_month(self):
        a = self._anchor
        self._title_lbl.setText(f"{_MONTH_NAMES[a.month - 1]} {a.year}")
        count = sum(1 for t in self._tournaments if t.date.year == a.year and t.date.month == a.month)
        if count:
            self._title_lbl.setText(
                f"{_MONTH_NAMES[a.month - 1]} {a.year}  ·  {count} Turnier{'e' if count != 1 else ''}")
        self._content_lay.addWidget(self._month_panel(a.year, a.month), 1)

    def _build_week(self):
        a = self._anchor
        monday = a - timedelta(days=a.weekday())
        sunday = monday + timedelta(6)
        self._title_lbl.setText(
            f"KW {monday.isocalendar()[1]}  ·  {monday:%d.%m.} – {sunday:%d.%m.%Y}")
        panel = QWidget()
        grid = QGridLayout(panel)
        grid.setSpacing(4)
        for col, name in enumerate(_DAY_ABBR):
            lbl = QLabel(name)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setObjectName("calDayHeader")
            f = lbl.font()
            f.setBold(True)
            lbl.setFont(f)
            grid.addWidget(lbl, 0, col)
        for col in range(7):
            d = monday + timedelta(days=col)
            cell = self._cell(d)
            self._connect_cell(cell)
            grid.addWidget(cell, 1, col)
            grid.setColumnStretch(col, 1)
        grid.setRowStretch(1, 1)
        self._content_lay.addWidget(panel, 1)

    def _build_day(self):
        d = self._anchor
        self._title_lbl.setText(
            f"{_DAY_ABBR[d.weekday()]}, {d.day}. {_MONTH_NAMES[d.month - 1]} {d.year}")
        t_list = self._by_date.get(d, [])
        holiday = self._holidays(d.year).get(d)
        if holiday:
            self._title_lbl.setText(self._title_lbl.text() + f"  ·  {holiday}")
        bar = QWidget()          # a widget, so _rebuild removes it again
        row = QHBoxLayout(bar)
        row.setContentsMargins(0, 0, 0, 0)
        row.addStretch()
        row.addWidget(button("Neues Turnier", lambda: self.newTournament.emit(d),
                             "primary", "Turnier-Assistent mit diesem Datum öffnen"))
        self._content_lay.addWidget(bar)
        events = self._events.get(d, [])
        if not t_list and not events:
            from bowtally.ui.components.empty_state import EmptyState
            self._content_lay.addWidget(
                EmptyState("calendar", "Kein Turnier", "Kein Turnier an diesem Tag."))
        else:
            for t in t_list:
                self._content_lay.addWidget(self._day_card(t))
            for ev in events:
                card = QFrame(objectName="dayCell")
                lay = QVBoxLayout(card)
                lay.setContentsMargins(12, 8, 12, 8)
                lay.addWidget(QLabel(ev.title))
                lay.addWidget(QLabel(" · ".join(filter(None, [
                    "Importierter Termin", ev.location,
                    f"bis {ev.end_date:%d.%m.%Y}" if ev.end_date else ""])), objectName="pageSubtitle"))
                self._content_lay.addWidget(card)
        self._content_lay.addStretch()

    def _month_panel(self, year: int, month: int) -> QWidget:
        """Proper week-based grid: each day gets a unique (week_row, weekday) position."""
        panel = QWidget()
        grid = QGridLayout(panel)
        grid.setSpacing(2)
        for col, name in enumerate(_DAY_ABBR):
            lbl = QLabel(name)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setObjectName("calDayHeader")
            f = lbl.font()
            f.setBold(True)
            lbl.setFont(f)
            grid.addWidget(lbl, 0, col)
        first_wd = date(year, month, 1).weekday()   # 0 = Mon
        _, num_days = calendar.monthrange(year, month)
        for day in range(1, num_days + 1):
            slot = first_wd + day - 1
            row = slot // 7 + 1       # unique row per week
            col = slot % 7            # column = weekday
            d = date(year, month, day)
            cell = self._cell(d)
            self._connect_cell(cell)
            grid.addWidget(cell, row, col)
        for c in range(7):
            grid.setColumnStretch(c, 1)
        max_row = (first_wd + num_days - 1) // 7 + 1
        for r in range(1, max_row + 1):
            grid.setRowStretch(r, 1)
        return panel

    def _day_card(self, t) -> QFrame:
        """Full-width card for day-view (one per tournament)."""
        card = QFrame(objectName="dayCell")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(12, 8, 12, 8)
        name = QLabel(t.name)
        f = name.font()
        f.setBold(True)
        name.setFont(f)
        lay.addWidget(name)
        if getattr(t, "location", None):
            lay.addWidget(QLabel(t.location, objectName="pageSubtitle"))
        badge = _Badge(t)
        badge.clicked.connect(lambda _=False, tid=t.id: self._on_badge_click(tid))
        badge.hovered.connect(self._on_badge_hover)
        badge.unhovered.connect(self._on_badge_unhover)
        lay.addWidget(badge)
        return card

    def _connect_cell(self, cell: _DayCell):
        cell.tournamentClicked.connect(self._on_badge_click)
        cell.newRequested.connect(self.newTournament)
        cell.eventDeleted.connect(self.refresh)
        cell.badgeHovered.connect(self._on_badge_hover)
        cell.badgeUnhovered.connect(self._on_badge_unhover)

    # ── hover card ──────────────────────────────────────────────────────────

    def _on_badge_hover(self, t, pos):
        self._pending_hover = (t, pos)
        self._hover_card.cancel_hide()
        self._hover_timer.start(400)

    def _on_badge_unhover(self):
        self._hover_timer.stop()
        self._hover_card.schedule_hide()

    def _do_show_hover(self):
        if self._pending_hover:
            t, pos = self._pending_hover
            self._hover_card.show_for(t, pos)

    def _on_badge_click(self, tid: int):
        self._hover_card.hide()
        self._hover_timer.stop()
        self.openTournament.emit(tid)

    # ── ICS import / export ─────────────────────────────────────────────────

    def _import_ics(self):
        from PySide6.QtWidgets import QFileDialog
        from bowtally.ui.components.toast import Toast
        path, _ = QFileDialog.getOpenFileName(self, "Kalender-Datei importieren", "",
                                              "Kalender (*.ics);;Alle Dateien (*)")
        if not path:
            return
        try:
            result = cal.import_ics(path)
        except Exception as exc:
            show_error(self, exc, "Import fehlgeschlagen")
            return
        Toast.show(self, f"{result['created']} Termine neu, {result['updated']} aktualisiert",
                   Toast.SUCCESS)
        self.refresh()

    def _export_ics(self):
        from bowtally import config
        from bowtally.ui.components.toast import Toast
        from bowtally.ui.dialogs.export_helper import open_path
        lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//BowTally//BowTally//DE",
                 "CALSCALE:GREGORIAN", "METHOD:PUBLISH"]
        for t in self._tournaments:
            dtstart = t.date.strftime("%Y%m%d")
            dtend = (t.date + timedelta(1)).strftime("%Y%m%d")
            label = ts.PHASE_LABELS.get(t.phase, t.phase)
            lines += ["BEGIN:VEVENT",
                      f"UID:bowtally-{t.id}@bowtally",
                      f"DTSTART;VALUE=DATE:{dtstart}",
                      f"DTEND;VALUE=DATE:{dtend}",
                      f"SUMMARY:{_ics_esc(t.name)}",
                      f"DESCRIPTION:{_ics_esc(label + (' | ' + t.location if t.location else ''))}",
                      f"LOCATION:{_ics_esc(t.location or '')}",
                      "END:VEVENT"]
        lines.append("END:VCALENDAR")
        path = config.export_dir() / f"BowTally_Turniere_{datetime.now():%Y%m%d_%H%M%S}.ics"
        path.write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")
        Toast.show(self, "ICS-Datei erstellt", Toast.SUCCESS,
                   ("Öffnen", lambda: open_path(self, path)))


def _ics_esc(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))
