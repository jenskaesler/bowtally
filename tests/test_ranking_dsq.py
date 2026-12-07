# -*- coding: utf-8 -*-
"""Regression test: a disqualified/withdrawn/waitlisted participant must not win
(or appear in) the ranking, even with the highest score entered."""
from datetime import date

import pytest

from bowtally.database import engine
from bowtally.services import master_data_service as md
from bowtally.services import participant_service as ps
from bowtally.services import ranking_service as rs
from bowtally.services import scoring_service as sc
from bowtally.services import tournament_service as ts


@pytest.fixture(autouse=True)
def db(tmp_path):
    engine.init_database(f"sqlite:///{(tmp_path / 'k.db').as_posix()}")


def _tournament(mode: str = "total_only"):
    rule = sc.save_rule({"name": "R", "max_shots_per_target": 1,
                         "ring_values": [{"zone": "Kill", "points": 10, "type": "kill"},
                                         {"zone": "Miss", "points": 0, "type": "miss"}],
                         "rules_json": {"discipline": "3d"}})
    t = ts.save_tournament({"name": "T", "date": date(2026, 5, 1), "num_targets": 1,
                            "shots_per_target": 1, "scoring_rule_id": rule.id,
                            "scoring_mode": mode, "num_rounds": 1},
                           [md.list_bow_classes()[0].id])
    ts.add_participants(t.id, [md.save_archer({"first_name": f"P{i}", "last_name": "X"}).id
                               for i in range(2)])
    return t, [p.id for p in sorted(ts.get_tournament(t.id).participants,
                                    key=lambda p: p.start_number or 0)]


def _ranking_participant_ids(t):
    rows = next(iter(rs.compute_ranking(t.id).values()))
    return {r.participant_id for r in rows}


@pytest.mark.parametrize("status", ["dsq", "withdrawn", "waitlisted", "dns"])
def test_disqualified_participant_is_excluded_from_ranking(status):
    t, (leader, loser) = _tournament()
    sc.set_score(leader, 0, 1, (210, None), round_number=0)   # higher score
    sc.set_score(loser, 0, 1, (50, None), round_number=0)
    ps.set_registration_status(leader, status)

    ids = _ranking_participant_ids(t)
    assert leader not in ids, f"{status} participant must not appear in the ranking"
    assert loser in ids


def test_dnf_participant_still_ranks():
    """dnf (did not finish) still has a partial result and should rank, unlike dsq/withdrawn."""
    t, (a, b) = _tournament()
    sc.set_score(a, 0, 1, (210, None), round_number=0)
    sc.set_score(b, 0, 1, (50, None), round_number=0)
    ps.set_registration_status(a, "dnf")

    ids = _ranking_participant_ids(t)
    assert ids == {a, b}
