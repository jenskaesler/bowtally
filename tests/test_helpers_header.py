# -*- coding: utf-8 -*-
import pytest

pytest.importorskip("PySide6")

from bowtally import config
from bowtally.database import engine


@pytest.fixture(autouse=True)
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DATA_DIR", tmp_path / "appdata")
    engine.init_database(f"sqlite:///{(tmp_path / 'd.db').as_posix()}")
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])


def test_header_actions_run_from_search_to_new_helper():
    from PySide6.QtWidgets import QPushButton
    from bowtally.ui.components.search_bar import SearchBar
    from bowtally.ui.views.helpers_view import HelpersView
    actions = HelpersView().header.actions
    widgets = [actions.itemAt(i).widget() for i in range(actions.count())]
    assert isinstance(widgets[0], SearchBar)
    # Now we have a burger button (QPushButton with menu) instead of individual buttons
    # The burger button is an icon-only button with tooltip "Aktionen"
    tool_buttons = [w for w in widgets if isinstance(w, QPushButton) and w.menu() is not None]
    assert len(tool_buttons) == 1
    assert tool_buttons[0].toolTip() == "Aktionen"
    # Check the burger menu has the right actions
    menu = tool_buttons[0].menu()
    assert menu is not None
    action_texts = [a.text() for a in menu.actions() if not a.isSeparator()]
    assert "Exportieren" in action_texts
    assert "Helferliste drucken" in action_texts
    assert "Aus Mitgliederkartei" in action_texts
    assert "Neuer Helfer" in action_texts
