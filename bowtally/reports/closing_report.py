# -*- coding: utf-8 -*-
"""Turnierabschlussbericht als PDF: Ergebnisse, Preise, Teilnehmer/Gebühren, Helfer, Notiz."""
import re
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import joinedload

from bowtally import config
from bowtally.database.engine import session_scope
from bowtally.database.models import MemberHelperHistory
from bowtally.reports import templates as tpl
from bowtally.services import prize_service as ps
from bowtally.services import ranking_service as rs
from bowtally.services import settings_service as ss
from bowtally.services import tournament_service as ts
from bowtally.services.tournament_service import get_tournament


def _esc(text) -> str:
    return str(text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _path(tournament_id: int) -> Path:
    t = get_tournament(tournament_id)
    safe = re.sub(r"[^\w-]+", "_", t.name).strip("_") or "Turnier"
    return config.export_dir() / f"Abschlussbericht_{safe}_{datetime.now():%Y%m%d_%H%M%S}.pdf"


def _table(rows, widths, font, bold, primary, border) -> Table:
    table = Table(rows, colWidths=widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), font),
        ("FONTNAME", (0, 0), (-1, 0), bold),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), primary),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, border),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
    ]))
    return table


def _helper_rows(tournament_id: int) -> list[tuple[str, str, float | None]]:
    with session_scope() as s:
        history = (s.query(MemberHelperHistory)
                   .options(joinedload(MemberHelperHistory.member))
                   .filter_by(tournament_id=tournament_id)
                   .order_by(MemberHelperHistory.id).all())
        return [(f"{h.member.last_name or ''}, {h.member.first_name or ''}".strip(", "),
                 h.role or "", h.hours) for h in history]


def build_closing_report(tournament_id: int, path: str | Path | None = None) -> Path:
    path = Path(path) if path else _path(tournament_id)
    t = get_tournament(tournament_id)
    settings = ss.get_all()
    primary = colors.HexColor(settings.get(ss.KEY_PRINT_COLOR_PRIMARY) or "#00357D")
    border = colors.HexColor(settings.get(ss.KEY_PRINT_COLOR_BORDER) or "#D0D7E0")
    font, bold = tpl.register_fonts([settings.get(ss.KEY_FONT_FAMILY) or "Open Sans",
                                     "Segoe UI", "Arial"])
    pagesize = tpl.page_size("A4", "portrait")
    page_w = pagesize[0] - tpl.MARGIN_LEFT - tpl.MARGIN_RIGHT

    title_s = ParagraphStyle("t", fontName=bold, fontSize=16, leading=20, textColor=primary)
    sub_s = ParagraphStyle("s", fontName=font, fontSize=9, leading=12)
    head_s = ParagraphStyle("h", fontName=bold, fontSize=12, leading=16, textColor=primary,
                            spaceBefore=10, spaceAfter=4)
    body_s = ParagraphStyle("b", fontName=font, fontSize=9.5, leading=14)

    story = [Paragraph("Turnierabschlussbericht: " + _esc(t.name), title_s), Spacer(1, 2 * mm),
             Paragraph(f"{t.date:%d.%m.%Y}" + (f" · {_esc(t.location)}" if t.location else ""),
                      sub_s),
             Spacer(1, 6 * mm)]

    # ---- Teilnehmer & Gebühren
    stats = ts.get_tournament_stats(tournament_id)
    rev = ts.get_revenue_summary(tournament_id)
    story.append(Paragraph("Teilnehmer &amp; Gebühren", head_s))
    story.append(Paragraph(
        f"{stats.total} Teilnehmer gesamt · {stats.paid} bezahlt · {stats.unpaid} offen<br/>"
        f"Erwartete Gebühren: {rev.expected:.2f} € · Erhalten: {rev.received:.2f} € · "
        f"Offen: {rev.outstanding:.2f} €".replace(".", ","), body_s))

    # ---- Ergebnisse & Preise je Klasse
    ranking = rs.compute_ranking(tournament_id)
    prize_map: dict = {}
    for p in ps.list_prizes(tournament_id):
        prize_map.setdefault(p.bow_class_id, {})[p.rank] = p
    bow_classes = {bc.id: bc for bc in t.bow_classes}
    story.append(Paragraph("Ergebnisse &amp; Preise", head_s))
    if not any(ranking.values()):
        story.append(Paragraph("Keine Ergebnisse erfasst.", body_s))
    for bc_id, rows in ranking.items():
        if not rows:
            continue
        bc = bow_classes.get(bc_id)
        class_prizes = {**prize_map.get(None, {}), **prize_map.get(bc_id, {})}
        story.append(Paragraph(_esc(bc.name) if bc else "Allgemein", body_s))
        data = [["Platz", "Name", "Verein", "Punkte", "Preis"]]
        for r in rows:
            prize = class_prizes.get(r.rank)
            data.append([str(r.rank), r.name, r.club or "", str(r.total),
                        prize.name if prize else ""])
        story += [_table(data, [16 * mm, page_w - 136 * mm, 50 * mm, 20 * mm, 50 * mm],
                        font, bold, primary, border), Spacer(1, 6 * mm)]

    # ---- Helfer
    story.append(Paragraph("Helfer", head_s))
    helpers = _helper_rows(tournament_id)
    if helpers:
        data = [["Name", "Aufgabe", "Stunden"]]
        for name, role, hours in helpers:
            data.append([name, role, "" if hours is None else f"{hours:.1f}".replace(".", ",")])
        story.append(_table(data, [70 * mm, page_w - 110 * mm, 20 * mm], font, bold, primary,
                           border))
    else:
        story.append(Paragraph("Keine Helfer erfasst.", body_s))

    # ---- Abschlussnotiz
    note = (ts.get_checklist_state(tournament_id).get(ts.DEBRIEF_KEY) or "").strip()
    story.append(Paragraph("Nachbesprechung", head_s))
    story.append(Paragraph(_esc(note).replace("\n", "<br/>") if note else "Keine Notiz erfasst.",
                          body_s))

    doc = SimpleDocTemplate(str(path), pagesize=pagesize, leftMargin=tpl.MARGIN_LEFT,
                            rightMargin=tpl.MARGIN_RIGHT, topMargin=tpl.MARGIN_TOP,
                            bottomMargin=tpl.MARGIN_BOTTOM, title=t.name, creator="BowTally")
    doc.build(story, canvasmaker=tpl.WatermarkCanvas)
    return path
