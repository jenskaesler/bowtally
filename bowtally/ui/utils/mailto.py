# -*- coding: utf-8 -*-
"""Central mailto helper: build and open mailto URLs from app_settings templates."""
import base64
import email.policy
import mimetypes
import tempfile
import html
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from urllib.parse import quote

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices

from bowtally.io import exporter
from bowtally.services import markup
from bowtally.services import settings_service as ss
from bowtally.ui.components.toast import Toast


class _SafeDict(dict):
    """format_map helper that leaves unknown placeholders intact."""
    def __missing__(self, key):
        return "{" + key + "}"


def tournament_ctx(t, p=None) -> dict:
    """Build extra email context from tournament and optionally a participant."""
    ctx = {
        "ort": t.location or "",
        "iban": t.bank_iban or "",
        "anmeldefrist": f"{t.registration_deadline:%d.%m.%Y}" if t.registration_deadline else "",
        "checkin_start_time": t.checkin_start_time or "",
        "shooting_start_time": t.shooting_start_time or "",
        "bank_account_holder": t.bank_account_holder or "",
    }
    if p is not None:
        name = f"{p.archer.first_name} {p.archer.last_name}"
        cls = p.bow_class.name if p.bow_class else ""
        ref = (t.bank_reference_template or "").replace("{name}", name).replace(
            "{bow_class}", cls)
        ctx.update({
            "name": name,
            "first_name": p.archer.first_name or "",
            "last_name": p.archer.last_name or "",
            "startnummer": str(p.start_number) if p.start_number else "",
            "startgruppe": p.start_group or "",
            "startzeit": p.start_time or "",
            "verwendungszweck": ref,
        })
    return ctx


def _logo_data_uri(path: str | None) -> str:
    """Return the club logo as a data: URI, or "" if unset/unreadable."""
    if not path:
        return ""
    p = Path(path)
    if not p.is_file():
        return ""
    mime = mimetypes.guess_type(p.name)[0] or "image/png"
    try:
        return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"
    except OSError:
        return ""


def _logo_img_html(path: str | None) -> str:
    """The {logo} placeholder as an <img> tag for the HTML mail body, or "" if unset/unreadable."""
    uri = _logo_data_uri(path)
    return (f'<img src="{uri}" alt="Logo" style="max-width:200px;max-height:80px;height:auto;'
            'display:block;margin-top:10px">') if uri else ""


def _font_family() -> str:
    """Configured UI font, only if it is installed here; else "" (mail client default)."""
    from PySide6.QtGui import QFontDatabase
    family = ss.get(ss.KEY_FONT_FAMILY) or ""
    return family if family and QFontDatabase.hasFamily(family) else ""


MAIL_FONT_SIZE_PT = 10


def _html_body(template: str, ctx: dict, font: str) -> str:
    """HTML mail body: font size always 10 pt; the family gets fallbacks, the recipient may lack it.
    The markup applies to the template only; placeholder values are inserted as text, except
    {logo} which becomes the club logo <img> tag (an e-mail-only placeholder)."""
    logo_html = _logo_img_html(ss.get_club_profile().get("logo_path"))
    values = _SafeDict({**{k: html.escape(str(v)).replace("\n", "<br>") for k, v in ctx.items()},
                        "logo": logo_html})
    # non-ASCII as &#…; entities: Outlook shows umlauts right whatever charset it assumes
    inner = markup.to_html(template, embed_images=True).format_map(values).encode(
        "ascii", "xmlcharrefreplace").decode("ascii")
    family = f"font-family:'{font}','Segoe UI',Arial,sans-serif;" if font else ""
    return f'<div style="{family}font-size:{MAIL_FONT_SIZE_PT}pt">{inner}</div>'


def template_context(context: dict) -> "_SafeDict":
    """Placeholders available in every message template (club profile + `context`), shared by
    the e-mail and the WhatsApp templates. {logo} is e-mail-only: _html_body fills it in itself,
    so it is left unresolved here and dropped (empty) outside the HTML mail body."""
    profile = ss.get_club_profile()
    contact = " ".join(filter(None, [profile.get("first_board_fname"),
                                     profile.get("first_board_lname")]))
    full_name = context.get("name") or " ".join(
        filter(None, [context.get("first_name"), context.get("last_name")]))
    base = {
        "name": full_name,
        "first_name": context.get("first_name", ""),
        "last_name": context.get("last_name", ""),
        "vereinsname": profile.get("club_name") or "",
        "kontakt_name": contact,
        "kontakt_email": profile.get("email") or "",
        "kontakt_telefon": profile.get("phone") or "",
        "logo": "",
    }
    return _SafeDict({**base, **context})


def open_mailto(template_key: str, recipient_email: str | None, context: dict,
                parent=None, attachment: Path | list[Path] | None = None, bcc: str | None = None,
                as_draft: bool = False) -> None:
    """Open a mailto: URL built from app_settings template `template_key`.

    Loads `{template_key}_subject` and `{template_key}_body` from settings,
    replaces placeholders from `context`, and opens the system mail client.
    Shows warning toasts for missing email or unconfigured template.
    With `attachment`, mailto: cannot carry files, so an unsent .eml draft is opened instead.
    `bcc` is a comma-separated address list.
    `as_draft` opens the .eml draft even without attachment (mailto: URLs are limited to ~2000 chars).
    """
    if not recipient_email and not bcc:
        name = context.get("name") or context.get("first_name") or "Teilnehmer"
        Toast.show(parent, f"Keine E-Mail-Adresse für {name} hinterlegt", Toast.WARNING)
        return
    subj_raw = ss.get(f"{template_key}_subject")
    body_raw = ss.get(f"{template_key}_body")
    if not subj_raw and not body_raw:
        Toast.show(parent,
                   f"E-Mail-Vorlage \"{template_key}\" nicht konfiguriert. "
                   "Bitte unter Einstellungen > E-Mail-Vorlagen prüfen.",
                   Toast.WARNING)
        return
    ctx = template_context(context)
    subj = (subj_raw or "").format_map(ctx)
    if attachment or as_draft:
        msg = EmailMessage(policy=email.policy.SMTP)   # CRLF line ends, Outlook needs them
        msg["X-Unsent"] = "1"  # mail clients open the .eml as an editable draft
        if recipient_email:
            msg["To"] = recipient_email
        if bcc:
            msg["Bcc"] = bcc
        msg["Subject"] = subj
        # base64: quoted-printable left stray "=" in Outlook (soft line breaks in the long HTML line)
        msg.set_content(_html_body(body_raw or "", ctx, _font_family()), subtype="html", charset="utf-8",
                        cte="base64")
        for att in (attachment if isinstance(attachment, list) else [attachment] if attachment
                    else []):
            msg.add_attachment(Path(att).read_bytes(), maintype="application",
                               subtype="pdf", filename=Path(att).name)
        # shortcut: temp .eml files are not cleaned up, fine for a few KB-MB per mail
        name = context.get("turniername") or "Turnier"
        safe_name = "".join(ch for ch in name if ch.isalnum() or ch in (" ", "-", "_")).strip().replace(" ", "_") or "Turnier"
        ts_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = f"BowTally_Ankündigung_{safe_name}_{ts_str}_" if attachment else f"BowTally_Mail_{ts_str}_"
        with tempfile.NamedTemporaryFile(prefix=prefix, suffix=".eml", delete=False) as f:
            f.write(msg.as_bytes())
        exporter.open_file(f.name)
        return
    body = markup.to_plain(body_raw or "").format_map(ctx)     # mailto: carries plain text
    url = f"mailto:{quote(recipient_email or '')}?subject={quote(subj)}&body={quote(body)}"
    if bcc:
        url += f"&bcc={quote(bcc)}"
    QDesktopServices.openUrl(QUrl(url))