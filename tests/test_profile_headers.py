# -*- coding: utf-8 -*-
"""Profilkarte über den Tabs der Bearbeiten-Dialoge: Schützen, Regelwerke, Bogenklassen, Inventar."""
import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QTabWidget, QWidget

from bowtally.database import engine
from bowtally.services import inventory_service as inv
from bowtally.services import master_data_service as md
from bowtally.services import scoring_service as sc
from bowtally.ui.components.status_chip import StatusChip


@pytest.fixture(autouse=True)
def db(tmp_path):
    engine.init_database(f"sqlite:///{(tmp_path / 'p.db').as_posix()}")
    QApplication.instance() or QApplication([])


@pytest.fixture(autouse=True)
def _collect_qt_garbage_promptly():
    """Each test here constructs several dialogs; left to Python's own cyclic GC, their Qt
    widgets (many holding a theme.notifier.changed connection) can survive well past the end of
    the test and only get collected during some LATER, unrelated test's own theme.apply() call -
    i.e. while that signal is actively being emitted and its connection list walked. Destroying a
    connected QObject from inside that walk is what produced the intermittent
    'access violation' crash seen when running the full suite. Collecting right after each of our
    own tests, with no emit of that signal in progress, keeps the cleanup out of that window."""
    yield
    import gc
    gc.collect()
    QApplication.instance().processEvents()


def _chips(dialog) -> list[str]:
    return [c.text().replace("●  ", "") for c in dialog._header.findChildren(StatusChip)]


def test_archer_header_follows_the_form():
    from bowtally.ui.views.archers_view import ArcherDialog
    bow = md.list_bow_classes()[0]
    archer = md.save_archer({"first_name": "Bernd", "last_name": "Bogen", "club": "BSC Ulm",
                             "pass_number": "4711", "active": True,
                             "default_bow_class_id": bow.id})
    dialog = ArcherDialog(archer)
    assert dialog._header._name.text() == "Bernd Bogen"
    assert dialog._header._sub.text() == "Passnummer 4711 · BSC Ulm"
    assert _chips(dialog) == ["Aktiv", bow.name]
    dialog.form.fields["active"].set_value(False)
    dialog.form.fields["first_name"].set_value("Berta")
    assert dialog._header._name.text() == "Berta Bogen" and _chips(dialog)[0] == "Inaktiv"
    assert ArcherDialog()._header._name.text() == "Neuer Schütze"


def test_header_sits_fixed_above_the_scrolling_body_in_every_dialog():
    from bowtally.ui.views.archers_view import ArcherDialog
    from bowtally.ui.views.bow_classes_view import BowClassDialog
    from bowtally.ui.views.inventory_view import InventoryItemDialog
    from bowtally.ui.views.members_view import MemberDialog
    from bowtally.ui.views.rules_view import ScoringRuleDialog
    for dialog in (ArcherDialog(), BowClassDialog(), ScoringRuleDialog(), InventoryItemDialog(),
                   MemberDialog()):
        lay = dialog.layout()
        index = lay.indexOf(dialog._header)
        assert index >= 0, type(dialog).__name__
        body = lay.itemAt(index + 1).widget()        # the card is directly followed by the body
        assert body is dialog._scroll or isinstance(body, QTabWidget), type(dialog).__name__
        assert dialog._default_size[1] > 0


def test_bow_class_header():
    from bowtally.ui.views.bow_classes_view import BowClassDialog
    builtin = next(b for b in md.list_bow_classes() if b.is_builtin)
    dialog = BowClassDialog(builtin)
    assert dialog._header._name.text() == builtin.name and _chips(dialog) == ["Standard"]
    assert builtin.abbreviation in dialog._header._sub.text()
    new = BowClassDialog()
    assert new._header._name.text() == "Neue Bogenklasse" and _chips(new) == ["Benutzerdefiniert"]
    new.form.fields["name"].set_value("Langbogen")
    new.form.fields["abbreviation"].set_value("LB")
    new.form.fields["age_group"].set_value("Senioren")
    assert new._header._name.text() == "Langbogen"
    assert new._header._sub.text() == "Kürzel LB · Senioren"


def test_rule_header_lists_discipline_and_enabled_options():
    from bowtally.ui.views.rules_view import ScoringRuleDialog
    rule = sc.list_rules()[0]
    dialog = ScoringRuleDialog(rule)
    zones = len(rule.ring_values)
    assert dialog._header._name.text() == rule.name
    assert dialog._header._sub.text().endswith(f"{zones} {'Zone' if zones == 1 else 'Zonen'}")
    assert _chips(dialog)[:2] == ["Standard", "3D-Parcours"]
    new = ScoringRuleDialog()
    assert new._header._name.text() == "Neues Regelwerk" and "Benutzerdefiniert" in _chips(new)
    new._fields()["allow_retry_shot"].set_value(True)
    new._fields()["shoot_off"].set_value(True)
    assert {"Nachschuss", "Stechen"} <= set(_chips(new))
    new._fields()["max_shots_per_target"].set_value(2)
    assert new._header._sub.text().startswith("2 Schüsse je Scheibe")


def test_inventory_header_shows_category_total_and_flags():
    from bowtally.ui.views.inventory_view import InventoryItemDialog
    category = inv.save_category("Ziele")
    item = inv.save_item({"name": "Wildschwein", "category_id": category.id, "size": "groß",
                          "unit_price": 120, "quantity": 3, "use_in_course": True,
                          "active": True})
    dialog = InventoryItemDialog(item)
    assert dialog._header._name.text() == "Wildschwein"
    assert dialog._header._sub.text() == "groß · 3 × 120,00 € = 360,00 €"
    assert _chips(dialog) == ["Aktiv", "Ziele", "Parcoursplanung"]
    dialog.form.fields["quantity"].set_value(5)
    dialog.form.fields["active"].set_value(False)
    assert dialog._header._sub.text().endswith("= 600,00 €") and _chips(dialog)[0] == "Inaktiv"
    assert InventoryItemDialog()._header._name.text() == "Neuer Artikel"


def test_icon_avatar_keeps_one_colour_while_the_title_changes():
    from bowtally.ui.components.avatar import InitialsAvatar
    avatar = InitialsAvatar("A", icon="rules")
    avatar.resize(56, 56)
    before = avatar.grab().toImage().pixelColor(28, 6)
    avatar.set_name("Ganz anderer Titel")
    assert avatar.grab().toImage().pixelColor(28, 6) == before


def test_bind_tab_icons_sets_and_recolours_icons_and_survives_widget_destruction(monkeypatch):
    """Unit test of theme.bind_tab_icons in isolation (a plain QTabWidget), not through the
    heavy, app-lifetime views that use it (TournamentDetail, CoursePage, RulesView): those are
    built once per MainWindow and never destroyed before process exit, so repeatedly
    constructing-and-destroying them here (hundreds of nested child widgets, each with its own
    theme.notifier.changed connection) was exercising a usage pattern they were never designed
    for. Uses a private stand-in for theme.notifier: the real one accumulates a connection from
    every widget any test ever builds (each bound-method connection is auto-disconnected on
    destruction, but only when its receiver dies; it never goes away while the test suite keeps
    running), and this test's repeated emit() of it - more in one function than any other test in
    the suite fires - was what turned a pre-existing, unrelated crash (fixed above, in
    results_view.py) from latent into reproducible."""
    from bowtally.ui import theme
    private_notifier = theme._Notifier()
    monkeypatch.setattr(theme, "notifier", private_notifier)
    monkeypatch.setattr(theme, "_current", theme.tokens())          # current() is a stable dict
    tabs = QTabWidget()
    tabs.addTab(QWidget(), "A")
    tabs.addTab(QWidget(), "B")
    theme.bind_tab_icons(tabs, ["users", "file"])
    assert tabs.iconSize().width() == 16
    assert all(not tabs.tabIcon(i).isNull() for i in range(tabs.count()))
    before = tabs.tabIcon(0).pixmap(16, 16).toImage()
    monkeypatch.setitem(theme.current(), "text", "#ff00ff")        # as after a switch of the theme
    private_notifier.changed.emit()
    assert tabs.tabIcon(0).pixmap(16, 16).toImage() != before
    tabs.deleteLater()
    del tabs
    private_notifier.changed.emit()                                 # must not crash / leak forever


def test_tournament_course_and_rules_tab_bars_have_icons():
    """Smoke test: these three use theme.bind_tab_icons (verified in isolation above); here only
    that each of their tab bars actually got icons. No manual theme.notifier.changed.emit() here
    and no explicit teardown - same as how every other test in this suite already constructs and
    lets go of these views."""
    from bowtally.ui.views.course_view import CoursePage
    from bowtally.ui.views.rules_view import RulesView
    from bowtally.ui.views.tournaments_view import TournamentDetail, TABS
    detail, course, rules = TournamentDetail(), CoursePage(), RulesView()
    assert detail.tabs.count() == len(TABS)
    for tabs in (detail.tabs, course, rules.findChild(QTabWidget)):
        assert tabs.count() >= 2 and all(not tabs.tabIcon(i).isNull() for i in range(tabs.count()))


def test_results_tabs_have_icons(tmp_path):
    from bowtally.ui.views.results_view import ResultsView
    view = ResultsView()
    assert view.tabs.iconSize().width() == 16
