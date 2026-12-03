# -*- coding: utf-8 -*-
from datetime import date, timedelta

import pytest

from bowtally.database import engine
from bowtally.database.models import Member, Tournament
from bowtally.database.engine import session_scope
from bowtally.reports.closing_report import build_closing_report
from bowtally.services import helper_service as hs
from bowtally.services import master_data_service as md
from bowtally.services import participant_service as ps
from bowtally.services import prize_service as prs
from bowtally.services import scoring_service as sc
from bowtally.services import tournament_service as ts


@pytest.fixture(scope="module", autouse=True)
def db(tmp_path_factory):
    engine.init_database(f"sqlite:///{(tmp_path_factory.mktemp('db') / 'c.db').as_posix()}")


def _closed_tournament(suffix: str) -> int:
    ibo = next(r for r in sc.list_rules() if r.name.startswith("IBO"))
    classes = md.list_bow_classes()
    t = ts.save_tournament({"name": f"Abschluss-Cup {suffix}",
                            "date": date.today() + timedelta(days=5),
                            "num_targets": 1, "scoring_rule_id": ibo.id}, [classes[0].id])
    archer = md.save_archer({"first_name": "Finn", "last_name": "Finale"})
    ts.add_participants(t.id, [archer.id])
    pid = ts.get_tournament(t.id).participants[0].id
    ps.set_entry_fee(pid, t.fees[0].id)
    ps.bulk_confirm([pid])
    ps.bulk_mark_paid([pid])
    sc.set_score(pid, 1, 1, (20, None))
    prs.save_prize({"rank": 1, "name": "Pokal"}, None, t.id)
    with session_scope() as s:
        m = Member(member_number=f"H-{suffix}", first_name="Helga", last_name="Helfer",
                   is_tournament_helper=True, active=True)
        s.add(m)
        s.flush()
        member_id = m.id
    th = hs.assign_member(t.id, member_id)
    hs.update_assignment(th.id, {"task": "Kasse", "time_from": "08:00", "time_to": "12:00"})
    with session_scope() as s:
        s.get(Tournament, t.id).phase = "scoring"  # skip lifecycle checks, only closing matters
    assert ts.transition_phase(t.id, "closed", force=True).ok
    return t.id


def test_closing_report_with_note(tmp_path):
    tid = _closed_tournament("1")
    ts.set_checklist_item(tid, ts.DEBRIEF_KEY, "Lief gut, Wetter war super.")
    out = build_closing_report(tid, tmp_path / "a.pdf")
    assert out.read_bytes()[:4] == b"%PDF"


def test_closing_report_without_note(tmp_path):
    tid = _closed_tournament("2")
    out = build_closing_report(tid, tmp_path / "b.pdf")
    assert out.read_bytes()[:4] == b"%PDF"
