"""The report, drawn (spec §6.5). One document in, a PDF out: 3 pages (fortnight), 6 (monthly), 2 (light).

Design (revised 2026-12-04 from reference reports: Piktochart's student report card and monthly report,
Visme's annual report card, WHOOP's ring metrics, Venngage's dark monthly report). What they share, and what
this page takes from them:

- **A colour field that frames the page**: a deep-green hero band on page 1 and a title band on every page,
  on warm paper, with white cards that sit on top. The four numbers ride on cards overlapping the band.
- **One big number in a ring** (WHOOP): goal readiness on page 1, each role's readiness on page 3.
- **Numbered section strips** (Piktochart), so a three-minute reader always knows where they are.
- **Two-tone panels**: strengths on a green tint, break points on an amber tint, each with its accent bar.
- **Chips and a day strip** instead of tables: every topic marked, and the fortnight day by day.
- **Gold for what was earned**, amber for what needs work (Core's own state), green for the plan.

Typography is the platform's own: Lora for display and the student's quoted words, Inter for everything
else, DejaVu Sans only for symbols. The scale is fixed and never shrinks to make room (§6.5.4); blocks have
item budgets instead. State is never colour alone: every bar and ring has its words.
"""

from __future__ import annotations

import io
from collections.abc import Callable
from datetime import date, timedelta

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import Color, HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from . import config
from .phrasing import day, num

W, H = A4
M = 16 * 72 / 25.4  # 16 mm margins
X0, X1 = M, W - M
CW = X1 - X0

# Colour: the platform's green, a deep forest for the bands, gold for what was earned, Core's amber for
# "needs work". Paper is warm; cards are white.
INK = HexColor("#15191E")
SOFT = HexColor("#5B6570")
FAINT = HexColor("#98A2AD")
LINE = HexColor("#E3E0D6")
PAPER = HexColor("#F6F4EE")
FOREST = HexColor("#0E3B2E")
FOREST_2 = HexColor("#1B5A46")
BRAND = HexColor("#1F7A5A")
BRAND_MID = HexColor("#3D9A73")
MINT = HexColor("#A8E0C6")
MINT_SOFT = HexColor("#E6F4EC")
GOLD = HexColor("#E0A526")
GOLD_SOFT = HexColor("#FBF1D8")
AMBER = HexColor("#C98A1B")
AMBER_SOFT = HexColor("#FBEEDC")
NIGHT = HexColor("#15191E")
BRAND_SOFT = MINT_SOFT
PAPER_TINT = HexColor("#EEEBE2")

SIZE = {"hero": 52, "headline": 30, "h1": 22, "quote": 16, "h2": 13, "body": 10.5, "small": 9, "caption": 7.5}

_FONTS = {
    "Inter": "Inter-Regular.ttf",
    "Inter-Medium": "Inter-Medium.ttf",
    "Inter-SemiBold": "Inter-SemiBold.ttf",
    "Inter-Bold": "Inter-Bold.ttf",
    "Inter-Italic": "Inter-Italic.ttf",
    "Lora-SemiBold": "Lora-SemiBold.ttf",
    "Lora-Bold": "Lora-Bold.ttf",
    "Lora-Italic": "Lora-Italic.ttf",
    "Sym": "DejaVuSans.ttf",
}
_registered = False


def _register() -> None:
    global _registered
    if _registered:
        return
    for name, file in _FONTS.items():
        pdfmetrics.registerFont(TTFont(name, str(config.FONTS / file)))
    _registered = True


def link(path: str) -> str:
    return path if path.startswith("http") else f"{config.PLATFORM_URL}{path}"


def _lines(text: str, font: str, size: float, width: float) -> list[str]:
    return simpleSplit(text or "", font, size, width)


class Pen:
    """A canvas with the house rules: margins, the type scale, cards, rings, links, wrapping."""

    def __init__(self, c: Canvas, doc: dict) -> None:
        self.c, self.doc = c, doc
        self.y = H - M

    # ── text ─────────────────────────────────────────────────────────────────────────────────────

    def font(self, name: str, size: float, color: Color = INK) -> None:
        self.c.setFont(name, size)
        self.c.setFillColor(color)

    def text(
        self,
        x: float,
        y: float,
        s: str,
        name: str = "Inter",
        size: float = SIZE["body"],
        color: Color = INK,
        href: str | None = None,
        right: bool = False,
        center: bool = False,
    ) -> float:
        self.font(name, size, color)
        w = pdfmetrics.stringWidth(s, name, size)
        if right:
            x -= w
        if center:
            x -= w / 2
        self.c.drawString(x, y, s)
        if href:
            self.c.linkURL(link(href), (x, y - 2, x + w, y + size * 0.8), relative=0, thickness=0)
        return w

    def caps(
        self,
        x: float,
        y: float,
        s: str,
        size: float = SIZE["caption"],
        color: Color = SOFT,
        name: str = "Inter-SemiBold",
        right: bool = False,
    ) -> float:
        return self.text(x, y, s.upper(), name, size, color, right=right)

    def para(
        self,
        s: str,
        x: float,
        y: float,
        width: float,
        name: str = "Inter",
        size: float = SIZE["body"],
        leading: float | None = None,
        color: Color = INK,
        max_lines: int | None = None,
        href: str | None = None,
    ) -> float:
        """Wrapped text from baseline y downwards; returns the y below the last line."""
        leading = leading or size * 1.42
        lines = _lines(s, name, size, width)
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines[-1] = lines[-1].rstrip(" .,;:") + "…"
        self.font(name, size, color)
        top = y
        for line in lines:
            self.c.drawString(x, y, line)
            y -= leading
        if href and lines:
            self.c.linkURL(link(href), (x, y + leading - 2, x + width, top + size), relative=0, thickness=0)
        return y

    # ── shapes ───────────────────────────────────────────────────────────────────────────────────

    def paper(self, color: Color = PAPER) -> None:
        self.c.setFillColor(color)
        self.c.rect(0, 0, W, H, stroke=0, fill=1)

    def card(
        self,
        x: float,
        top: float,
        w: float,
        h: float,
        fill: Color = white,
        stroke: Color | None = LINE,
        radius: float = 8,
        shadow: bool = True,
    ) -> None:
        c = self.c
        if shadow:
            c.saveState()
            c.setFillColor(HexColor("#0E3B2E"))
            c.setFillAlpha(0.06)
            c.roundRect(x + 1.2, top - h - 2.2, w, h, radius, stroke=0, fill=1)
            c.restoreState()
        c.setFillColor(fill)
        if stroke is not None:
            c.setStrokeColor(stroke)
            c.setLineWidth(0.6)
        c.roundRect(x, top - h, w, h, radius, stroke=1 if stroke is not None else 0, fill=1)

    def accent(self, x: float, top: float, h: float, color: Color, width: float = 3.5) -> None:
        self.c.setFillColor(color)
        self.c.roundRect(x, top - h, width, h, width / 2, stroke=0, fill=1)

    def pill(
        self,
        x: float,
        y: float,
        s: str,
        fill: Color,
        color: Color,
        size: float = SIZE["caption"],
        name: str = "Inter-SemiBold",
        pad: float = 6,
        href: str | None = None,
    ) -> float:
        w = pdfmetrics.stringWidth(s, name, size) + 2 * pad
        self.c.setFillColor(fill)
        self.c.roundRect(x, y - 3.5, w, size + 6, (size + 6) / 2, stroke=0, fill=1)
        self.text(x + pad, y, s, name, size, color)
        if href:
            self.c.linkURL(link(href), (x, y - 3.5, x + w, y + size + 2.5), relative=0, thickness=0)
        return w

    def badge(self, x: float, y: float, s: str, fill: Color, color: Color = white, r: float = 8.5) -> None:
        """A small filled circle with a glyph or a number in it, centred on (x, y)."""
        self.c.setFillColor(fill)
        self.c.circle(x, y, r, stroke=0, fill=1)
        font = "Sym" if not s.isalnum() else "Inter-Bold"
        size = r * 1.05
        self.text(x, y - size * 0.36, s, font, size, color, center=True)

    def ring(
        self,
        cx: float,
        cy: float,
        r: float,
        width: float,
        parts: list[tuple[float, Color]],
        track: Color = LINE,
    ) -> None:
        """Arcs clockwise from twelve o'clock; each part is (percent, colour), drawn end to end."""
        c = self.c
        c.saveState()
        c.setLineWidth(width)
        c.setLineCap(1)
        c.setStrokeColor(track)
        c.circle(cx, cy, r, stroke=1, fill=0)
        start = 90.0
        for pct, color in parts:
            extent = -360.0 * max(0.0, min(100.0, pct)) / 100.0
            if abs(extent) < 0.5:
                continue
            c.setStrokeColor(color)
            c.arc(cx - r, cy - r, cx + r, cy + r, startAng=start, extent=extent)
            start += extent
        c.restoreState()

    def stripes(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        color: Color = white,
        alpha: float = 0.07,
        step: float = 9,
    ) -> None:
        """A quiet diagonal pattern in a corner of a colour field (the reference reports' geometry)."""
        c = self.c
        p = c.beginPath()
        p.rect(x, y, w, h)
        c.saveState()
        c.clipPath(p, stroke=0, fill=0)
        c.setStrokeColor(color)
        c.setStrokeAlpha(alpha)
        c.setLineWidth(3)
        k = -h
        while k < w:
            c.line(x + k, y, x + k + h, y + h)
            k += step
        c.restoreState()

    def hatch(
        self, x: float, y: float, w: float, h: float, color: Color, step: float = 3.2, width: float = 0.6
    ) -> None:
        p = self.c.beginPath()
        p.rect(x, y, w, h)
        self.c.saveState()
        self.c.clipPath(p, stroke=0, fill=0)
        self.c.setStrokeColor(color)
        self.c.setLineWidth(width)
        k = -h
        while k < w:
            self.c.line(x + k, y, x + k + h, y + h)
            k += step
        self.c.restoreState()

    def segment(self, x: float, y: float, w: float, h: float, texture: str) -> None:
        c = self.c
        if texture == "solid-green-full":
            c.setFillColor(BRAND)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "solid-green":
            c.setFillColor(BRAND_MID)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "solid-amber":
            c.setFillColor(AMBER)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "hatched":
            c.setFillColor(MINT_SOFT)
            c.rect(x, y, w, h, stroke=0, fill=1)
            self.hatch(x, y, w, h, BRAND_MID)
        elif texture == "dashed":
            c.setStrokeColor(FAINT)
            c.setLineWidth(0.7)
            c.setDash(2, 1.6)
            c.rect(x + 0.35, y + 0.35, w - 0.7, h - 0.7, stroke=1, fill=0)
            c.setDash()
        elif texture == "dotted":
            c.setFillColor(PAPER_TINT)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "not_measured":
            c.setFillColor(PAPER_TINT)
            c.rect(x, y, w, h, stroke=0, fill=1)
            self.hatch(x, y, w, h, FAINT, step=4.5, width=0.5)
        c.setStrokeColor(white)
        c.setLineWidth(0.8)
        c.line(x + w, y, x + w, y + h)

    def bar(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        segments: list[dict],
        not_measured: bool,
        pace_share: float | None = None,
    ) -> None:
        """An attribute's states end to end, in Core's textures; "not measured" hatched across it."""
        if not_measured:
            self.segment(x, y, w, h, "not_measured")
            return
        if not segments and pace_share is not None:
            self.segment(x, y, w, h, "dashed")
            share = max(0.0, min(1.0, pace_share))
            if share > 0:
                self.segment(x, y, w * share, h, "solid-green" if share >= 0.8 else "solid-amber")
            return
        total = sum(s["n"] for s in segments) or 1
        cx = x
        for s in segments:
            sw = w * s["n"] / total
            self.segment(cx, y, sw, h, s["texture"])
            cx += sw

    # ── page furniture ───────────────────────────────────────────────────────────────────────────

    def who(self) -> str:
        d, t = self.doc, self.doc["text"]
        return " · ".join(x for x in (d.get("name"), f"Issue {d['issue_no']}", t["window"]) if x)

    def title_band(self, number: str, title: str, label: str, h: float = 92) -> float:
        """The colour field at the top of pages 2 and 3: a number, a title, who and when."""
        c = self.c
        c.setFillColor(FOREST)
        c.rect(0, H - h, W, h, stroke=0, fill=1)
        self.stripes(W * 0.62, H - h, W * 0.38, h)
        self.caps(X0, H - M + 2, f"WePrepare · {label}", color=MINT)
        self.text(X1, H - M + 2, self.who(), "Inter-Medium", SIZE["caption"], MINT, right=True)
        offset = 0
        if number:
            self.text(X0, H - h + 22, number, "Inter-Bold", SIZE["h1"], GOLD)
            offset = 34
        self.text(X0 + offset, H - h + 22, title, "Lora-SemiBold", SIZE["h1"] + 2, white)
        return H - h - 22

    def strip(
        self,
        y: float,
        number: str,
        title: str,
        color: Color = BRAND,
        right: str | None = None,
        reserve: float = 0,
    ) -> float:
        """A numbered section strip; returns the y to write under it."""
        self.badge(X0 + 8.5, y + 3, number, color, white, r=8.5)
        w = self.caps(X0 + 23, y, title, size=SIZE["caption"] + 1, color=INK)
        c = self.c
        c.setStrokeColor(LINE)
        c.setLineWidth(0.8)
        end = X1 - (pdfmetrics.stringWidth(right, "Inter", SIZE["caption"]) + 10 if right else 0) - reserve
        c.line(X0 + 30 + w, y + 3, end, y + 3)
        if right:
            self.text(X1, y, right, "Inter", SIZE["caption"], SOFT, right=True)
        return y - 18

    def footer(
        self, page: int, total: int, note: str | None = None, to: str | None = None, dark: bool = False
    ) -> None:
        y = M - 14
        color = MINT if dark else SOFT
        c = self.c
        c.setStrokeColor(FOREST_2 if dark else LINE)
        c.setLineWidth(0.6)
        c.line(X0, y + 11, X1, y + 11)
        self.text(X1, y, f"{page} / {total}", "Inter-Medium", SIZE["caption"], color, right=True)
        if note and to:
            w = self.text(X0, y, note, "Inter-Medium", SIZE["caption"], GOLD if dark else BRAND)
            self.text(X0 + w + 3, y, "▸", "Sym", SIZE["caption"], GOLD if dark else BRAND)
            c.linkAbsolute("", to, Rect=(X0, y - 2, X0 + w + 12, y + 8), thickness=0)


# ── page 1: how am I going ─────────────────────────────────────────────────────────────────────


def _goal_role(d: dict) -> dict | None:
    return next((r for r in d.get("roles") or [] if r["relation"] == "goal"), None)


def page_glance(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    c = p.c
    p.paper()
    band_h = 300
    c.setFillColor(FOREST)
    c.rect(0, H - band_h, W, band_h, stroke=0, fill=1)
    p.stripes(W * 0.55, H - band_h, W * 0.45, band_h)
    label = "Monthly report" if d["kind"] == "monthly" else "Fortnight report"
    p.caps(X0, H - M + 2, f"WePrepare · {label}", color=MINT)
    p.text(X1, H - M + 2, p.who(), "Inter-Medium", SIZE["caption"], MINT, right=True)

    # The headline, left; the ring, right (WHOOP's one number).
    head_w = CW - 140
    size = next(
        (
            s
            for s in (SIZE["headline"], 27, 24)
            if len(_lines(t["headline"], "Lora-SemiBold", s, head_w)) <= 4
        ),
        22,
    )
    y = p.para(
        t["headline"],
        X0,
        H - 92,
        head_w,
        "Lora-SemiBold",
        size,
        leading=size * 1.17,
        color=white,
        max_lines=5,
    )
    if t.get("goal_line"):
        y = p.para(t["goal_line"], X0, y - 2, head_w, "Inter", SIZE["small"] + 0.5, color=MINT, max_lines=2)
    note = t.get("first_note") or t.get("window_note")
    if note:
        p.para(note, X0, y + 1, head_w, "Inter-Italic", SIZE["caption"] + 0.5, color=MINT, max_lines=2)

    goal = _goal_role(d)
    cx, cy, r = X1 - 62, H - 150, 50
    if goal:
        p.ring(cx, cy, r, 9, [(goal["demonstrated"], GOLD), (goal["in_progress"], MINT)], track=FOREST_2)
        p.text(cx, cy - 6, f"{num(goal['readiness'])}%", "Inter-SemiBold", 22, white, center=True)
        p.text(cx, cy - 62 - 6, "ready for", "Inter", SIZE["caption"], MINT, center=True)
        p.para(
            goal["name"],
            cx - 62,
            cy - 62 - 17,
            124,
            "Inter-SemiBold",
            SIZE["caption"] + 0.5,
            color=white,
            max_lines=2,
            href=goal.get("link"),
        )
    else:
        days, of = d["activity"]["days"], d["window"]["days"]
        p.ring(cx, cy, r, 9, [(100 * days / max(of, 1), GOLD)], track=FOREST_2)
        p.text(cx, cy - 6, f"{days}/{of}", "Inter-SemiBold", 20, white, center=True)
        p.text(cx, cy - 62 - 6, "days you practised", "Inter", SIZE["caption"], MINT, center=True)

    # The four numbers, on cards riding the band's edge.
    a = d["activity"]
    stats = [
        (a["sessions"], "sessions"),
        (a["minutes"], "minutes in interviews"),
        (len(a.get("new_concepts", [])), "topics marked for the first time"),
        (a["days"], f"days you practised, of {d['window']['days']}"),
    ]
    gap = 10
    cw = (CW - 3 * gap) / 4
    top = H - band_h + 38
    for i, (value, caption) in enumerate(stats):
        x = X0 + i * (cw + gap)
        p.card(x, top, cw, 76)
        c.setFillColor(GOLD if i == 0 else BRAND)
        c.roundRect(x + 12, top - 9, 22, 3, 1.5, stroke=0, fill=1)
        p.text(x + 12, top - 44, str(value), "Inter-SemiBold", 30, INK if value not in (0, "0") else FAINT)
        p.para(
            caption,
            x + 12,
            top - 58,
            cw - 20,
            "Inter-Medium",
            SIZE["caption"],
            color=SOFT,
            max_lines=2,
            leading=9,
        )
    y = top - 76 - 26

    # 01 · What you earned: wins first, always above the reality (Amabile).
    y = p.strip(y, "1", "What you earned", GOLD)
    wins = d.get("wins") or []
    if wins:
        for w in wins[:3]:
            ev = (d["facts"].get(w["fact"]) or {}).get("evidence") or []
            href = ev[0]["link"] if ev else None
            p.badge(X0 + 7, y + 3, "✓", GOLD, white, r=7)
            p.para(w["text"], X0 + 22, y, CW - 36, "Inter-Medium", SIZE["body"], max_lines=1, href=href)
            if href:
                p.text(X1, y, "▸", "Sym", SIZE["small"], BRAND, right=True)
            y -= 18
    else:
        line = (
            (
                "Nothing to name yet: a win here is a topic that held or a commitment you kept, "
                "and this window didn't have one."
            )
            if a["sessions"]
            else "Nothing this fortnight."
        )
        y = p.para(line, X0 + 4, y, CW, "Inter", SIZE["small"], color=SOFT) - 2
    y -= 8

    # The one reality: a night card with a gold edge (§6.3.7).
    if t.get("reality"):
        lines = _lines(t["reality"], "Inter-Medium", SIZE["body"], CW - 44)[:4]
        bh = 40 + len(lines) * 15
        p.card(X0, y, CW, bh, fill=NIGHT, stroke=None)
        p.accent(X0, y, bh, GOLD, width=5)
        p.caps(X0 + 20, y - 18, "The reality", color=GOLD, size=SIZE["caption"] + 0.5)
        p.text(
            X1 - 16,
            y - 18,
            "the way through is on the last page ▸",
            "Inter",
            SIZE["caption"],
            MINT,
            right=True,
        )
        ly = y - 34
        for line in lines:
            p.text(X0 + 20, ly, line, "Inter-Medium", SIZE["body"], white)
            ly -= 15
        goal_id = (d.get("goal") or {}).get("goal_id")
        if goal_id:
            c.linkURL(link(f"/goals/{goal_id}"), (X0, y - bh, X1, y), relative=0, thickness=0)
        y -= bh + 20
    else:
        y -= 4

    # 02 · The eight attributes, as cards in two columns, Core's states as textures.
    legend = [
        ("strong", "solid-green-full"),
        ("solid", "solid-green"),
        ("needs work", "solid-amber"),
        ("just started", "hatched"),
        ("not measured", "not_measured"),
    ]
    lx = X1
    for name, tex in reversed(legend):
        lw = pdfmetrics.stringWidth(name, "Inter", SIZE["caption"])
        lx -= lw
        p.text(lx, y, name, "Inter", SIZE["caption"], SOFT)
        lx -= 11
        p.segment(lx, y - 1, 8, 7, tex)
        lx -= 9
    p.strip(y, "2", "Your eight attributes", BRAND, reserve=X1 - lx + 6)
    y -= 16
    colw = (CW - 10) / 2
    cell_h = 50
    for i, attr in enumerate(d["attributes"]):
        col, row = i % 2, i // 2
        x = X0 + col * (colw + 10)
        top_ = y - row * (cell_h + 7)
        p.card(x, top_, colw, cell_h, shadow=False)
        p.text(x + 12, top_ - 15, attr["name"], "Inter-SemiBold", SIZE["small"] + 0.5, INK)
        p.bar(x + 12, top_ - 28, colw - 24, 8, attr["segments"], attr["not_measured"], attr.get("pace_share"))
        note = attr.get("delta_text") or attr.get("note") or ""
        p.para(note, x + 12, top_ - 41, colw - 24, "Inter", SIZE["caption"], color=SOFT, max_lines=1)
    y -= 4 * (cell_h + 7) + 4
    if t.get("light_note"):
        p.para(t["light_note"], X0, y, CW, "Inter-Italic", SIZE["small"], color=SOFT, max_lines=2)


# ── page 2: what is behind it ──────────────────────────────────────────────────────────────────


def _panel_items(d: dict, kind: str) -> list[tuple[str, list[tuple[str, str, float, Color]], str | None]]:
    """(title, [(text, font, size, colour)], link) per item, so a panel can be measured before it is drawn."""
    out = []
    if kind == "strengths":
        for i, s in enumerate(d.get("strengths") or [], 1):
            rows = []
            if s.get("quote"):
                rows.append((f"“{s['quote']['quote']}”", "Lora-Italic", SIZE["small"] + 0.5, INK))
            rows.append(
                (f"{s['observations']} marked answers · {s['trend']}", "Inter", SIZE["caption"] + 0.5, SOFT)
            )
            out.append((f"{i}  {s['name']}", rows, (s.get("quote") or {}).get("link") or "/skills"))
    else:
        for i, b in enumerate(d.get("breaks") or [], 1):
            bits = []
            if b.get("session") and not b.get("concept_id"):
                bits.append(
                    f"Didn't hold in your {day(b['at'])} interview"
                    if b.get("at")
                    else "Didn't hold in an interview"
                )
                if b.get("detail"):
                    bits.append(b["detail"])
            if b.get("label"):
                bits.append(f"Your skill graph says: {b['label']}")
            if b.get("blocks"):
                bits.append(f"it blocks {b['blocks']} other topic{'s' if b['blocks'] != 1 else ''}")
            if b.get("weight"):
                bits.append("your goal needs it")
            rows = [(" · ".join(bits) + ".", "Inter", SIZE["small"], SOFT)] if bits else []
            if b.get("quote"):
                rows.append((f"“{b['quote']['quote']}”", "Lora-Italic", SIZE["small"] + 0.5, INK))
            href = ((d["facts"].get(b["fact"]) or {}).get("evidence") or [{}])[0].get("link")
            out.append((f"{i}  {b['name']}", rows, href))
    return out


def _panel_height(items, width: float) -> float:
    h = 30
    for _title, rows, _href in items:
        h += 16
        for text, font, size, _color in rows:
            h += len(_lines(text, font, size, width)[:3]) * size * 1.42
        h += 8
    return h


def _draw_panel(
    p: Pen,
    x: float,
    top: float,
    w: float,
    h: float,
    label: str,
    tint: Color,
    edge: Color,
    items,
    empty: str | None,
) -> None:
    p.card(x, top, w, h, fill=tint, stroke=None)
    p.accent(x, top, h, edge, width=4)
    p.caps(x + 16, top - 18, label, color=edge, size=SIZE["caption"] + 0.5)
    y = top - 36
    if not items:
        p.para(empty or "", x + 16, y, w - 28, "Inter", SIZE["small"], color=SOFT)
        return
    for title, rows, href in items:
        y = p.para(title, x + 16, y, w - 28, "Inter-SemiBold", SIZE["body"], max_lines=1, href=href)
        for text, font, size, color in rows:
            y = p.para(
                text,
                x + 28,
                y + 1,
                w - 40,
                font,
                size,
                color=color,
                max_lines=3,
                href=href if font == "Lora-Italic" else None,
            )
        y -= 6


def page_behind(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    c = p.c
    p.paper()
    y = p.title_band("02", "What is behind it", "What is behind it")

    # Two tinted panels side by side, measured so they share one height.
    gap = 12
    colw = (CW - gap) / 2
    s_items, b_items = _panel_items(d, "strengths"), _panel_items(d, "breaks")
    ph = max(_panel_height(s_items, colw - 40), _panel_height(b_items, colw - 40), 96)
    ph = min(ph, 250)
    _draw_panel(p, X0, y, colw, ph, "Strengths · earned", MINT_SOFT, BRAND, s_items, t.get("no_strength"))
    _draw_panel(
        p, X0 + colw + gap, y, colw, ph, "Where it breaks", AMBER_SOFT, AMBER, b_items, t.get("no_break")
    )
    y -= ph + 24

    # The topics marked last (analysis keeps twelve): chips in Core's textures.
    marked = d.get("marked") or []
    if marked:
        y = p.strip(y, "◆", "Topics marked most recently", BRAND, right="your skill graph's own words")
        x, rows = X0, 0
        for m in marked:
            label = f"{m['name']}  ·  {m['label']}"
            w = pdfmetrics.stringWidth(label, "Inter-Medium", SIZE["caption"] + 0.5) + 30
            if x + w > X1:
                x, rows = X0, rows + 1
                y -= 22
                if rows == 3:
                    break
            p.card(x, y + 10, w, 17, fill=white, stroke=LINE, radius=8.5, shadow=False)
            p.segment(x + 8, y - 1.5, 8, 8, m["texture"])
            p.text(x + 21, y, label, "Inter-Medium", SIZE["caption"] + 0.5, INK)
            c.linkURL(link("/skills"), (x, y - 7, x + w, y + 10), relative=0, thickness=0)
            x += w + 6
        y -= 30

    # The fortnight, day by day (Piktochart's journey strip): a filled day is a day you practised.
    dates = set(d["activity"].get("dates") or [])
    strip = [date.fromisoformat(x) for x in d["activity"].get("strip") or []]
    n = len(strip)
    if n:
        y = p.strip(
            y,
            "◷",
            "Your fortnight, day by day",
            GOLD,
            right=f"{d['activity']['days']} of {d['window']['days']} days",
        )
        cell = min(22.0, (CW - (n - 1) * 3) / n)
        for i, dd in enumerate(strip):
            x = X0 + i * (cell + 3)
            if dd.isoformat() in dates:
                c.setFillColor(BRAND)
                c.roundRect(x, y - 8, cell, cell, 4, stroke=0, fill=1)
            else:
                c.setFillColor(white)
                c.setStrokeColor(LINE)
                c.roundRect(x, y - 8, cell, cell, 4, stroke=1, fill=1)
            p.text(x + cell / 2, y - 20, "MTWTFSS"[dd.weekday()], "Inter", 6.5, SOFT, center=True)
        y -= 46

    # Where answers drop: one card per panel.
    for panel in (d.get("drops") or [])[:1]:
        rows = len(panel["buckets"])
        hh = 40 + rows * 15 + 16
        p.card(X0, y, CW, hh, shadow=False)
        p.caps(X0 + 14, y - 16, panel["title"], color=SOFT, size=SIZE["caption"] + 0.5)
        yy = y - 32
        for b in panel["buckets"]:
            p.text(X0 + 14, yy, b["label"], "Inter", SIZE["small"], INK)
            bw = 230 * b["rate"] / 100
            c.setFillColor(AMBER if b["label"] == panel["cliff"] else BRAND_MID)
            c.roundRect(X0 + 120, yy - 2, max(bw, 2), 9, 3, stroke=0, fill=1)
            p.text(
                X0 + 126 + bw, yy, f"{b['rate']}%  ({b['n']})", "Inter-Medium", SIZE["caption"] + 0.5, SOFT
            )
            yy -= 15
        p.text(X0 + 14, yy - 2, f"The cliff is at the {panel['cliff']}.", "Inter-Italic", SIZE["small"], SOFT)
        y -= hh + 14

    # The one line that cost the most: a quote card, gold quote mark inside the padding.
    if d.get("one_line"):
        ol = d["one_line"]
        qlines = _lines(f"{ol['quote']}”", "Lora-Italic", SIZE["quote"], CW - 74)[:3]
        hh = 46 + len(qlines) * 21 + 16
        p.card(X0, y, CW, hh)
        p.accent(X0, y, hh, AMBER, width=4)
        p.caps(X0 + 18, y - 17, "The one line that cost you most", color=AMBER, size=SIZE["caption"] + 0.5)
        p.text(X0 + 16, y - 52, "“", "Lora-SemiBold", 40, GOLD)
        yy = p.para(
            f"{ol['quote']}”",
            X0 + 44,
            y - 38,
            CW - 74,
            "Lora-Italic",
            SIZE["quote"],
            leading=21,
            max_lines=3,
            href=ol["link"],
        )
        p.para(
            f"Asked: {ol['question']}",
            X0 + 44,
            yy + 2,
            CW - 74,
            "Inter",
            SIZE["caption"] + 0.5,
            color=SOFT,
            max_lines=1,
        )
        y -= hh + 14

    # How you sounded: M17's habits, one small card each.
    sounded = d.get("sounded") or {}
    series = list((sounded.get("series") or {}).items())[:3]
    if series and y > M + 70:
        cw = (CW - 2 * 10) / 3
        for i, (measure, s) in enumerate(series):
            x = X0 + i * (cw + 10)
            p.card(x, y, cw, 58, shadow=False)
            p.caps(x + 12, y - 15, s["label"] or measure, color=SOFT, size=SIZE["caption"])
            _spark(p, x + 12, y - 48, cw - 60, 20, s["values"])
        y -= 70
    elif t.get("sounded") and y > M + 40:
        p.card(X0, y, CW, 38, fill=MINT_SOFT, stroke=None, shadow=False)
        p.para(
            t["sounded"],
            X0 + 14,
            y - 16,
            CW - 28,
            "Inter",
            SIZE["small"],
            color=INK,
            max_lines=2,
            href="/coach/card",
        )


def _spark(p: Pen, x: float, y: float, w: float, h: float, values: list[float]) -> None:
    if len(values) < 2:
        return
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    pts = [(x + w * i / (len(values) - 1), y + h * (v - lo) / span) for i, v in enumerate(values)]
    c = p.c
    c.setStrokeColor(BRAND)
    c.setLineWidth(1.6)
    c.setLineCap(1)
    path = c.beginPath()
    path.moveTo(*pts[0])
    for pt in pts[1:]:
        path.lineTo(*pt)
    c.drawPath(path, stroke=1, fill=0)
    c.setFillColor(GOLD)
    c.circle(pts[-1][0], pts[-1][1], 2.4, stroke=0, fill=1)
    p.text(pts[-1][0] + 6, pts[-1][1] - 3, num(values[-1]), "Inter-SemiBold", SIZE["small"], INK)


# ── page 3: where to next ──────────────────────────────────────────────────────────────────────


def page_next(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    c = p.c
    p.paper()
    y = p.title_band("03", "Where to next", "Where to next")

    # Roles, as rings (WHOOP), up to four.
    roles = (d.get("roles") or [])[:4]
    if roles:
        y = p.strip(y, "◎", "Roles your evidence fits today", BRAND)
        gap = 10
        cw = (CW - (len(roles) - 1) * gap) / len(roles) if len(roles) > 1 else CW / 2
        for i, r in enumerate(roles):
            x = X0 + i * (cw + gap)
            p.card(x, y, cw, 128)
            cx, cy = x + cw / 2, y - 44
            p.ring(
                cx,
                cy,
                26,
                7,
                [(r["demonstrated"], BRAND), (r["in_progress"], MINT), (r["claimed"], GOLD_SOFT)],
            )
            p.text(cx, cy - 5, f"{num(r['readiness'])}%", "Inter-SemiBold", 14, INK, center=True)
            p.para(
                r["name"],
                x + 10,
                y - 86,
                cw - 20,
                "Inter-SemiBold",
                SIZE["small"],
                max_lines=2,
                href=r["link"],
            )
            tag = {"goal": "your goal", "within_reach": "within reach", "stretch": "stretch"}.get(
                r["relation"], ""
            )
            if tag:
                p.pill(
                    x + 10,
                    y - 116,
                    tag,
                    BRAND if r["relation"] == "goal" else MINT_SOFT,
                    white if r["relation"] == "goal" else BRAND,
                )
            if r.get("postings"):
                plural = "s" if r["postings"] != 1 else ""
                p.text(
                    x + cw - 10,
                    y - 116,
                    f"{r['postings']} posting{plural}",
                    "Inter",
                    SIZE["caption"],
                    SOFT,
                    right=True,
                )
        y -= 128 + 12
        y = (
            p.para(
                "Rings count what you have shown at your target level, not what is on your resume. "
                "Green: shown · light: on its way · gold: only claimed.",
                X0,
                y,
                CW,
                "Inter-Italic",
                SIZE["caption"] + 0.5,
                color=SOFT,
            )
            - 10
        )

    # The one thing: a solid forest card, the action in Lora, a button.
    actions = d.get("actions") or []
    primary = next((a for a in actions if a.get("primary")), None)
    if primary:
        tl = _lines(primary["title"], "Lora-SemiBold", 18, CW - 60)[:2]
        dl = _lines(primary.get("detail") or "", "Inter", SIZE["small"] + 0.5, CW - 60)[:2]
        hh = 52 + len(tl) * 22 + len(dl) * 13 + 40
        p.card(X0, y, CW, hh, fill=FOREST, stroke=None)
        p.stripes(X0 + CW * 0.6, y - hh, CW * 0.4, hh, alpha=0.06)
        p.caps(X0 + 20, y - 20, "The one thing · next 14 days", color=GOLD, size=SIZE["caption"] + 0.5)
        yy = p.para(
            primary["title"],
            X0 + 20,
            y - 44,
            CW - 60,
            "Lora-SemiBold",
            18,
            leading=22,
            color=white,
            max_lines=2,
        )
        if dl:
            yy = p.para(
                primary["detail"],
                X0 + 20,
                yy + 2,
                CW - 60,
                "Inter",
                SIZE["small"] + 0.5,
                color=MINT,
                max_lines=2,
                leading=13,
            )
        label = f"Start · {primary['minutes']} min"
        bw = pdfmetrics.stringWidth(label, "Inter-SemiBold", SIZE["small"]) + 36
        c.setFillColor(GOLD)
        c.roundRect(X0 + 20, yy - 16, bw, 22, 11, stroke=0, fill=1)
        p.text(X0 + 34, yy - 8, label, "Inter-SemiBold", SIZE["small"], FOREST)
        p.text(X0 + 20 + bw - 15, yy - 8, "▸", "Sym", SIZE["small"], FOREST)
        c.linkURL(link(primary["link"]), (X0 + 20, yy - 16, X0 + 20 + bw, yy + 6), relative=0, thickness=0)
        p.para(
            "Say you'll do it in the web report, and the next one tells you whether it happened.",
            X0 + 32 + bw,
            yy - 8,
            CW - bw - 52,
            "Inter-Italic",
            SIZE["caption"] + 0.5,
            color=MINT,
            max_lines=2,
            href=f"/reports/{d.get('issue_id', '')}",
        )
        y -= hh + 12

        others = [a for a in actions if not a.get("primary")][:2]
        if others:
            ow = (CW - 10) / 2 if len(others) == 2 else CW
            for i, a in enumerate(others):
                x = X0 + i * (ow + 10)
                p.card(x, y, ow, 56, shadow=False)
                p.caps(
                    x + 12,
                    y - 14,
                    f"Also, if there's time · {a['minutes']} min",
                    color=SOFT,
                    size=SIZE["caption"],
                )
                p.para(
                    a["title"],
                    x + 12,
                    y - 30,
                    ow - 34,
                    "Inter-SemiBold",
                    SIZE["small"],
                    max_lines=2,
                    href=a["link"],
                    leading=12,
                )
                p.text(x + ow - 12, y - 30, "▸", "Sym", SIZE["small"], BRAND, right=True)
            y -= 68

    # Last time you said you'd…, then what is coming up, as chips.
    if d.get("commitments_last"):
        x = X0 + p.text(X0, y, "Last time you said you'd:", "Inter-Medium", SIZE["small"], SOFT) + 8
        for cm in d["commitments_last"][:3]:
            done = cm.get("outcome") == "done"
            x += (
                p.pill(
                    x,
                    y,
                    f"{'✓' if done else '✗'}  {(cm.get('title') or '')[:30]}",
                    MINT_SOFT if done else AMBER_SOFT,
                    BRAND if done else AMBER,
                    name="Inter-Medium",
                )
                + 6
            )
        y -= 22
    if d.get("coming_up"):
        x = X0 + p.text(X0, y, "Coming up:", "Inter-Medium", SIZE["small"], SOFT) + 8
        for cu in d["coming_up"][:2]:
            x += (
                p.pill(
                    x,
                    y,
                    f"{day(cu['date'])} · {cu['label']} · {cu['days']} days",
                    GOLD_SOFT,
                    INK,
                    name="Inter-Medium",
                )
                + 6
            )
        y -= 26

    # The closing note, signed: a card with a gold edge.
    if t.get("closing"):
        cl = _lines(t["closing"], "Lora-SemiBold", SIZE["h2"], CW - 44)[:4]
        hh = 28 + len(cl) * 18 + 18
        if y - hh > M + 70:
            p.card(X0, y, CW, hh)
            p.accent(X0, y, hh, GOLD, width=4)
            yy = p.para(
                t["closing"], X0 + 20, y - 22, CW - 44, "Lora-SemiBold", SIZE["h2"], leading=18, max_lines=4
            )
            p.text(X1 - 16, yy + 2, f"— {t['signature']}", "Lora-Italic", SIZE["body"], SOFT, right=True)

    # How it was made, who can see it, and the live report.
    qr = 50
    fy = M + 20
    _qr(p, X1 - qr, fy - 4, qr, link(f"/reports/{d.get('issue_id', '')}"))
    p.para(t["method"], X0, fy + 30, CW - qr - 16, "Inter", SIZE["caption"], color=SOFT, max_lines=2)
    p.para(
        t["visibility"] + " Open your access log in Report settings.",
        X0,
        fy + 6,
        CW - qr - 16,
        "Inter-Medium",
        SIZE["caption"],
        color=SOFT,
        max_lines=2,
        href="/reports/settings#access",
    )


def _qr(p: Pen, x: float, y: float, size: float, url: str) -> None:
    widget = QrCodeWidget(url, barBorder=0)
    b = widget.getBounds()
    w, h = b[2] - b[0], b[3] - b[1]
    drawing = Drawing(size, size, transform=[size / w, 0, 0, size / h, 0, 0])
    drawing.add(widget)
    renderPDF.draw(drawing, p.c, x, y)
    p.c.linkURL(url, (x, y, x + size, y + size), relative=0, thickness=0)


# ── the monthly pages ──────────────────────────────────────────────────────────────────────────


def page_numbers(p: Pen) -> None:
    """M0: your month in numbers. A full colour field, the one page made to be shared; earned numbers only."""
    d = p.doc
    m = d.get("monthly") or {}
    c = p.c
    p.paper(FOREST)
    p.stripes(0, 0, W, H, alpha=0.05, step=12)
    p.caps(X0, H - M + 2, "WePrepare · Your month in numbers", color=MINT)
    p.text(X1, H - M + 2, p.who(), "Inter-Medium", SIZE["caption"], MINT, right=True)
    p.text(X0, H - 130, "Your month", "Lora-SemiBold", 46, white)
    p.text(X0, H - 156, f"{m.get('days', 28)} days, in the numbers you earned", "Inter", SIZE["body"], MINT)
    y = H - 270
    nums = (m.get("numbers") or [])[:3]
    colw = CW / max(1, len(nums))
    for i, n in enumerate(nums):
        x = X0 + i * colw
        p.text(x, y, num(n["value"]), "Inter-SemiBold", 62, GOLD)
        c.setFillColor(GOLD)
        c.rect(x, y - 14, 26, 2.5, stroke=0, fill=1)
        p.para(n["unit"], x, y - 30, colw - 18, "Inter-Medium", SIZE["body"], color=white, max_lines=2)
    if not nums:
        p.para(
            "A quiet month: no numbers to celebrate, and none invented.",
            X0,
            y,
            CW,
            "Lora-Italic",
            18,
            color=MINT,
        )
    y -= 110
    if m.get("wins"):
        p.caps(X0, y, "What you earned this month", color=GOLD, size=SIZE["caption"] + 1)
        y -= 26
        for f in m["wins"]:
            p.badge(X0 + 8, y + 4, "✓", GOLD, FOREST, r=8)
            y = p.para(f, X0 + 26, y, CW - 26, "Lora-SemiBold", SIZE["h2"] + 1, color=white, max_lines=2) - 8
    if m.get("best_day"):
        y -= 18
        p.caps(X0, y, "Your month's shape", color=GOLD, size=SIZE["caption"] + 1)
        y -= 28
        p.para(f"{m['best_day']}s were your day.", X0, y, CW, "Lora-Italic", 22, color=white)
    p.text(
        X0,
        M + 6,
        "Open this report on the web, where every line links to what it came from.",
        "Inter-Italic",
        SIZE["caption"] + 0.5,
        MINT,
        href=f"/reports/{d.get('issue_id', '')}",
    )


def page_month(p: Pen) -> None:
    """M1: your month, the trend."""
    d = p.doc
    m = d.get("monthly") or {}
    c = p.c
    p.paper()
    y = p.title_band("", "Your month", "Your month")
    y = p.strip(y, "◷", "When you practised", GOLD)
    # Both fortnights' days: with this one's alone, the first half of every month looked empty.
    dates = set(m.get("dates") or d["activity"].get("dates") or [])
    end = date.fromisoformat(d["window"]["last_day"])
    start = end - timedelta(days=m.get("days", 28))
    if end.isoformat() in dates:
        end += timedelta(days=1)
    first = start - timedelta(days=start.weekday())
    p.card(X0, y + 8, CW, 30 + 22 * (((end - first).days // 7) + 1), shadow=False)
    for i, name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        p.text(X0 + 74 + i * 30 + 10, y - 10, name, "Inter-Medium", SIZE["caption"], SOFT, center=True)
    cur, row = first, 0
    while cur < end:
        p.text(X0 + 16, y - 32 - row * 22, f"week {row + 1}", "Inter", SIZE["caption"], SOFT)
        for i in range(7):
            dd = cur + timedelta(days=i)
            x = X0 + 74 + i * 30
            yy = y - 40 - row * 22
            if start <= dd < end:
                if dd.isoformat() in dates:
                    c.setFillColor(BRAND)
                    c.roundRect(x, yy, 20, 18, 4, stroke=0, fill=1)
                else:
                    c.setFillColor(PAPER)
                    c.setStrokeColor(LINE)
                    c.roundRect(x, yy, 20, 18, 4, stroke=1, fill=1)
        cur += timedelta(days=7)
        row += 1
    y -= 40 + row * 22 + 24
    pair = [
        ("The month's biggest move", m.get("biggest_move"), MINT_SOFT, BRAND),
        ("The month's stuck point", m.get("stuck"), AMBER_SOFT, AMBER),
    ]
    shown = [x for x in pair if x[1]]
    if shown:
        colw = (CW - 12) / 2 if len(shown) == 2 else CW
        hh = max(
            36 + len(_lines(it["text"], "Lora-SemiBold", SIZE["h2"], colw - 36)[:4]) * 18 + 12
            for _, it, _, _ in shown
        )
        for i, (label, item, tint, edge) in enumerate(shown):
            x = X0 + i * (colw + 12)
            p.card(x, y, colw, hh, fill=tint, stroke=None)
            p.accent(x, y, hh, edge, width=4)
            p.caps(x + 16, y - 18, label, color=edge, size=SIZE["caption"] + 0.5)
            p.para(
                item["text"],
                x + 16,
                y - 38,
                colw - 32,
                "Lora-SemiBold",
                SIZE["h2"],
                leading=18,
                max_lines=4,
                href="/skills",
            )
        y -= hh + 22
    sounded = d.get("sounded") or {}
    series = list((sounded.get("series") or {}).items())[:3]
    if series:
        y = p.strip(y, "♪", "How you sounded across the month", BRAND)
        cw = (CW - 20) / 3
        for i, (measure, s) in enumerate(series):
            x = X0 + i * (cw + 10)
            p.card(x, y + 6, cw, 66, shadow=False)
            p.caps(x + 12, y - 10, s["label"] or measure, color=SOFT, size=SIZE["caption"])
            _spark(p, x + 12, y - 50, cw - 60, 26, s["values"])


def page_direction(p: Pen) -> None:
    """M2: your direction. On track or not yet, against the nearest deadline: a label, never a probability."""
    d, t = p.doc, p.doc["text"]
    p.paper()
    y = p.title_band("", "Your direction", "Your direction")
    behind = t.get("reality") and (d.get("reality") or {}).get("kind") in ("deadline_gap", "not_started")
    off = bool(behind) or d.get("pace_status") == "behind"
    on = d.get("pace_status") in ("ahead", "on_pace")
    label = (
        "NOT YET ON TRACK"
        if off
        else "ON TRACK, AS FAR AS THE EVIDENCE GOES"
        if on
        else "NOT MEASURED AGAINST A DEADLINE YET"
    )
    p.pill(
        X0,
        y,
        label,
        AMBER if off else BRAND,
        white,
        size=SIZE["small"],
        name="Inter-Bold",
        pad=10,
    )
    y -= 26
    if behind:
        lines = _lines(t["reality"], "Lora-SemiBold", SIZE["h2"] + 1, CW - 40)[:4]
        hh = 26 + len(lines) * 19 + 10
        p.card(X0, y, CW, hh)
        p.accent(X0, y, hh, AMBER, width=4)
        p.para(
            t["reality"], X0 + 20, y - 22, CW - 40, "Lora-SemiBold", SIZE["h2"] + 1, leading=19, max_lines=4
        )
        y -= hh + 22
    roles = (d.get("roles") or [])[:4]
    if roles:
        y = p.strip(y, "◎", "Role fit this month", BRAND)
        for r in roles:
            p.card(X0, y + 8, CW, 30, shadow=False)
            p.para(
                r["name"],
                X0 + 12,
                y - 6,
                170,
                "Inter-SemiBold",
                SIZE["small"] + 0.5,
                max_lines=1,
                href=r["link"],
            )
            bx, bw = X0 + 200, CW - 270
            p.c.setFillColor(PAPER_TINT)
            p.c.roundRect(bx, y - 8, bw, 9, 4.5, stroke=0, fill=1)
            x = bx
            for key, color in (("demonstrated", BRAND), ("in_progress", MINT), ("claimed", GOLD_SOFT)):
                w = bw * max(0.0, r.get(key) or 0) / 100
                if w > 0.4:
                    p.c.setFillColor(color)
                    p.c.rect(x, y - 8, w, 9, stroke=0, fill=1)
                    x += w
            p.text(X1 - 12, y - 6, f"{num(r['readiness'])}%", "Inter-SemiBold", SIZE["body"], INK, right=True)
            y -= 36
        y -= 10
    focus = (d.get("actions") or [])[:3]
    if focus:
        y = p.strip(y, "▶", "Next month's focus", GOLD)
        for i, a in enumerate(focus, 1):
            p.card(X0, y + 8, CW, 30, shadow=False)
            p.badge(X0 + 18, y - 3, str(i), GOLD, FOREST, r=8)
            p.para(
                f"{a['title']} · {a['minutes']} min",
                X0 + 34,
                y - 6,
                CW - 60,
                "Inter-SemiBold",
                SIZE["small"] + 0.5,
                max_lines=1,
                href=a["link"],
            )
            p.text(X1 - 12, y - 6, "▸", "Sym", SIZE["small"], BRAND, right=True)
            y -= 36


# ── assembly ───────────────────────────────────────────────────────────────────────────────────

Page = tuple[str, str, Callable[[Pen], None]]


def plan_pages(doc: dict) -> list[Page]:
    """Which pages, in which order (spec §2.5–2.6): 3 fortnight, 6 monthly, 2 light, none quiet."""
    glance = ("p1", "How am I going", page_glance)
    behind = ("p2", "What is behind it", page_behind)
    nxt = ("p3", "Where to next", page_next)
    if doc["edition"] == "quiet":
        return []
    if doc["edition"] == "light":
        return [glance, nxt]
    if doc["kind"] == "monthly":
        return [
            ("m0", "Your month in numbers", page_numbers),
            glance,
            ("m1", "Your month", page_month),
            behind,
            ("m2", "Your direction", page_direction),
            nxt,
        ]
    return [glance, behind, nxt]


def render(doc: dict) -> bytes | None:
    pages = plan_pages(doc)
    if not pages:
        return None
    _register()
    buf = io.BytesIO()
    c = Canvas(buf, pagesize=A4, pageCompression=1)
    title = ("Monthly" if doc["kind"] == "monthly" else "Fortnight") + f" report · {doc['text']['window']}"
    c.setTitle(f"WePrepare · {title}")
    c.setAuthor("WePrepare")
    c.setSubject(doc["text"]["headline"])
    c.setCreator("WePrepare M24 Student In-Depth Analysis")
    c.showOutline()
    for i, (key, label, draw) in enumerate(pages):
        c.bookmarkPage(key)
        c.addOutlineEntry(label, key, level=0)
        pen = Pen(c, doc)
        draw(pen)
        dark = key == "m0"
        if i + 1 < len(pages):
            nxt_key, nxt_label, _ = pages[i + 1]
            pen.footer(i + 1, len(pages), f"Next: {nxt_label[0].lower()}{nxt_label[1:]}", nxt_key, dark=dark)
        else:
            pen.footer(i + 1, len(pages), dark=dark)
        c.showPage()
    c.save()
    return buf.getvalue()


def page_count(doc: dict) -> int:
    return len(plan_pages(doc))


__all__ = ["page_count", "plan_pages", "render", "link", "date"]
