# -*- coding: utf-8 -*-
"""Textauszeichnung der mehrzeiligen Felder: Konverter, Editor und die Ausgabekanäle."""
import os
from datetime import date

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from bowtally.services import markup


@pytest.mark.parametrize("src, html", [
    ("**fett** und *kursiv* und __weg__", "<b>fett</b> und <i>kursiv</i> und <u>weg</u>"),
    ("2 * 3 = 6 und a * b", "2 * 3 = 6 und a * b"),            # lone stars stay text
    ("***beides*** **offen", "<b><i>beides</i></b> **offen"),
    ("**__a__** & <x>", "<b><u>a</u></b> &amp; &lt;x&gt;"),
    ("- eins\n- zwei\n1. a\n2. b\n\nText", "&bull; eins<br>&bull; zwei<br>1. a<br>2. b<br><br>Text"),
])
def test_to_html(src, html):
    assert markup.to_html(src) == html


def test_other_channels():
    src = "**fett** *k* __u__\n- x\n5. y"
    assert markup.to_whatsapp(src) == "*fett* _k_ u\n• x\n1. y"     # no WhatsApp underline marker
    assert markup.to_reportlab(src) == "<b>fett</b> <i>k</i> <u>u</u><br/>• x<br/>1. y"
    assert markup.to_plain(src) == "fett k u\n• x\n1. y"
    assert markup.unlist("- a") == "a" and markup.unlist("1.5 kg") == "1.5 kg"


@pytest.mark.parametrize("text", [
    "Zeile 1\nZeile 2\n\nAbsatz 2", "1. Platz: 20 €\n2. Platz: 10 €", "a_b * c # d",
    "- eins\n- **zwei**\n1. x\n2. y\nText", "**fett** *kursiv* __weg__ ***bk***", "", "  eingerückt",
])
def test_editor_round_trip_keeps_the_text(text):
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from bowtally.ui.components.markdown_edit import MarkdownEdit
    edit = MarkdownEdit(text)
    assert edit.toPlainText() == text


def test_editor_toolbar_writes_markup():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from bowtally.ui.components.markdown_edit import MarkdownEdit
    edit = MarkdownEdit()
    edit._toggle("b")
    edit.insertPlainText("fett")
    edit._toggle("b")
    edit.insertPlainText(" normal")
    edit._list("ul")
    assert edit.toPlainText() == "- **fett** normal" and edit._buttons["ul"].isChecked()
    edit._list("ul")
    assert edit.toPlainText() == "**fett** normal"
    edit.setReadOnly(True)
    assert not edit._bar.isVisibleTo(edit)


def test_announcement_and_rules_pdf_render_bold_text(tmp_path):
    from bowtally.database import engine
    from bowtally.reports.announcement import generate_announcement_pdf
    from bowtally.reports.rules_pdf import build_rules_pdf
    from bowtally.services import master_data_service as md, scoring_service as sc
    from bowtally.services import settings_service as ss, tournament_service as ts
    engine.init_database(f"sqlite:///{(tmp_path / 'm.db').as_posix()}")
    ss.set_value(ss.KEY_TOURNAMENT_RULES_TEXT, "Regel **eins**\n\n- *zwei*")
    ss.set_value(ss.KEY_PARTICIPATION_TERMS_TEXT, "- Nur mit **Helm**")
    rule = sc.save_rule({"name": "R", "ring_values": [{"zone": "Z", "points": 5}],
                         "max_shots_per_target": 1})
    t = ts.save_tournament({"name": "T", "date": date(2030, 1, 1), "num_targets": 2,
                            "scoring_rule_id": rule.id, "additional_info": "Hallo **Welt**\n\nBis *bald*",
                            "legal_notes": "- **Eigene** Gefahr\nKein __Zuschauer__",
                            "notes": "Festes **Schuhwerk**"}, [md.list_bow_classes()[0].id])
    data = generate_announcement_pdf(t.id, tmp_path / "a.pdf").read_bytes()
    assert data.startswith(b"%PDF") and b"OpenSans-Bold" in data and b"OpenSans-Italic" in data
    assert build_rules_pdf(path=tmp_path / "r.pdf").read_bytes().startswith(b"%PDF")


def test_links_and_pictures(tmp_path, monkeypatch):
    from bowtally import config
    from PySide6.QtGui import QColor, QImage
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    monkeypatch.setattr(config, "APP_DATA_DIR", tmp_path)
    from bowtally.ui.components.markdown_edit import MarkdownEdit, store_image
    img = QImage(900, 300, QImage.Format.Format_RGB32)
    img.fill(QColor("red"))
    img.save(str(tmp_path / "shot.png"))
    name = store_image(tmp_path / "shot.png")
    src = f"Siehe [Seite](https://x.de) und **[fett](https://y)**\n![Foto]({name})\n2 * 3"
    assert MarkdownEdit(src).toPlainText() == src                       # editor round trip
    assert markup.to_html(src).startswith('Siehe <a href="https://x.de">Seite</a> und <b><a href="https://y">fett</a></b><br><img src="file:///')
    assert 'width="560" height="187"' in markup.to_html(src) and "data:image/png;base64," in markup.to_html(src, embed_images=True)
    assert '<img src="' in markup.to_reportlab(src) and 'valign="top"/>' in markup.to_reportlab(src)
    assert markup.to_whatsapp(src) == "Siehe Seite (https://x.de) und *fett (https://y)*\nFoto\n2 * 3"
    assert markup.to_plain("[https://z](https://z)") == "https://z"
    assert markup.to_html("![x](fehlt.png)") == "x"                     # missing file: alt text only


def test_pasted_screenshot_is_stored_as_picture(tmp_path, monkeypatch):
    from bowtally import config
    from PySide6.QtCore import QMimeData
    from PySide6.QtGui import QColor, QImage
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    monkeypatch.setattr(config, "APP_DATA_DIR", tmp_path)
    from bowtally.ui.components.markdown_edit import MarkdownEdit
    img = QImage(40, 20, QImage.Format.Format_RGB32)
    img.fill(QColor("blue"))
    mime = QMimeData()
    mime.setImageData(img)
    edit = MarkdownEdit("")
    edit.insertFromMimeData(mime)
    text = edit.toPlainText()
    assert text.startswith("![](") and text.endswith("_screenshot.png)")
    assert (tmp_path / "text_images" / text[4:-1]).is_file()


def test_exports_carry_formatting_as_rich_text_or_plain(tmp_path):
    from openpyxl import load_workbook
    from bowtally.io import exporter
    sheets = [("Notizen", ["Feld", "Wert"], [["Notizen", "Hallo **Welt**\n- *eins*"], ["x", 5]])]
    for ext in (".xlsx", ".csv", ".ods"):
        exporter.write_sheets(tmp_path / f"t{ext}", sheets)
    cell = load_workbook(tmp_path / "t.xlsx", rich_text=True).active["B2"].value
    assert str(cell) == "Hallo Welt\n• eins" and cell[1].font.b and cell[3].font.i
    assert "Hallo Welt" in (tmp_path / "t.csv").read_text(encoding="utf-8-sig") and "**" not in (tmp_path / "t.csv").read_text(encoding="utf-8-sig")
