# -*- coding: utf-8 -*-
"""Mitgliederliste als PDF (gleiche Datenschutzgrenze wie der Tabellen-Export:
keine Bank-, Beitrags- oder Sportdaten, kein Geburtstag)."""
import re
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from bowtally import config
from bowtally.reports import templates as tpl
from bowtally.services import member_service as ms
from bowtally.services import settings_service as ss

HEADERS = ["Nr.", "Name", "Ort", "E-Mail", "Telefon", "Status", "Mitgliedsart", "Abteilung",
           "Mitglied seit", "Helfer"]
COL_WIDTHS = [14 * mm, 52 * mm, 30 * mm, 55 * mm, 28 * mm, 22 * mm, 26 * mm, 24 * mm, 22 * mm,
              14 * mm]


def member_list_path() -> Path:
    club = re.sub(r"[^\w-]+", "_", ss.get_club_profile().get("club_name") or "").strip("_")
    return config.export_dir() / "_".join(filter(None, [
        "Mitgliederliste", club, f"{datetime.now():%Y%m%d_%H%M%S}.pdf"]))


def build_member_list(members: list, path: str | Path | None = None) -> Path:
    """One row per member; `members` comes from the view, so the list follows its filter."""
    path = Path(path) if path else member_list_path()
    settings = ss.get_all()
    club = ss.get_club_profile()
    primary = colors.HexColor(settings.get(ss.KEY_PRINT_COLOR_PRIMARY) or "#00357D")
    border = colors.HexColor(settings.get(ss.KEY_PRINT_COLOR_BORDER) or "#D0D7E0")
    font, bold = tpl.register_fonts([settings.get(ss.KEY_FONT_FAMILY) or "Open Sans",
                                     "Segoe UI", "Arial"])
    title_style = ParagraphStyle("t", fontName=bold, fontSize=15, leading=19, textColor=primary)
    sub_style = ParagraphStyle("s", fontName=font, fontSize=9, leading=12)
    cell_style = ParagraphStyle("c", fontName=font, fontSize=8, leading=10)
    fmt = lambda d: f"{d:%d.%m.%Y}" if d else ""  # noqa: E731
    rows = [HEADERS]
    for m in members:
        rows.append([Paragraph(str(value or ""), cell_style) for value in (
            m.member_number, m.full_name, m.city, m.email, m.phone, ms.member_status(m),
            m.membership_type, m.department, fmt(m.member_since),
            "Ja" if m.is_tournament_helper else "")])
    pagesize = tpl.page_size("A4", "landscape")
    table = Table(rows, colWidths=COL_WIDTHS, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), bold), ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("BACKGROUND", (0, 0), (-1, 0), primary), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, border),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 1), (-1, -1), 5), ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
    ]))
    doc = SimpleDocTemplate(str(path), pagesize=pagesize, leftMargin=tpl.MARGIN_LEFT,
                            rightMargin=tpl.MARGIN_RIGHT, topMargin=tpl.MARGIN_TOP,
                            bottomMargin=tpl.MARGIN_BOTTOM, title="Mitgliederliste",
                            creator="BowTally")
    doc.build([Paragraph(" – ".join(filter(None, ["Mitgliederliste", club.get("club_name")])),
                         title_style),
               Paragraph(f"{len(members)} Mitglieder · erstellt {datetime.now():%d.%m.%Y %H:%M}",
                         sub_style),
               Spacer(1, 5 * mm), table], canvasmaker=tpl.WatermarkCanvas)
    return path
