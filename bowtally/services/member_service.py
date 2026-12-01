# -*- coding: utf-8 -*-
"""Member master data, helper history and import."""
import re
import datetime as dt
from typing import Callable

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from bowtally import config
from bowtally.database.engine import session_scope
from bowtally.database.models import (FeeGroup, Member, MemberFile, MemberFunction,
                                      MemberHelperHistory, MemberPayment, Tournament)
from bowtally.services import ValidationError

FILES_DIR = "member_files"      # below the app data folder: member_files/<member id>/<file>
TEXT_FIELDS = ("member_number", "first_name", "last_name", "street", "address_extra",
               "postal_code", "city",
               "phone", "email", "notes", "account_holder", "iban", "bic", "bank_name",
               "sepa_mandate_ref",
               "membership_status", "membership_type", "department", "association_name",
               "association_member_number", "dual_membership_note", "fee_group",
               "fee_exempt_reason", "payment_method", "payment_interval", "payment_status",
               "disciplines", "equipment", "competition_class", "team", "performance_level",
               "license_number", "coach")
DATE_FIELDS = ("member_since", "cancelled_on", "birthday", "consent_date", "sepa_mandate_date",
               "last_payment_date")
BOOL_FIELDS = ("info_by_mail", "is_tournament_helper", "active", "consent_given",
               "sepa_direct_debit", "fee_exempt", "competition_eligible", "sport_active",
               "referee_qualified", "range_officer_qualified", "photo_consent",
               "additional_function")
FLOAT_FIELDS = ("fee_amount")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MEMBERSHIP_STATUS_CHOICES = ["aktiv", "passiv", "ruhend", "ausgetreten", "verstorben"]
MEMBERSHIP_STATUS_KINDS = {"aktiv": "success", "passiv": "neutral", "ruhend": "warning",
                           "ausgetreten": "muted", "verstorben": "muted"}
INACTIVE_STATUSES = ("ausgetreten", "verstorben")
MEMBERSHIP_TYPE_CHOICES = ["Vollmitglied", "Fördermitglied", "Jugendmitglied", "Ehrenmitglied", "Passives Mitglied"]
DEPARTMENT_CHOICES = ["Bogen", "Luftgewehr", "Blasrohr"]
DUAL_MEMBERSHIP_CHOICES = ["Erstverein", "Zweitverein"]
PAYMENT_METHOD_CHOICES = ["SEPA-Lastschrift", "Überweisung", "Bar"]
PAYMENT_INTERVAL_CHOICES = ["jährlich", "halbjährlich", "vierteljährlich", "monatlich"]
PAYMENT_STATUS_CHOICES = ["offen", "bezahlt", "Rückstand"]
PAYMENT_STATUS_KINDS = {"offen": "warning", "bezahlt": "success", "Rückstand": "danger"}

def is_valid_iban(iban: str) -> bool:
    """Empty is valid (optional field); otherwise ISO 13616 check digits (mod 97)."""
    iban = (iban or "").replace(" ", "").upper()
    if not iban:
        return True
    if len(iban) < 15 or not iban.isalnum():
        return False
    moved = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in moved)) % 97 == 1


def member_status(m: Member) -> str:
    """Membership status as shown in lists; the legacy cancel date still counts as left."""
    status = m.membership_status or "aktiv"
    if status not in INACTIVE_STATUSES and m.cancelled_on and m.cancelled_on <= date.today():
        return "ausgetreten"
    return status


def _next_number(s) -> str:
    numbers = [int(n) for n in s.scalars(select(Member.member_number)) if n.isdigit()]
    return str(max(numbers, default=0) + 1)


def next_member_number() -> str:
    with session_scope() as s:
        return _next_number(s)


def list_members(include_inactive: bool = True, only_helpers: bool = False,
                payment_status: str | None = None) -> list[Member]:
    """`payment_status`: only members whose fee status is this value (offen/bezahlt/Rückstand)."""
    with session_scope() as s:
        q = select(Member).order_by(Member.last_name, Member.first_name)
        if not include_inactive:
            q = q.where(Member.active == True)  # noqa: E712
        if only_helpers:
            q = q.where(Member.is_tournament_helper == True)  # noqa: E712
        if payment_status:
            q = q.where(Member.payment_status == payment_status)
        return s.scalars(q).all()


def get_member(member_id: int) -> Member:
    with session_scope() as s:
        return s.get(Member, member_id)


def _validate(s, data: dict, member_id: int | None = None) -> None:
    if not (data.get("first_name") or "").strip():
        raise ValidationError("Vorname ist ein Pflichtfeld")
    if not (data.get("last_name") or "").strip():
        raise ValidationError("Nachname ist ein Pflichtfeld")
    number = (data.get("member_number") or "").strip()
    if not number:
        raise ValidationError("Mitgliedsnummer ist ein Pflichtfeld")
    other = s.scalars(select(Member.id).where(Member.member_number == number)).first()
    if other is not None and other != member_id:
        raise ValidationError(f"Mitgliedsnummer {number} ist bereits vergeben")
    email = (data.get("email") or "").strip()
    if email and not _EMAIL_RE.match(email):
        raise ValidationError("Bitte eine gültige E-Mail-Adresse eingeben")
    fee = data.get("fee_amount")
    if fee not in (None, "") and float(fee) < 0:
        raise ValidationError("Der Beitrag darf nicht negativ sein")


def _apply(m: Member, data: dict) -> None:
    """Only keys present in `data` are written, so partial updates keep other fields."""
    for k in TEXT_FIELDS:
        if k in data:
            value = (data[k] or "").strip() or None
            if k == "iban" and value:
                value = value.replace(" ", "").upper()
            setattr(m, k, value)
    for k in DATE_FIELDS:
        if k in data:
            setattr(m, k, data[k])
    for k in BOOL_FIELDS:
        if k in data:
            setattr(m, k, bool(data[k]))
    for k in FLOAT_FIELDS:
        if k in data:
            setattr(m, k, None if data[k] in (None, "") else float(data[k]))
    if "membership_status" in data:
        _sync_active_from_status(m)


def _sync_active_from_status(m: Member) -> None:
    """`active` gates helpers and lists: left / deceased members become inactive (with a cancel
    date), every other status makes them active again."""
    if (m.membership_status or "aktiv") in INACTIVE_STATUSES:
        m.active = False
        m.cancelled_on = m.cancelled_on or date.today()
    else:
        m.active = True
        if m.cancelled_on and m.cancelled_on <= date.today():    # a past exit contradicts it
            m.cancelled_on = None


def create_member(data: dict) -> Member:
    with session_scope() as s:
        _validate(s, data)
        m = Member()
        _apply(m, data)
        s.add(m)
        s.flush()
        return m


def update_member(member_id: int, data: dict) -> Member:
    with session_scope() as s:
        _validate(s, data, member_id)
        m = s.get(Member, member_id)
        _apply(m, data)
        s.flush()
        return m


def set_active(member_id: int, active: bool) -> None:
    with session_scope() as s:
        s.get(Member, member_id).active = active


def delete_member(member_id: int) -> None:
    with session_scope() as s:
        if s.scalars(select(TournamentHelper.id).where(
                TournamentHelper.member_id == member_id)).first() is not None:
            raise ValidationError("Das Mitglied war bereits bei Turnieren eingesetzt und kann "
                                  "nicht gelöscht werden. Bitte stattdessen als inaktiv markieren.")
        s.delete(s.get(Member, member_id))
        shutil.rmtree(config.APP_DATA_DIR / FILES_DIR / str(member_id), ignore_errors=True)


def list_member_files(member_id: int) -> list[MemberFile]:
    with session_scope() as s:
        return s.scalars(select(MemberFile).where(MemberFile.member_id == member_id)
                         .order_by(MemberFile.id)).all()


def member_file_path(stored: MemberFile) -> Path:
    return config.APP_DATA_DIR / stored.stored_path


def add_member_file(member_id: int, source) -> MemberFile:
    """Copy a file into the app data folder and attach it to the member."""
    source = Path(source)
    if not source.is_file():
        raise ValidationError(f"Datei '{source.name}' wurde nicht gefunden.")
    safe_name = re.sub(r"[^\w.\- ]+", "_", source.name).strip() or "datei"
    stored_path = f"{FILES_DIR}/{member_id}/{uuid.uuid4().hex[:8]}_{safe_name}"
    with session_scope() as s:
        if s.get(Member, member_id) is None:
            raise ValidationError("Mitglied nicht gefunden.")
        target = config.APP_DATA_DIR / stored_path
        shutil.copy2(source, target)
        stored = MemberFile(member_id=member_id, filename=source.name, stored_path=stored_path,
                            size_bytes=target.stat().st_size)
        s.add(stored)
        s.flush()
        return stored


def remove_member_file(file_id: int) -> None:
    with session_scope() as s:
        stored = s.get(MemberFile, file_id)
        path = member_file_path(stored)
        s.delete(stored)
        path.unlink(missing_ok=True)


# ---------------------------------------------------------------- helper history
def list_history(member_id: int) -> list[MemberHelperHistory]:
    with session_scope() as s:
        return s.scalars(select(MemberHelperHistory)
                         .where(MemberHelperHistory.member_id == member_id)
                         .order_by(MemberHelperHistory.date.desc())).all()


def helper_hours(member_id: int, today: date | None = None) -> dict[int, float]:
    """Hours of helper services in the current and the previous year (by the date of the
    service; entries without a date or hours do not count). {year: hours}, current year first."""
    year = (today or date.today()).year
    totals = {year: 0.0, year - 1: 0.0}
    for h in list_history(member_id):
        if h.date and h.date.year in totals and h.hours:
            totals[h.year] += float(h.hours)
    return totals


def is_manual_entry(h: MemberHelperHistory) -> bool:
    """Entries of deleted tournaments lose their link (tournament_id NULL) and stay editable."""
    return h.is_manual or h.tournament_id is None


def _apply_history(s, h: MemberHelperHistory, data: dict) -> None:
    name = (data.get("tournament_name") or "").strip()
    if not name:
        raise ValidationError("Turnier ist ein Pflichtfeld")
    tournament_id = data.get("tournament_id")
    if tournament_id is not None:
        if s.get(Tournament, tournament_id) is None:
            raise ValidationError("Das Turnier existiert nicht mehr")
        if s.scalar(select(MemberHelperHistory.id).where(
                MemberHelperHistory.member_id == h.member_id,
                MemberHelperHistory.tournament_id == tournament_id,
                MemberHelperHistory.id != h.id)):
            raise ValidationError("Für dieses Turnier gibt es bereits einen Eintrag")
        h.tournament_id = tournament_id
    h.is_manual = True
    h.tournament_name = name
    h.date = data.get("date")
    h.role = (data.get("role") or "").strip() or None
    h.hours = data.get("hours")


def add_history(member_id: int, data: dict) -> MemberHelperHistory:
    with session_scope() as s:
        h = MemberHelperHistory(member_id=member_id)
        _apply_history(s, h, data)
        s.add(h)
        s.flush()
        return h


def _manual_entry(s, history_id: int) -> MemberHelperHistory:
    h = s.get(MemberHelperHistory, history_id)
    if not is_manual_entry(h):
        raise ValidationError("Automatisch erfasste Einsätze können nicht geändert werden")
    return h


def update_history(history_id: int, data: dict) -> None:
    with session_scope() as s:
        _apply_history(s, _manual_entry(s, history_id), data)


def delete_history(history_id: int) -> None:
    with session_scope() as s:
        s.delete(_manual_entry(s, history_id))


# ---------------------------------------------------------------- fee groups (settings)
def list_fee_groups() -> list[FeeGroup]:
    with session_scope() as s:
        return s.scalars(select(FeeGroup).order_by(FeeGroup.sort_order, FeeGroup.name)).all()


def get_fee_group(fg_id: int) -> FeeGroup | None:
    with session_scope() as s:
        return s.get(FeeGroup, fg_id)


def get_fee_group_with_type(fg_id: int) -> dict:
    """Holt ein FeeGroup mit zugehörigem MembershipType-Namen."""
    from sqlalchemy.orm import joinedload
    from bowtally.database.models import FeeGroup, MembershipType
    fg = session.get(FeeGroup, fg_id)
    if fg and fg.membership_type:
        return {"fee_group": fg, "membership_type_name": fg.membership_type.name}
    return {"fee_group": fg, "membership_type_name": "-"}


def set_fee_group_membership(fg_id: int, mt_id: int) -> None:
    """Setzt den Membership-Type für eine Beitragsgruppe."""
    from bowtally.database.engine import session_scope
    with session_scope() as session:
        fg = session.get(FeeGroup, fg_id)
        if fg:
            fg.membership_type_id = mt_id
            session.commit()


def save_fee_group(name: str, amount, group_id: int | None = None,
                   interval: str | None = None, membership_type_id: int | None = None) -> FeeGroup:
    name = (name or "").strip()
    if not name:
        raise ValidationError("Der Name der Beitragsgruppe darf nicht leer sein.")
    amount = 0 if amount in (None, "") else float(amount)
    if amount < 0:
        raise ValidationError("Der Beitrag darf nicht negativ sein.")
    interval = (interval or "").strip() or None
    if interval and interval not in PAYMENT_INTERVAL_CHOICES:
        raise ValidationError("Unbekanntes Zahlungsintervall.")
    with session_scope() as s:
        twin = s.scalar(select(FeeGroup.id).where(func.lower(FeeGroup.name) == name.lower(),
                                                  FeeGroup.id != (group_id or 0)))
        if twin:
            raise ValidationError(f"Die Beitragsgruppe „{name}“ gibt es schon.")
        group = FeeGroup() if group_id is None else s.get(FeeGroup, group_id)
        if group is None:
            raise ValidationError("Beitragsgruppe nicht gefunden.")
        group.name, group.amount, group.interval = name, amount, interval
        group.membership_type_id = membership_type_id
        if group_id is None:
            s.add(group)
        s.flush()
        return group


def count_members_in_fee_group(name: str) -> int:
    with session_scope() as s:
        return s.scalar(select(func.count(Member.id)).where(Member.fee_group == name))


def delete_fee_group(group_id: int) -> None:
    """The group is removed; members keep their stored group name."""
    with session_scope() as s:
        group = s.get(FeeGroup, group_id)
        if group:
            s.delete(group)


# ---------------------------------------------------------------- functions (club offices)
FUNCTION_CHOICES = ["Vorsitzender", "stv. Vorsitzender", "Kassierer", "Schriftführer",
                    "Trainer", "Mannschaftsführer", "Standaufsicht", "Schießleiter",
                    "Waffenwart", "Sonstige"]

def list_functions(member_id: int) -> list[MemberFunction]:
    with session_scope() as s:
        return s.scalars(select(MemberFunction).where(MemberFunction.member_id == member_id)
                         .order_by(MemberFunction.start_date.desc(), MemberFunction.id)).all()


def current_functions(member_id: int) -> list[MemberFunction]:
    """Functions without an end date or with one that has not passed yet."""
    today = date.today()
    return [f for f in list_functions(member_id) if f.end_date is None or f.end_date >= today]


def _apply_function(f: MemberFunction, data: dict) -> None:
    name = (data.get("function") or "").strip()
    if not name:
        raise ValidationError("Funktion ist ein Pflichtfeld")
    start, end = data.get("start_date"), data.get("end_date")
    if start and end and end < start:
        raise ValidationError("Das Ende liegt vor dem Beginn")
    f.function, f.start_date, f.end_date = name, start, end
    f.area = (data.get("area") or "").strip() or None
    f.notes = (data.get("notes") or "").strip() or None


def add_function(member_id: int, data: dict) -> MemberFunction:
    with session_scope() as s:
        _check_function_uniqueness(data.get("function") or "", exclude_member_id=member_id)
        f = MemberFunction(member_id=member_id)
        _apply_function(f, data)
        s.add(f)
        s.flush()
        return f


def _check_function_uniqueness(function_name: str, exclude_member_id: int | None = None) -> None:
    """Sichert, dass eine Funktion nur einmal vergeben wird."""
    with session_scope() as s:
        existing = s.scalars(
            select(MemberFunction).where(MemberFunction.function == function_name)
        ).all()
        # Filter aktuell aktive Funktionentragungen (ohne Enddatum oder Zukunft)
        today = date.today()
        conflicting = [
            f for f in existing
            if f.end_date is None or f.end_date >= today
        ]
        # Mitgliedern, die selbst die Funktion beantragen, außer exclude_member_id
        conflicting = [f for f in conflicting if f.member_id != exclude_member_id]
        if conflicting:
            raise ValidationError(
                f"Die Funktion „{function_name}“ ist bereits einem anderen Mitglied zugeordnet."
            )


def update_function(function_id: int, data: dict) -> None:
    with session_scope() as s:
        _apply_function(s.get(MemberFunction, function_id), data)


def update_function(function_id: int, data: dict) -> None:
    with session_scope() as s:
        _apply_function(s.get(MemberFunction, function_id), data)


def delete_function(function_id: int) -> None:
    with session_scope() as s:
        s.delete(s.get(MemberFunction, function_id))


# ---------------------------------------------------------------- data request (Art. 15 DSGVO)
def mask_iban(iban: str) -> str:
    """Empty is valid (optional field); otherwise ISO 13616 check digits (mod 97)."""
    iban = (iban or "").replace(" ", "").upper()
    if not iban:
        return True
    if len(iban) < 15 or not iban.isalnum():
        return False
    moved = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in moved)) % 97 == 1


def _yes_no(value: bool) -> str:
    return "Ja" if value else "Nein"


def data_summary(member_id: int) -> str:
    """Plain-text overview of everything stored about a member; the IBAN is masked."""
    with session_scope() as s:
        m = s.get(Member, member_id)
        history = list(m.history)
        functions = list(m.functions)
        payments = list(m.payments)
        file_names = [f.filename for f in m.files]
    fmt = lambda d: f"{d:%d.%m.%Y}" if d else ""  # noqa: E731
    money = lambda v: f"{float(v):.2f} €".replace(".", ",") if v is not None else ""  # noqa: E731
    address = ", ".join(filter(None, [m.street, m.address_extra,
                                      " ".join(filter(None, [m.postal_code, m.city]))])
    consent = _yes_no(m.consent_given) + (f" (seit {fmt(m.consent_date)})" if m.consent_date else "")
    sections = [
        ("Stammdaten", [
            ("Mitgliedsnummer", m.member_number), ("Name", f"{m.first_name} {m.last_name}"),
            ("Anschrift", address), ("Telefon", m.phone), ("E-Mail", m.email),
            ("Geburtstag", fmt(m.birthday)), ("Mitglied seit", fmt(m.member_since)),
            ("Gekündigt zum", fmt(m.cancelled_on)), ("Status", member_status(m)),
            ("Notizen", m.notes), ("Infos per E-Mail", _yes_no(m.info_by_mail)),
            ("Einwilligung Datenverarbeitung", consent),
            ("Einwilligung Fotoveröffentlichung", _yes_no(m.photo_consent))]),
        ("Mitgliedschaft", [
            ("Mitgliedsart", m.membership_type), ("Abteilung", m.department),
            ("Verband", m.association_name),
            ("Verbandsmitgliedsnummer", m.association_member_number),
            ("Doppelmitgliedschaft", m.dual_membership_note), ("Beitragsgruppe", m.fee_group),
            ("Beitrag", money(m.fee_amount)),
            ("Beitragsbefreiung", (_yes_no(m.fee_exempt) + (f" ({m.fee_exempt_reason})"
                                                            if m.fee_exempt_reason else ""))
             if m.fee_exempt else ""),
            ("Zahlungsart", m.payment_method), ("Zahlungsintervall", m.payment_interval),
            ("Letzte Beitragszahlung", fmt(m.last_payment_date)),
            ("Zahlungsstatus", m.payment_status)]),
        ("Sport", [
            ("Disziplinen", m.disciplines), ("Sportgerät", m.equipment),
            ("Wettkampfklasse", m.competition_class), ("Mannschaft", m.team),
            ("Leistungsniveau", m.performance_level), ("Lizenz-/Passnummer", m.license_number),
            ("Wettkampfberechtigung", _yes_no(m.competition_eligible)),
            ("Sportlich aktiv", _yes_no(m.sport_active)), ("Trainer", m.coach),
            ("Kampfrichter-Qualifikation", _yes_no(m.referee_qualified)),
            ("Schießleiter-Qualifikation", _yes_no(m.range_officer_qualified))]),
        ("Bankverbindung", [
            ("Kontoinhaber", m.account_holder), ("IBAN", mask_iban(m.iban)), ("BIC", m.bic),
            ("Name der Bank", m.bank_name),
            ("Einzugsermächtigung", _yes_no(m.sepa_direct_debit) if m.iban else ""),
            ("SEPA-Mandatsreferenz", m.sepa_mandate_ref),
            ("Datum der Mandatserteilung", fmt(m.sepa_mandate_date))]),
        ("Helferhistorie", [
            ("Datum", lambda d: d.strftime("%d.%m.%Y")),
            ("Rolle", lambda h: h.role),
            ("Stunden", lambda h: f"{h.hours:.1f} Std." if h.hours is not None else ""),
            ("Tunier", h.tournament_name),
            ("Rolle", h.role)]),
        ("Helferhistorie", [
            ("Datum", lambda d: d.strftime("%d.%m.%Y")),
            ("Rolle", lambda h: h.role),
            ("Stunden", lambda h: f"{h.hours:.1f} Std." if h.hours is not None else ""),
            ("Tunier", h.tournament_name),
            ("Rolle", lambda h: h.role)]),
        ("Dateien", lambda: [f.filename for f in m.files])]
    blocks = [f"{title}\n" + "\n".join(f"{label}: {value}" for label, value in rows if value)
              for title, rows in sections]
    if payments:
        blocks.append("Beitragszahlungen\n" + "\n".join(
            f"- {fmt(p.date)}: {money(p.amount)} ({p.status})"
            + (f", {p.period}" if p.period else "") for p in payments))
    if functions:
        lines = [f"- {f.function}" + (f" ({f.area})" if f.area else "")
                 + (f", {fmt(f.start_date)}" if f.start_date else "")
                 + (f" – {fmt(f.end_date)}" if f.end_date else (" – heute" if f.start_date else ""))
                 for f in functions]
        blocks.append("Funktionen\n" + "\n".join(lines))
    if history:
        lines = [f"- {fmt(h.date) or 'ohne Datum'}: {h.tournament_name}"
                 + (f", {h.role}" if h.role else "")
                 + (f", {h.hours:.1f} Std." if h.hours is not None else "")
                 for h in history]
        blocks.append("Helferhistorie\n" + "\n".join(lines))
    if file_names:
        blocks.append("Dateien\n" + "\n".join(f"- {name}" for name in file_names))
    return "\n\n".join(blocks)


# ---------------------------------------------------------------- import
def import_members(records: list[dict], strategy: str) -> dict:
    created = updated = skipped = 0
    with session_scope() as s:
        for r in records:
            number = (r.get("member_number") or "").strip()
            first = (r.get("first_name") or "").strip()
            last = (r.get("last_name") or "").strip()
            existing = number and s.scalars(
                select(Member).where(Member.member_number == number)).first()
            if not existing:
                existing = s.scalars(select(Member).where(
                    Member.first_name == first, Member.last_name == last)).first()
            if not existing:
                if strategy == "skip":
                    skipped += 1
                    continue
                _apply(existing, {k: v for k, v in r.items() if k != "member_number"})
                updated += 1
            else:
                m = Member(member_number=number or _next_number(s), active=True)
                _apply(m, {k: v for k, v in r.items() if k != "member_number"})
                s.add(m)
                s.flush()
                created += 1
    return {"created": created, "updated": updated, "skipped": skipped}