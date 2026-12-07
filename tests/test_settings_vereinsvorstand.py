# -*- coding: utf-8 -*-
"""Regression test for the Vereinsvorstand (board role picker) bug: each role's
member picker must fill and save only ITS OWN fields, not the last role's
(closure-over-loop-variable bug), and the picked member_id must actually land
in club_profile (hasattr() vs .property() bug), not get lost into app_settings."""
import pytest

pytest.importorskip("PySide6")

from bowtally import config
from bowtally.database import engine
from bowtally.services import member_service as ms
from bowtally.services import settings_service as ss


@pytest.fixture
def dialog(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DATA_DIR", tmp_path / "appdata")
    engine.init_database(f"sqlite:///{(tmp_path / 'd.db').as_posix()}")
    alice = ms.create_member({"first_name": "Alice", "last_name": "Vorsitz",
                              "member_number": "1", "phone": "111", "email": "alice@x.de"})
    bob = ms.create_member({"first_name": "Bob", "last_name": "Kasse",
                            "member_number": "2", "phone": "222", "email": "bob@x.de"})
    ms.add_function(alice.id, {"function": "Vorsitzender"})
    ms.add_function(bob.id, {"function": "Kassierer"})
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from bowtally.ui.dialogs.settings_dialog import SettingsDialog
    return SettingsDialog(lambda *_: None), alice, bob


def test_each_role_picker_fills_its_own_fields_independently(dialog):
    """Picking a member for 'first_board' must not touch 'treasurer's fields, and
    vice versa (previously all pickers wrote into the LAST role's fields)."""
    dlg, alice, bob = dialog
    first_combo = dlg.value_widgets["first_board_member_id"]
    treasurer_combo = dlg.value_widgets["treasurer_member_id"]

    first_combo.setCurrentIndex(first_combo.findData(alice.id))
    treasurer_combo.setCurrentIndex(treasurer_combo.findData(bob.id))

    assert dlg.club_edits["first_board_fname"].text() == "Alice"
    assert dlg.club_edits["first_board_lname"].text() == "Vorsitz"
    assert dlg.club_edits["treasurer_fname"].text() == "Bob"
    assert dlg.club_edits["treasurer_lname"].text() == "Kasse"


def test_picked_member_id_lands_in_club_profile_not_app_settings(dialog):
    """The picker's value must be saved to club_profile.<role>_member_id (via
    _state()['club']), not get lost as a raw app_settings value."""
    dlg, alice, bob = dialog
    dlg.value_widgets["first_board_member_id"].setCurrentIndex(
        dlg.value_widgets["first_board_member_id"].findData(alice.id))
    dlg.value_widgets["treasurer_member_id"].setCurrentIndex(
        dlg.value_widgets["treasurer_member_id"].findData(bob.id))

    state = dlg._state()
    assert state["club"]["first_board_member_id"] == alice.id
    assert state["club"]["treasurer_member_id"] == bob.id
    # must not leak into app_settings values
    assert "first_board_member_id" not in state["values"]
    assert "treasurer_member_id" not in state["values"]


def test_save_persists_board_member_and_reload_preselects_combo(dialog):
    dlg, alice, bob = dialog
    dlg.value_widgets["first_board_member_id"].setCurrentIndex(
        dlg.value_widgets["first_board_member_id"].findData(alice.id))
    dlg.value_widgets["treasurer_member_id"].setCurrentIndex(
        dlg.value_widgets["treasurer_member_id"].findData(bob.id))
    dlg._save_settings()

    profile = ss.get_club_profile()
    assert profile["first_board_member_id"] == alice.id
    assert profile["treasurer_member_id"] == bob.id

    from bowtally.ui.dialogs.settings_dialog import SettingsDialog
    dlg2 = SettingsDialog(lambda *_: None)
    assert dlg2.value_widgets["first_board_member_id"].currentData() == alice.id
    assert dlg2.value_widgets["treasurer_member_id"].currentData() == bob.id
