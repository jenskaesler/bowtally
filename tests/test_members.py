# -*- coding: utf-8 -*-
from datetime import date, timedelta

import pytest

from bowtally.database import engine
from bowtally.database.models import TournamentHelper
from bowtally.services import ValidationError
from bowtally.services import member_service as ms
from bowtally.services import master_data_service as md, scoring_service
from bowtally.services import tournament_service as ts


@pytest.fixture(autouse=True)
def db(tmp_path):
    engine.init_database(f"sqlite:///{(tmp_path / 't.db').as_posix()}")


def _member(**extra):
    data = {"member_number": "1", "first_name": "Anna", "last_name": "Alt", **extra}
    return ms.create_member(data)


def _tournament():
    rule = scoring_service.list_rules()[0]
    return ts.save_tournament({"name": "T", "date": date(2026, 5, 1), "num_targets": 1,
                               "shots_per_target": 1, "scoring_rule_id": rule.id},
                              [md.list_bow_classes()[0].id])


def test_iban_check():
    assert ms.is_valid_iban("") and ms.is_valid_iban("DE89 3704 0044 0532 0130 00")
    assert not ms.is_valid_iban("DE89 3704 0044 0532 0130 01") and not ms.is_valid_iban("DE89")


def test_create_update_and_validation():
    assert ms.next_member_number() == "1"
    m = _member(iban="de89 3704 0044 0532 0130 00")
    assert m.iban == "DE89370400440532013000" and ms.next_member_number() == "2"
    ms.update_member(m.id, {"member_number": "1", "first_name": "Anne", "last_name": "Alt"})
    assert ms.get_member(m.id).first_name == "Anne"
    for bad in ({"member_number": "1"},                    # duplicate number
                {"member_number": "2", "first_name": ""},
                {"member_number": "2", "email": "kein-mail"},
                {"member_number": "2", "iban": "DE00 1234"}):
        with pytest.raises(ValidationError):
            ms.create_member({"first_name": "B", "last_name": "B", **bad})


def test_status_independent_of_active_flag():
    past, future = date.today() - timedelta(days=1), date.today() + timedelta(days=1)
    assert ms.member_status(_member(cancelled_on=past, active=True)) == "ausgetreten"
    assert ms.member_status(_member(member_number="2", cancelled_on=future, active=False)) == "aktiv"


def test_membership_status_drives_the_active_flag_and_functions_are_kept():
    m = _member(membership_status="passiv", fee_amount="48.5")
    assert m.active and float(m.fee_amount) == 48.5
    m = ms.update_member(m.id, {"member_number": "1", "first_name": "Anna", "last_name": "Alt",
                                "membership_status": "verstorben"})
    assert not m.active and m.cancelled_on == date.today() and ms.member_status(m) == "verstorben"
    m = ms.update_member(m.id, {"member_number": "1", "first_name": "Anna", "last_name": "Alt",
                                "membership_status": "aktiv"})
    assert m.active and m.cancelled_on is None and ms.member_status(m) == "aktiv"
    with pytest.raises(ValidationError):
        _member(member_number="9", fee_amount=-1)
    f = ms.add_function(m.id, {"function": "Kassierer", "area": "Finanzen",
                               "start_date": date(2024, 1, 1)})
    ms.add_function(m.id, {"function": "Trainer", "start_date": date(2020, 1, 1),
                           "end_date": date(2021, 1, 1)})
    assert [x.function for x in ms.list_functions(m.id)] == ["Kassierer", "Trainer"]
    assert [x.function for x in ms.current_functions(m.id)] == ["Kassierer"]
    with pytest.raises(ValidationError):
        ms.update_function(f.id, {"function": "Kassierer", "start_date": date(2024, 1, 1),
                                  "end_date": date(2023, 1, 1)})
    ms.update_function(f.id, {"function": "Sonstige", "notes": "x"})
    summary = ms.data_summary(m.id)
    assert "- Sonstige" in summary.split("Funktionen")[1] and "Beitrag: 48,50 €" in summary
    ms.delete_function(f.id)
    assert len(ms.list_functions(m.id)) == 1


def test_manual_history_entries_only():
    m = _member()
    h = ms.add_history(m.id, {"tournament_name": "Alt-Turnier", "date": date(2020, 5, 1),
                              "role": "Kasse", "hours": 2.5})
    ms.update_history(h.id, {"tournament_name": "Alt-Turnier", "hours": 3.0})
    assert [e.hours for e in ms.list_history(m.id)] == [3.0]
    with pytest.raises(ValidationError):
        ms.add_history(m.id, {"tournament_name": " "})
    ms.delete_history(h.id)
    assert ms.list_history(m.id) == []


def test_automatic_history_is_read_only():
    from bowtally.database.engine import session_scope
    from bowtally.database.models import MemberHelperHistory
    m = _member()
    t = _tournament()
    with session_scope() as s:
        entry = MemberHelperHistory(member_id=m.id, tournament_id=t.id, tournament_name="T")
        s.add(entry)
        s.flush()
        entry_id = entry.id
    with pytest.raises(ValidationError):
        ms.delete_history(entry_id)


def test_delete_refused_with_assignments():
    from bowtally.database.engine import session_scope
    m = _member()
    t = _tournament()
    with session_scope() as s:
        s.add(TournamentHelper(tournament_id=t.id, member_id=m.id))
    with pytest.raises(ValidationError):
        ms.delete_member(m.id)
    other = _member(member_number="2", first_name="B")
    ms.delete_member(other.id)
    assert [x.id for x in ms.list_members()] == [m.id]


def test_import_matches_by_number_then_name_and_ignores_bank_fields():
    _member(first_name="Anna", last_name="Alt")
    records = [{"member_number": "1", "first_name": "Anna", "last_name": "Alt", "city": "Ulm",
                "iban": "DE89370400440532013000"},
               {"first_name": "Neu", "last_name": "Mitglied"}]
    assert ms.import_members(records, "skip") == {"created": 1, "updated": 0, "skipped": 1}
    assert ms.import_members(records, "overwrite") == {"created": 0, "updated": 2, "skipped": 0}
    anna = ms.list_members()[0]
    assert anna.city == "Ulm"
    assert {m.member_number for m in ms.list_members()} == {"1", "2"}


def test_mask_iban_keeps_only_the_last_four_characters():
    assert ms.mask_iban("DE89 3704 0044 0532 0130 00") == "** **** **** **** **** 3000"
    assert ms.mask_iban("") == "" and ms.mask_iban("AB12") == "AB12"


def test_data_summary_lists_all_stored_data_with_masked_iban():
    m = _member(street="Weg 1", postal_code="12345", city="Dorf", birthday=date(1980, 2, 3),
                iban="DE89370400440532013000", bic="COBADEFFXXX", account_holder="Anna Alt",
                consent_given=True, consent_date=date(2026, 1, 1))
    ms.add_history(m.id, {"tournament_name": "Frühjahrsturnier", "date": date(2025, 5, 10),
                          "role": "Aufbau", "hours": 3.5})
    text = ms.data_summary(m.id)
    for expected in ("Mitgliedsnummer: 1", "Anna Alt", "Weg 1", "12345 Dorf", "03.02.1980",
                     "COBADEFFXXX", "** **** **** **** **** 3000", "Frühjahrsturnier",
                     "Aufbau", "3,5 Std."):
        assert expected in text, expected
    assert "DE89" not in text and "0532" not in text


def test_data_request_mail_is_an_eml_draft_with_the_masked_data(tmp_path, monkeypatch):
    from bowtally.io import exporter
    from bowtally.ui.utils import mailto
    opened = []
    monkeypatch.setattr(exporter, "open_file", opened.append)
    m = _member(email="anna@example.org", iban="DE89370400440532013000")
    mailto.open_mailto("email_data_request", m.email,
                       {"first_name": "Anna", "last_name": "Alt", "daten": ms.data_summary(m.id)},
                       as_draft=True)
    import email
    import email.policy
    with open(opened[0], "rb") as f:
        msg = email.message_from_binary_file(f, policy=email.policy.default)
    body = msg.get_body().get_content()
    assert msg["To"] == "anna@example.org" and msg["X-Unsent"] == "1"
    raw = open(opened[0], "rb").read()      # Outlook: no quoted-printable, CRLF, ASCII-only body
    assert b"quoted-printable" not in raw and b"base64" in raw
    assert b"\n" not in raw.replace(b"\r\n", b"") and body.isascii()
    assert "** **** **** **** **** 3000" in body and "DE89" not in body


def test_fee_groups_and_payments():
    g = ms.save_fee_group("Erwachsene", "48")
    with pytest.raises(ValidationError):
        ms.save_fee_group("erwachsene", 10)                    # same name, other case
    with pytest.raises(ValidationError):
        ms.save_fee_group("Minus", -1)
    ms.save_fee_group("Senioren", 30, g.id)
    assert [(x.name, float(x.amount)) for x in ms.list_fee_groups()] == [("Senioren", 30.0)]
    m = _member(fee_group="Senioren")
    assert ms.count_members_in_fee_group("Senioren") == 1
    ms.delete_fee_group(g.id)
    assert ms.list_fee_groups() == [] and ms.get_member(m.id).fee_group == "Senioren"
    p = ms.add_payment(m.id, {"date": date(2026, 1, 5), "amount": 30, "status": "bezahlt",
                              "period": "2026"})
    ms.add_payment(m.id, {"date": date(2026, 7, 1), "amount": 0, "status": "offen"})
    member = ms.get_member(m.id)
    assert member.payment_status == "offen" and member.last_payment_date == date(2026, 1, 5)
    with pytest.raises(ValidationError):
        ms.add_payment(m.id, {"date": date(2026, 1, 1), "status": "egal"})
    ms.update_payment(p.id, {"date": p.date, "amount": 30, "status": "Rückstand"})
    assert ms.get_member(m.id).last_payment_date is None
    for row in ms.list_payments(m.id):
        ms.delete_payment(row.id)
    assert ms.get_member(m.id).payment_status == "offen"
    assert "Beitragszahlungen" not in ms.data_summary(m.id)


def test_periods_and_due_payments_are_idempotent():
    day = date(2026, 8, 20)
    assert [ms.current_period(i, day) for i in (None, "jährlich", "halbjährlich",
                                                 "vierteljährlich", "monatlich")] == [
        "2026", "2026", "2. Halbjahr 2026", "Q3 2026", "08/2026"]
    assert ms.current_period("halbjährlich", date(2026, 6, 30)) == "1. Halbjahr 2026"
    yearly = _member(member_number="1", fee_amount=48, payment_interval="jährlich")
    quarterly = _member(member_number="2", first_name="Q", fee_amount=12,
                        payment_interval="vierteljährlich")
    _member(member_number="3", first_name="E", fee_amount=48, fee_exempt=True)
    _member(member_number="4", first_name="Z")                        # no fee
    _member(member_number="5", first_name="I", fee_amount=48, active=False)
    assert ms.create_due_payments(day) == {"created": 2, "existing": 0, "skipped": 2}
    assert ms.create_due_payments(day) == {"created": 0, "existing": 2, "skipped": 2}
    rows = ms.list_payments(quarterly.id)
    assert (rows[0].period, float(rows[0].amount), rows[0].status) == ("Q3 2026", 12.0, "offen")
    assert ms.get_member(yearly.id).payment_status == "offen"
    ms.add_payment(yearly.id, {"date": day, "amount": 48, "status": "Rückstand"})
    assert [m.id for m in ms.list_members(payment_status="Rückstand")] == [yearly.id]
    assert ms.create_due_payments(date(2026, 10, 1))["created"] == 1          # next quarter only
    g = ms.save_fee_group("Jugend", 24, interval="monatlich")
    assert ms.list_fee_groups()[0].interval == "monatlich" and g.interval == "monatlich"
    with pytest.raises(ValidationError):
        ms.save_fee_group("X", 1, interval="täglich")


def test_helper_hours_of_this_and_last_year_only():
    day = date(2026, 11, 29)
    m = _member()
    for name, when, hours in (("neu", date(2026, 3, 1), 3.5), ("neu2", date(2026, 7, 1), 1.0),
                              ("alt", date(2025, 12, 31), 2.0), ("älter", date(2024, 5, 1), 8.0),
                              ("ohne Datum", None, 4.0), ("ohne Stunden", date(2026, 1, 1), None)):
        ms.add_history(m.id, {"tournament_name": name, "date": when, "hours": hours})
    assert ms.helper_hours(m.id, day) == {2026: 4.5, 2025: 2.0}
    assert list(ms.helper_hours(m.id, day)) == [2026, 2025]                 # current year first
    assert ms.helper_hours(_member(member_number="2", first_name="Leer").id, day) == {
        2026: 0.0, 2025: 0.0}
