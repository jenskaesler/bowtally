# -*- coding: utf-8 -*-
"""Leichte Textauszeichnung der mehrzeiligen Felder (Markdown-Teilmenge, zeilenweise).

Inline: **fett**, *kursiv*, __unterstrichen__ (kombinierbar, z. B. ***fett kursiv***),
[Text](https://url) als Link, ![](datei.png) als Bild aus dem Ordner IMAGES_DIR.
Zeilen: "- " Aufzählung, "1. " Nummerierung; jede Zeile bleibt eine Zeile. Texte ohne
Auszeichnung sind unverändert gültig, deshalb kann jedes vorhandene Feld so gelesen werden.
"""
import base64
import html
import mimetypes
import re
from dataclasses import dataclass
from pathlib import Path

from bowtally import config

IMAGES_DIR = "text_images"        # below the app data folder; part of the backup
_LINK = r"!?\[[^\]]*\]\([^)\s]+\)"
_TOKEN = re.compile(rf"({_LINK}|\*\*\*|\*\*|\*|__)")
_LINK_PARTS = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")
_LIST = re.compile(r"^(?:(-|\*) |(\d+)\. )(?=\S)")
_MARK = {"b": "**", "i": "*", "u": "__"}
MAX_IMAGE_PX = 560                # display width of a picture in e-mail / dashboard


@dataclass(frozen=True)
class Span:
    text: str
    b: bool = False
    i: bool = False
    u: bool = False
    href: str = ""                # link target
    image: str = ""               # file name below IMAGES_DIR; text is the alt text


def image_path(name: str) -> Path:
    return config.APP_DATA_DIR / IMAGES_DIR / Path(name).name


def image_size(name: str, max_width: float) -> tuple[float, float] | None:
    """Width and height scaled to max_width (same unit), None if the file is unreadable."""
    try:
        from PIL import Image
        with Image.open(image_path(name)) as img:
            w, h = img.size
    except Exception:
        return None
    scale = min(1.0, max_width / w) if w else 1.0
    return w * scale, h * scale


@dataclass(frozen=True)
class Line:
    kind: str                  # "p" | "ul" | "ol"
    spans: tuple


def _closes_later(tokens: list[str], start: int, mark: str) -> bool:
    before = "".join(tokens[:start + 1])
    for j in range(start + 1, len(tokens)):
        if j % 2 and mark in tokens[j] and before and not before[-1].isspace():
            return True
        before += tokens[j]
    return False


def parse_inline(text: str) -> tuple:
    tokens = _TOKEN.split(text)
    state = {"b": False, "i": False, "u": False}
    spans = []

    def emit(s):
        if s:
            spans.append(Span(s, state["b"], state["i"], state["u"]))

    before = ""
    for idx, tok in enumerate(tokens):
        if idx % 2 == 0:
            emit(tok)
            before += tok
            continue
        link = _LINK_PARTS.fullmatch(tok)
        if link:
            bang, text, target = link.groups()
            spans.append(Span(text, state["b"], state["i"], state["u"],
                              **({"image": target} if bang else {"href": target})))
            before += tok
            continue
        after = "".join(tokens[idx + 1:])
        marks = ["u"] if tok == "__" else ["b"] if tok == "**" else ["i"] if tok == "*" else ["b", "i"]
        literal = ""
        for key in marks:
            if state[key]:
                if before and not before[-1].isspace():      # a closing marker touches the text
                    state[key] = False
                else:
                    literal += _MARK[key]
            elif after and not after[0].isspace() and _closes_later(tokens, idx, _MARK[key]):
                state[key] = True
            else:
                literal += _MARK[key]
        emit(literal)
        before += tok
    return tuple(spans)


def parse(text: str | None) -> list[Line]:
    lines = []
    for raw in (text or "").replace("\r\n", "\n").split("\n"):
        m = _LIST.match(raw)
        kind = "p" if not m else "ol" if m.group(2) else "ul"
        lines.append(Line(kind, parse_inline(raw[m.end():] if m else raw)))
    return lines


def unlist(text: str) -> str:
    """Line without its list marker (for texts that are set as list items anyway)."""
    return _LIST.sub("", text)


def span_markup(span: Span) -> str:
    """One span back to markup; whitespace at the edges stays outside the markers."""
    if span.image:
        return f"![{span.text}]({span.image})"
    if not span.text.strip() or not (span.b or span.i or span.u or span.href):
        return span.text
    lead = span.text[:len(span.text) - len(span.text.lstrip())]
    core = span.text.strip()
    trail = span.text[len(span.text.rstrip()):]
    if span.href:
        core = f"[{core}]({span.href})"
    open_ = ("**" if span.b else "") + ("*" if span.i else "") + ("__" if span.u else "")
    close = ("__" if span.u else "") + ("*" if span.i else "") + ("**" if span.b else "")
    return f"{lead}{open_}{core}{close}{trail}"


def _render(text, tags: dict, bullet: str, number, joiner: str) -> str:
    out, count = [], 0
    for line in parse(text):
        body = "".join(
            tags["img"](sp) if sp.image else
            (tags["b"][0] if sp.b else "") + (tags["i"][0] if sp.i else "")
            + (tags["u"][0] if sp.u else "")
            + (tags["a"](sp.text, sp.href) if sp.href else tags["esc"](sp.text))
            + (tags["u"][1] if sp.u else "") + (tags["i"][1] if sp.i else "")
            + (tags["b"][1] if sp.b else "") for sp in line.spans)
        count = count + 1 if line.kind == "ol" else 0
        if line.kind == "ul":
            body = bullet + body
        elif line.kind == "ol":
            body = number(count) + body
        out.append(body)
    return joiner.join(out)


def _html_img(src_of):
    def img(sp: Span) -> str:
        size = image_size(sp.image, MAX_IMAGE_PX)
        if size is None:
            return html.escape(sp.text)
        return (f'<img src="{html.escape(src_of(sp.image))}" width="{size[0]:.0f}" '
                f'height="{size[1]:.0f}" alt="{html.escape(sp.text)}">')
    return img


def _html_link(text: str, href: str) -> str:
    return f'<a href="{html.escape(href)}">{html.escape(text)}</a>'


def _data_uri(name: str) -> str:
    path = image_path(name)
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def to_html(text: str | None, embed_images: bool = False) -> str:
    """Inline HTML with <br> between lines. Pictures link to their file (QLabel) or, with
    `embed_images`, are embedded as data URIs (e-mail)."""
    src = _data_uri if embed_images else lambda name: image_path(name).as_uri()
    return _render(text, {"b": ("<b>", "</b>"), "i": ("<i>", "</i>"), "u": ("<u>", "</u>"),
                          "esc": html.escape, "a": _html_link, "img": _html_img(src)},
                   "&bull; ", lambda n: f"{n}. ", "<br>")


def to_reportlab(text: str | None, max_image_width: float = 150 * 72 / 25.4) -> str:
    """Paragraph markup of reportlab (<b>, <i>, <strike>, <a>, <img>), lines separated by <br/>."""
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def img(sp: Span) -> str:
        size = image_size(sp.image, max_image_width)
        if size is None:
            return esc(sp.text)
        scale = min(1.0, 110 * 72 / 25.4 / size[1])          # keeps a picture inside a page
        return (f'<img src="{image_path(sp.image)}" width="{size[0] * scale:.1f}" '
                f'height="{size[1] * scale:.1f}" valign="top"/>')
    return _render(text, {"b": ("<b>", "</b>"), "i": ("<i>", "</i>"),
                          "u": ("<u>", "</u>"), "esc": esc,
                          "a": lambda t, h: f'<a href="{esc(h)}" color="#1a4fa0"><u>{esc(t)}</u></a>',
                          "img": img},
                   "• ", lambda n: f"{n}. ", "<br/>")


def _plain_link(text: str, href: str) -> str:
    return href if text.strip() in ("", href) else f"{text} ({href})"


def to_whatsapp(text: str | None) -> str:
    """WhatsApp's own markers: *fett*, _kursiv_; WhatsApp has no underline marker, so it
    renders as plain text; pictures are left out."""
    return _render(text, {"b": ("*", "*"), "i": ("_", "_"), "u": ("", ""), "esc": str,
                          "a": _plain_link, "img": lambda sp: sp.text},
                   "• ", lambda n: f"{n}. ", "\n")


def to_plain(text: str | None) -> str:
    return _render(text, {"b": ("", ""), "i": ("", ""), "u": ("", ""), "esc": str,
                          "a": _plain_link, "img": lambda sp: sp.text},
                   "• ", lambda n: f"{n}. ", "\n")
