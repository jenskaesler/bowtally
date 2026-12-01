# -*- coding: utf-8 -*-
from datetime import date

import pytest

pytest.importorskip("PySide6")

from bowtally import config
from bowtally.database import engine
from bowtally.services import member_service as ms


@pytest.fixture(autouse=True)
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "APP_DATA_DIR", tmp_path / "appdata")
    engine.init_database(f"sqlite:///{(tmp_path / 'd.db').as_posix()}")


@pytest.fixture
def app(monkeypatch):
    from PySide6.QtWidgets import QApplication
    from bowtally.ui.components import files_panel
    from bowtally.ui.views import members_view
    app = QApplication.instance() or QApplication([])
    app.errors = []     # a real error dialog is modal and would hang the test
    for module in (members_view, files_panel):
        monkeypatch.setattr(module, "show_error", lambda _parent, exc, *_: app.errors.append(exc))
    return app


def _dialog(record=None):
    from bowtally.ui.views.members_view import MemberDialog
    return MemberDialog(record)


def _member(**extra):
    return ms.create_member({"member_number": "1", "first_name": "Anna", "last_name": "Alt", **extra})


def test_consent_date_is_writable_with_today_and_read_only_again(app):
    dialog = _dialog()
    field = dialog._field("consent_date")
    assert field.widget.isReadOnly() and not field.isHidden()      # always there
    dialog._field("consent_given").set_value(True)
    assert not field.widget.isReadOnly() and field.value() == date.today()
    dialog._field("consent_given").set_value(False)
    assert field.widget.isReadOnly() and field.value() is None
    assert not field.widget._cal_action.isEnabled()                 # calendar button is off too


def test_existing_consent_date_is_kept_and_shown(app):
    dialog = _dialog(_member(consent_given=True, consent_date=date(2025, 1, 2)))
    field = dialog._field("consent_date")
    assert not field.widget.isReadOnly() and field.value() == date(2025, 1, 2)


def test_consent_fields_sit_above_the_mail_info_and_helper_is_renamed(app):
    dialog = _dialog()
    privacy = dialog._form_of("consent_date")
    order = list(privacy.fields)
    assert order.index("consent_given") < order.index("consent_date")
    assert dialog._field("is_tournament_helper").widget.text() == "Helfer"


def test_functions_and_helper_history_share_one_tab_hidden_without_either_role(app):
    from PySide6.QtWidgets import QGroupBox
    dialog = _dialog(_member())
    tabs = dialog._tabs
    names = [tabs.tabText(i) for i in range(tabs.count())]
    assert names == ["Stammdaten", "Bankverbindung", "Mitgliedschaft", "Beitrag", "Sport",
                     "Funktionen und Helfer", "Dokumente", "Notizen"]
    idx = names.index("Funktionen und Helfer")
    page = tabs.widget(idx)
    assert [page.layout().itemAt(i).widget().title() for i in range(2)] == [
        "Funktionen", "Helferhistorie"]                                # functions on top
    assert all(isinstance(page.layout().itemAt(i).widget(), QGroupBox) for i in range(2))
    # neither role set: tab and both boxes are hidden, buttons are off
    assert not tabs.isTabVisible(idx)
    assert dialog._fn_box.isHidden() and dialog._hist_box.isHidden()
    assert not dialog._btn_add_entry.isEnabled() and not dialog._btn_fn_add.isEnabled()
    dialog._field("is_tournament_helper").set_value(True)
    assert tabs.isTabVisible(idx)
    assert not dialog._hist_box.isHidden() and dialog._fn_box.isHidden()
    assert dialog._btn_add_entry.isEnabled() and not dialog._btn_fn_add.isEnabled()
    dialog._field("additional_function").set_value(True)
    assert not dialog._fn_box.isHidden() and dialog._btn_fn_add.isEnabled()
    dialog._field("is_tournament_helper").set_value(False)
    assert tabs.isTabVisible(idx)                                      # function still on
    assert dialog._hist_box.isHidden() and not dialog._btn_add_entry.isEnabled()
    assert not dialog._fn_box.isHidden() and dialog._btn_fn_add.isEnabled()
    dialog._field("additional_function").set_value(False)
    assert not tabs.isTabVisible(idx)                                  # both off again
    both = _dialog(_member(member_number="2", is_tournament_helper=True, additional_function=True))
    both_idx = [both._tabs.tabText(i) for i in range(both._tabs.count())].index("Funktionen und Helfer")
    assert both._tabs.isTabVisible(both_idx)
    assert not both._fn_box.isHidden() and not both._hist_box.isHidden()
    assert both._btn_add_entry.isEnabled() and both._btn_fn_add.isEnabled()


def test_roles_box_sits_in_the_left_column_with_the_new_checkbox(app):
    dialog = _dialog()
    grid = dialog._form_pages[dialog._form_of("is_tournament_helper")].layout()
    assert grid.itemAtPosition(2, 0).widget().title() == "Rollen"
    assert grid.itemAtPosition(2, 1) is None
    assert dialog._field("additional_function").widget.text() == "Zusatzfunktion"
    dialog._field("member_number").set_value("9")
    dialog._field("first_name").set_value("Zora")
    dialog._field("last_name").set_value("Zusatz")
    dialog._field("additional_function").set_value(True)
    assert dialog._do_save() and ms.get_member(dialog.saved_id).additional_function


def test_notes_live_in_their_own_tab_and_are_saved(app):
    dialog = _dialog()
    assert "notes" not in dialog.form.fields and "notes" in dialog.notes_form.fields
    for key, value in (("member_number", "7"), ("first_name", "Bernd"), ("last_name", "Bau")):
        dialog._field(key).set_value(value)
    dialog.notes_form.fields["notes"].set_value("Wichtig")
    assert dialog._is_dirty() and dialog._do_save()
    assert ms.get_member(dialog.saved_id).notes == "Wichtig"


def test_notes_field_takes_half_of_the_tab_height(app):
    dialog = _dialog()
    dialog.show()
    tabs = dialog._tabs
    tabs.setCurrentIndex(next(i for i in range(tabs.count()) if tabs.tabText(i) == "Notizen"))
    app.processEvents()
    notes = dialog.notes_form.fields["notes"].widget
    ratio = notes.height() / tabs.currentWidget().height()
    assert 0.45 < ratio < 0.55
    dialog.close()


def test_history_entry_dialog_links_a_tournament_and_prefills(app):
    from bowtally.ui.views.members_view import _HistoryEntryDialog
    from bowtally.services import master_data_service as md, scoring_service as sc
    from bowtally.services import tournament_service as ts
    rule = next(r for r in sc.list_rules() if r.name.startswith("IBO"))
    tid = ts.save_tournament({"name": "Frühjahrscup", "date": date(2026, 5, 1), "num_targets": 1,
                              "scoring_rule_id": rule.id}, [md.list_bow_classes()[0].id]).id
    member = _member()
    dialog = _HistoryEntryDialog(member.id)
    dialog.form.fields["tournament_id"].widget.setCurrentIndex(1)   # fires the prefill
    values = dialog.form.values()
    assert values["tournament_id"] == tid
    assert values["tournament_name"] == "Frühjahrscup" and values["date"] == date(2026, 5, 1)
    assert dialog._do_save()
    assert ms.list_history(member.id)[0].tournament_id == tid


def test_files_can_be_added_and_removed_for_a_saved_member(app, tmp_path, monkeypatch):
    from PySide6.QtWidgets import QFileDialog
    from bowtally.ui.components.confirm_dialog import ConfirmDialog
    member = _member()
    source = tmp_path / "Antrag.pdf"
    source.write_bytes(b"pdf")
    monkeypatch.setattr(QFileDialog, "getOpenFileNames", staticmethod(lambda *a, **k: ([str(source)], "")))
    monkeypatch.setattr(ConfirmDialog, "ask", staticmethod(lambda *a, **k: True))
    dialog = _dialog(member)

    dialog._files_panel.add_files()
    assert dialog._files_panel.table.rowCount() == 1
    assert dialog._files_panel.table.item(0, 0).text() == "Antrag.pdf"
    stored = ms.list_member_files(member.id)[0]
    assert ms.member_file_path(stored).read_bytes() == b"pdf"

    dialog._files_panel.table.selectRow(0)
    dialog._files_panel.remove_file()
    assert dialog._files_panel.table.rowCount() == 0 and ms.list_member_files(member.id) == []
    assert app.errors == []


def test_new_member_gets_a_hint_instead_of_the_file_list(app):
    assert _dialog()._files_panel.table is None


def test_notes_have_the_label_above_and_use_the_full_width(app):
    from PySide6.QtWidgets import QFormLayout
    dialog = _dialog()
    assert dialog.notes_form._lay.rowWrapPolicy() == QFormLayout.RowWrapPolicy.WrapAllRows


def test_list_headers_in_the_dialog_are_left_aligned(app):
    from PySide6.QtCore import Qt
    dialog = _dialog(_member())
    for table in (dialog._files_panel.table, dialog._history):
        assert table.horizontalHeader().defaultAlignment() & Qt.AlignmentFlag.AlignLeft


def test_header_card_and_fee_exemption_follow_the_fields(app):
    from bowtally.ui.components.status_chip import StatusChip
    m = _member(first_name="Anna", last_name="Alt", city="Ulm", membership_type="Vollmitglied",
                is_tournament_helper=True)
    ms.add_function(m.id, {"function": "Kassierer"})
    dialog = _dialog(m)
    chips = [c.text().replace("●  ", "") for c in dialog._header.findChildren(StatusChip)]
    assert chips == ["Aktiv", "Vollmitglied", "Beitrag offen", "Turnierhelfer", "Kassierer"]
    assert dialog._header._name.text() == "Anna Alt" and "Ulm" in dialog._header._sub.text()
    reason = dialog._field("fee_exempt_reason")
    assert reason.widget.isReadOnly() and not reason.isHidden()
    dialog._field("fee_exempt").set_value(True)
    assert not reason.widget.isReadOnly()
    reason.set_value("Ehrenamt")
    dialog._field("fee_exempt").set_value(False)
    assert reason.widget.isReadOnly() and not reason.value()          # no reason without exemption
    dialog._field("fee_exempt").set_value(True)
    dialog._field("membership_status").set_value("ruhend")
    assert dialog._is_dirty()
    assert dialog._header.findChildren(StatusChip)[0].text().endswith("Ruhend")
    dialog._do_save()
    saved = ms.get_member(m.id)
    assert saved.membership_status == "ruhend" and saved.fee_exempt and saved.active


def test_boxed_tabs_have_no_duplicate_fields_and_follow_the_club_profile(app):
    from bowtally.services import settings_service as ss
    ss.save_club_profile({"federation": "BSSB", "club_number": "4711"})
    dialog = _dialog(_member(association_name="alt", association_member_number="1"))
    keys = [k for form in dialog._all_forms for k in form.fields]
    assert len(keys) == len(set(keys))                     # every field exists exactly once
    assert "active" not in keys                            # status drives it, no second switch
    assert dialog._field("association_name").value() == "BSSB"      # club profile wins
    assert dialog._field("association_member_number").value() == "4711"
    assert dialog._field("association_name").widget.isReadOnly()
    assert dialog._field("member_since") in dialog.membership_form.fields.values()
    departments = dialog._field("department").widget
    assert [departments.itemText(i) for i in range(departments.count())] == ["Bogen", "Luftgewehr",
                                                                            "Blasrohr"]
    assert departments.isEditable()
    dual = dialog._field("dual_membership_note").widget
    assert [dual.itemText(i) for i in range(dual.count())] == ["", "Erstverein", "Zweitverein"]
    dialog._field("member_since").set_value(date(2019, 3, 1))
    assert "Mitglied seit 01.03.2019" in dialog._header._sub.text()
    assert dialog._do_save()
    saved = ms.get_member(dialog.saved_id)
    assert saved.association_name == "BSSB" and saved.member_since == date(2019, 3, 1)


def test_member_list_pdf_has_no_bank_or_fee_data(app, tmp_path):
    from bowtally.reports.member_list import build_member_list
    m = _member(city="Ulm", iban="DE89370400440532013000", fee_amount=48,
                membership_type="Vollmitglied", department="Bogen")
    path = build_member_list([ms.get_member(m.id)], tmp_path / "liste.pdf")
    data = path.read_bytes()
    assert data.startswith(b"%PDF") and b"Mitgliederliste" in data
    assert b"0532013000" not in data and b"48,00" not in data


def test_fee_group_fills_the_amount_and_payments_drive_the_status(app):
    from bowtally.ui.components.status_chip import StatusChip
    ms.save_fee_group("Erwachsene", 48)
    ms.save_fee_group("Jugend", 24)
    m = _member(fee_group="Alt", fee_amount=10)
    dialog = _dialog(m)
    combo = dialog._field("fee_group").widget
    assert combo.currentText() == "Alt"                       # a deleted group keeps its name
    combo.setCurrentText("Jugend")
    assert dialog._field("fee_amount").value() == 10.0       # an own amount is not overwritten
    assert dialog._fee_reset.isEnabled() and "24,00 €" in dialog._fee_reset.toolTip()
    dialog._field("fee_amount").set_value(24.0)
    assert not dialog._fee_reset.isEnabled()
    assert "address_extra" in dialog._form_of("street").fields
    ms.add_payment(m.id, {"date": date(2026, 1, 5), "amount": 24, "status": "bezahlt"})
    ms.add_payment(m.id, {"date": date(2026, 7, 1), "amount": 24, "status": "Rückstand"})
    dialog._reload_payments()
    assert dialog._payments.rowCount() == 2
    chips = [c.text().replace("●  ", "") for c in dialog._header.findChildren(StatusChip)]
    assert "Beitrag Rückstand" in chips
    assert dialog._do_save()
    saved = ms.get_member(m.id)
    assert saved.fee_group == "Jugend" and float(saved.fee_amount) == 24.0
    assert saved.payment_status == "Rückstand" and saved.last_payment_date == date(2026, 1, 5)


def test_group_pick_takes_amount_and_interval_unless_the_member_deviates(app):
    ms.save_fee_group("Erwachsene", 48, interval="jährlich")
    ms.save_fee_group("Jugend", 24, interval="halbjährlich")
    dialog = _dialog()
    combo = dialog._field("fee_group").widget
    combo.setCurrentText("Erwachsene")
    assert dialog._field("fee_amount").value() == 48.0
    assert dialog._field("payment_interval").value() == "jährlich"
    combo.setCurrentText("Jugend")                            # still the previous group's values
    assert dialog._field("fee_amount").value() == 24.0
    assert dialog._field("payment_interval").value() == "halbjährlich"
    dialog._field("fee_amount").set_value(20.0)               # own amount now
    combo.setCurrentText("Erwachsene")
    assert dialog._field("fee_amount").value() == 20.0
    assert dialog._fee_reset.isEnabled() and "48,00 €" in dialog._fee_reset.toolTip()
    dialog._fee_reset.click()                                  # back to the group's amount
    assert dialog._field("fee_amount").value() == 48.0 and not dialog._fee_reset.isEnabled()


def test_members_view_filters_by_payment_status_and_creates_due_payments(app):
    from bowtally.ui.views.members_view import MembersView
    ms.save_fee_group("Erwachsene", 48, interval="jährlich")
    a = _member(member_number="1", fee_amount=48, payment_interval="jährlich")
    _member(member_number="2", first_name="B", fee_amount=48, fee_exempt=True)
    view = MembersView()
    view.refresh()
    assert view.table.row_count() == 2
    view._payment_filter.setCurrentIndex(view._payment_filter.findData("Rückstand"))
    assert view.table.row_count() == 0
    ms.add_payment(a.id, {"date": date(2026, 1, 5), "amount": 48, "status": "Rückstand"})
    view.refresh()
    assert view.table.row_count() == 1


def test_boxes_side_by_side_have_the_same_height_and_the_checkbox_row_has_normal_spacing(app):
    dialog = _dialog(_member())
    dialog.resize(1160, 900)
    dialog.show()
    for page in {dialog._form_pages[f] for f in dialog._all_forms if f in dialog._form_pages}:
        grid = page.layout()
        if not hasattr(grid, "itemAtPosition"):
            continue
        dialog._tabs.setCurrentWidget(page)
        app.processEvents()
        for row in range(grid.rowCount()):
            left, right = grid.itemAtPosition(row, 0), grid.itemAtPosition(row, 1)
            if left and right and left.widget() is not right.widget():
                assert left.widget().height() == right.widget().height(),                     (dialog._tabs.tabText(dialog._tabs.currentIndex()), row)
    dialog._tabs.setCurrentWidget(dialog._form_pages[dialog._form_of("fee_exempt")])
    app.processEvents()
    amount, exempt = dialog._field("fee_amount"), dialog._field("fee_exempt")
    group = dialog._field("fee_group")
    gap = lambda upper, lower: lower.geometry().top() - upper.geometry().bottom()  # noqa: E731
    assert abs(gap(amount, exempt) - gap(group, amount)) <= 12      # no extra hint row in between


def test_member_dialog_default_size_is_large_and_has_a_new_size_key(app):
    from bowtally.ui.views.members_view import MemberDialog
    assert MemberDialog._default_size[0] >= 1100 and MemberDialog._size_name == "MemberDialog_v5"


def test_fixed_width_fee_field_is_left_aligned_with_the_others_despite_its_reset_button(app):
    dialog = _dialog(_member(fee_amount=48))
    dialog.show()
    dialog.resize(1240, 900)
    dialog._tabs.setCurrentWidget(dialog._form_pages[dialog._form_of("fee_exempt")])
    app.processEvents()
    x = lambda key: dialog._field(key).widget.mapTo(dialog, dialog._field(key).widget.rect().topLeft()).x()  # noqa: E731
    assert x("fee_amount") == x("fee_group") == x("fee_exempt_reason")


def test_header_shows_helper_hours_of_this_and_last_year_on_the_right(app):
    from PySide6.QtWidgets import QLabel
    year = date.today().year
    m = _member(is_tournament_helper=True)
    ms.add_history(m.id, {"tournament_name": "A", "date": date(year, 5, 1), "hours": 3.5})
    ms.add_history(m.id, {"tournament_name": "B", "date": date(year - 1, 9, 1), "hours": 2})
    ms.add_history(m.id, {"tournament_name": "C", "date": date(year - 2, 9, 1), "hours": 9})
    dialog = _dialog(m)
    stats = [lbl.text() for lbl in dialog._header.findChildren(QLabel, "profileHeaderStat")]
    captions = [lbl.text() for lbl in dialog._header.findChildren(QLabel, "pageSubtitle")
                if lbl.text().startswith("Helferstunden")]
    assert stats == ["3,5 Std.", "2,0 Std."]
    assert captions == [f"Helferstunden {year}", f"Helferstunden {year - 1}"]
    ms.add_history(m.id, {"tournament_name": "D", "date": date(year, 6, 1), "hours": 1.5})
    dialog._reload_history()                                         # a new entry updates the card
    assert [lbl.text() for lbl in dialog._header.findChildren(QLabel, "profileHeaderStat")] == [
        "5,0 Std.", "2,0 Std."]
    plain = _dialog(_member(member_number="2"))                     # no helper, no hours: no figures
    assert not plain._header.findChildren(QLabel, "profileHeaderStat")


def test_forms_with_several_tabs_have_an_icon_before_every_tab(app):
    from bowtally.services import master_data_service as md
    from bowtally.ui.views.archers_view import ArcherDialog
    from bowtally.ui.views.inventory_view import InventoryItemDialog
    from bowtally.ui.views.rules_view import ScoringRuleDialog
    archer = md.save_archer({"first_name": "A", "last_name": "B", "active": True})
    for dialog in (_dialog(_member(member_number="9")), ArcherDialog(archer), ArcherDialog(),
                   InventoryItemDialog(), ScoringRuleDialog()):
        tabs = dialog._tabs
        assert tabs.count() >= 2
        assert all(not tabs.tabIcon(i).isNull() for i in range(tabs.count())), type(dialog).__name__
