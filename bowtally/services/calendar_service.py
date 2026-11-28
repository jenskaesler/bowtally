# -*- coding: utf-8 -*-
"""Kalender: Feiertage (berechnet, je Bundesland) und importierte ICS-Termine."""
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import select

from bowtally.database.engine import session_scope
from bowtally.database.models import CalendarEvent
from bowtally.services import ValidationError
from bowtally.services import settings_service as ss

KEY_STATE = "calendar_state"
HOLIDAYS_UNTIL = 2035


# ---------------------------------------------------------------- holidays
def easter(year: int) -> date:
    """Gregorian Easter Sunday (Anonymous Gregorian algorithm)."""
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month = (h + m - 7 * n + 114) // 31
    day = (h + m - 7 * n + 114) % 31 + 1
    return date(year, month, day)


def holidays(year: int, state: str | None = None) -> dict[date, str]:
    """Public holidays of one year: nationwide plus those of the state (abbreviation, e.g. "BY").
    Local exceptions (Augsburg, Catholic communities) are left out."""
    if year > HOLIDAYS_UNTIL:
        return {}
    state = (state if state is not None else ss.get(KEY_STATE, "")) or ""
    e = easter(year)
    days = {
        date(year, 1, 1): "Neujahr", e - timedelta(2): "Karfreitag", e + timedelta(1): "Ostermontag",
        date(year, 5, 1): "Tag der Arbeit", e + timedelta(39): "Christi Himmelfahrt",
        e + timedelta(50): "Pfingstmontag", date(year, 10, 3): "Tag der Deutschen Einheit",
        date(year, 12, 25): "1. Weihnachtstag", date(year, 12, 26): "2. Weihnachtstag",
    }
    regional = [
        (("BW", "BY", "ST"), date(year, 1, 6), "Heilige Drei Könige"),
        (("BE", "MV"), date(year, 3, 8), "Internationaler Frauentag"),
        (("BW", "BY", "HE", "NW", "RP", "SL"), e + timedelta(60), "Fronleichnam"),
        (("SL",), date(year, 8, 15), "Mariä Himmelfahrt"),
        (("TH",), date(year, 9, 20), "Weltkindertag"),
        (("BB", "HB", "HH", "MV", "NI", "SN", "ST", "SH", "TH"), date(year, 10, 31),
         "Reformationstag"),
        (("BW", "BY", "NW", "RP", "SL"), date(year, 11, 1), "Allerheiligen"),
    ]
    for states, day, name in regional:
        if state in states:
            days[day] = name
    if state == "SN":                       # Wednesday before 23 November
        nov23 = date(year, 11, 23)
        days[nov23 - timedelta((nov23.weekday() - 2) % 7 or 7)] = "Buß- und Bettag"
    return days


# ---------------------------------------------------------------- ICS import
_UNESCAPE = [("\\n", "\n"), ("\\N", "\n"), ("\\,", ","), ("\\;", ";"), ("\\\\", "\\")]


def _unescape(text: str) -> str:
    for a, b in _UNESCAPE:
        text = text.replace(a, b)
    return text.strip()


def _parse_date(value: str) -> date | None:
    value = value.strip()
    m = re.match(r"^(\d{4})(\d{2})(\d{2})", value)
    return date(int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else None


def parse_ics(text: str) -> list[dict]:
    """VEVENTs as {uid, title, date, end_date, location}; recurring events count once."""
    lines, events, current = [], [], None
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if raw[:1] in (" ", "\t") and lines:     # folded continuation line
            lines[-1] += raw[1:]
        else:
            lines.append(raw)
    for line in lines:
        if line == "BEGIN:VEVENT":
            current = {}
        elif line == "END:VEVENT" and current is not None:
            if current.get("date") and current.get("title"):
                end = current.get("end_date")
                all_day = current.get("all_day", False)
                if end is not None and all_day:
                    end -= timedelta(1)              # DTEND of an all-day event is exclusive
                current["end_date"] = end if end and end > current["date"] else None
                events.append({k: current.get(k) for k in ("uid", "title", "date", "end_date",
                                                           "location")})
            current = None
        elif current is not None and ":" in line:
            head, value = line.split(":", 1)
            name, *params = head.split(";")
            if name == "DTSTART":
                current["date"] = _parse_date(value)
                current["all_day"] = "VALUE=DATE" in params
            elif name == "DTEND":
                current["end_date"] = _parse_date(value)
            elif name == "SUMMARY":
                current["title"] = _unescape(value)
            elif name == "LOCATION":
                current["location"] = _unescape(value) or None
            elif name == "UID":
                current["uid"] = value.strip() or None
    return events


def import_ics(path) -> dict:
    """Import a calendar file; events with a known UID are updated. {created, updated}."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        raise ValidationError(f"Datei konnte nicht gelesen werden: {exc}") from None
    events = parse_ics(text)
    if "BEGIN:VCALENDAR" not in text or not events:
        raise ValidationError("Die Datei enthält keine Kalendertermine (VEVENT).")
    result = {"created": 0, "updated": 0}
    with session_scope() as s:
        by_uid = {e.uid: e for e in s.scalars(select(CalendarEvent).where(CalendarEvent.uid.isnot(None)))}
        for ev in events:
            existing = by_uid.get(ev["uid"]) if ev["uid"] else None
            if existing is None:
                existing = CalendarEvent(uid=ev["uid"])
                s.add(existing)
                if ev["uid"]:
                    by_uid[ev["uid"]] = existing
                result["created"] += 1
            else:
                result["updated"] += 1
            existing.title, existing.date = ev["title"], ev["date"]
            existing.end_date, existing.location = ev["end_date"], ev["location"]
    return result


def list_events() -> list[CalendarEvent]:
    with session_scope() as s:
        return list(s.scalars(select(CalendarEvent).order_by(CalendarEvent.date, CalendarEvent.id)))


def events_by_date(events: list[CalendarEvent]) -> dict[date, list[CalendarEvent]]:
    """Every day of a multi-day event lists it."""
    out: dict[date, list] = {}
    for ev in events:
        day, last = ev.date, ev.end_date or ev.date
        while day <= last:
            out.setdefault(day, []).append(ev)
            day += timedelta(1)
    return out


def delete_event(event_id: int) -> None:
    with session_scope() as s:
        ev = s.get(CalendarEvent, event_id)
        if ev:
            s.delete(ev)


def delete_all_events() -> int:
    with session_scope() as s:
        events = list(s.scalars(select(CalendarEvent)))
        for ev in events:
            s.delete(ev)
        return len(events)
