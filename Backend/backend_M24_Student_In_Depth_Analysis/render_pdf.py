"""The report, drawn (spec §6.5). One document in, a PDF out: 3 pages (fortnight), 6 (monthly), 2 (light).

Typography is the platform's own, as in M06's question bank: Lora for display, headings and the student's
quoted words; Inter for body and data; DejaVu Sans only for the few symbols Inter lacks (✓ ▸ ▲ ▼ ○ ◉).
The type scale (pt) is fixed and never shrinks to make room (§6.5.4); blocks have item budgets instead:

    hero 52 · headline 34 · h1 23 · quote 19 · h2 13 · body 10.5 · small 9 · caption 7.5

The rhythm is deliberate: page 1 is a poster (three sizes, white space), page 2 an analyst's page (two
columns, small multiples), page 3 a plan (one large action, the note). Every quote, action, role and win is a
link into the platform, so the PDF is a remote control rather than a dead end; the outline has a bookmark per
page, and a QR code opens the live report.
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
from .schedule import as_utc

W, H = A4
M = 16 * 72 / 25.4  # 16 mm margins
X0, X1 = M, W - M
CW = X1 - X0

INK = HexColor("#15191E")
SOFT = HexColor("#5B6570")
FAINT = HexColor("#98A2AD")
LINE = HexColor("#DDE2E7")
BRAND = HexColor("#1F7A5A")
BRAND_MID = HexColor("#3D9A73")
BRAND_SOFT = HexColor("#E7F3ED")
AMBER = HexColor("#C98A1B")
BAND = HexColor("#15191E")
PAPER_TINT = HexColor("#F5F7F8")

SIZE = {"hero": 52, "headline": 34, "h1": 23, "quote": 19, "h2": 13, "body": 10.5, "small": 9, "caption": 7.5}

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


class Pen:
    """A canvas with the page's house rules: margins, the type scale, links, wrapping."""

    def __init__(self, c: Canvas, doc: dict) -> None:
        self.c, self.doc = c, doc
        self.y = H - M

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
    ) -> float:
        self.font(name, size, color)
        w = pdfmetrics.stringWidth(s, name, size)
        if right:
            x -= w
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
    ) -> float:
        self.font(name, size, color)
        self.c.drawString(x, y, s.upper())
        return pdfmetrics.stringWidth(s.upper(), name, size)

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
        lines = simpleSplit(s, name, size, width)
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

    def rule(self, y: float, x0: float = X0, x1: float = X1, color: Color = LINE, width: float = 0.6) -> None:
        self.c.setStrokeColor(color)
        self.c.setLineWidth(width)
        self.c.line(x0, y, x1, y)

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
        if texture in ("solid-green-full",):
            c.setFillColor(BRAND)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture in ("solid-green",):
            c.setFillColor(BRAND_MID)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "solid-amber":
            c.setFillColor(AMBER)
            c.rect(x, y, w, h, stroke=0, fill=1)
        elif texture == "hatched":
            c.setFillColor(BRAND_SOFT)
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
        # a hairline between segments keeps them countable in greyscale
        c.setStrokeColor(white)
        c.setLineWidth(0.8)
        c.line(x + w, y, x + w, y + h)

    def masthead(self, label: str) -> None:
        d, t = self.doc, self.doc["text"]
        y = H - M + 2
        self.caps(X0, y, f"WePrepare · {label}", size=SIZE["caption"], color=BRAND)
        who = " · ".join(x for x in (d.get("name"), f"Issue {d['issue_no']}", t["window"]) if x)
        self.text(X1, y, who, "Inter-Medium", SIZE["caption"], SOFT, right=True)
        self.rule(y - 7, color=INK, width=0.9)
        self.y = y - 7

    def footer(self, page: int, total: int, note: str | None = None, to: str | None = None) -> None:
        y = M - 12
        self.rule(y + 11)
        self.text(X1, y, f"{page} / {total}", "Inter-Medium", SIZE["caption"], SOFT, right=True)
        if note and to:
            self.font("Inter-Medium", SIZE["caption"], BRAND)
            w = pdfmetrics.stringWidth(note, "Inter-Medium", SIZE["caption"])
            self.c.drawString(X0, y, note)
            self.font("Sym", SIZE["caption"], BRAND)
            self.c.drawString(X0 + w + 3, y, "▸")
            self.c.linkAbsolute("", to, Rect=(X0, y - 2, X0 + w + 12, y + 8), thickness=0)


# ── page 1: how am I going (the poster) ─────────────────────────────────────────────────────────


def page_glance(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    label = "Monthly report" if d["kind"] == "monthly" else "Fortnight report"
    p.masthead(label)
    y = p.y - 46
    y = p.para(t["headline"], X0, y, CW, "Lora-SemiBold", SIZE["headline"], leading=38, max_lines=4)
    if t.get("goal_line"):
        y = p.para(t["goal_line"], X0, y - 4, CW, "Inter", SIZE["body"], color=SOFT)
    for note in (t.get("first_note"), t.get("window_note")):
        if note:
            y = p.para(note, X0, y + 2, CW, "Inter-Italic", SIZE["small"], color=SOFT)
    y -= 8
    p.rule(y)

    # The fortnight in four numbers.
    a = d["activity"]
    hero = [
        (a["sessions"], "sessions"),
        (a["minutes"], "minutes in interviews"),
        (len(a.get("new_concepts", [])), "topics marked for\nthe first time"),
        (f"{a['days']}", f"days you practised\n(of {d['window']['days']})"),
    ]
    colw = CW / 4
    y -= 52
    for i, (value, caption) in enumerate(hero):
        x = X0 + i * colw
        p.text(x, y, str(value), "Inter-SemiBold", SIZE["hero"], INK if value not in (0, "0") else FAINT)
        cy = y - 14
        for line in caption.split("\n"):
            p.text(x + 2, cy, line, "Inter-Medium", SIZE["caption"], SOFT)
            cy -= 9.5
    y -= 44

    # What you earned: wins first, always above the reality (Amabile).
    p.caps(X0, y, "What you earned", size=SIZE["caption"] + 0.5)
    y -= 15
    wins = d.get("wins") or []
    if wins:
        for w in wins[:3]:
            ev = (d["facts"].get(w["fact"]) or {}).get("evidence") or []
            href = ev[0]["link"] if ev else None
            p.text(X0, y, "✓", "Sym", SIZE["body"], BRAND)
            p.para(w["text"], X0 + 15, y, CW - 30, "Inter-Medium", SIZE["body"], max_lines=1, href=href)
            if href:
                p.text(X1, y, "▸", "Sym", SIZE["small"], BRAND, right=True)
            y -= 16
    else:
        line = (
            (
                "Nothing to name yet: a win here is a topic that held or a commitment you kept, "
                "and this window "
                "didn't have one."
            )
            if a["sessions"]
            else "Nothing this fortnight."
        )
        y = p.para(line, X0, y, CW, "Inter", SIZE["small"], color=SOFT) - 2
    y -= 6

    # The one reality: a dark band, never first on the page, always with its evidence (§6.3.7).
    if t.get("reality"):
        lines = simpleSplit(t["reality"], "Inter-Medium", SIZE["body"], CW - 36)[:4]
        bh = 30 + len(lines) * 15
        p.c.setFillColor(BAND)
        p.c.roundRect(X0, y - bh, CW, bh, 3, stroke=0, fill=1)
        p.caps(X0 + 18, y - 17, "The reality", size=SIZE["caption"], color=HexColor("#9FD8BF"))
        ly = y - 33
        for line in lines:
            p.text(X0 + 18, ly, line, "Inter-Medium", SIZE["body"], white)
            ly -= 15
        goal = d.get("goal") or {}
        if goal.get("goal_id"):
            p.c.linkURL(link(f"/goals/{goal['goal_id']}"), (X0, y - bh, X1, y), relative=0, thickness=0)
        y -= bh + 18
    else:
        y -= 4

    # The eight attributes, as Core's mastery states (texture as well as colour: they survive greyscale).
    p.caps(X0, y, "Your eight attributes", size=SIZE["caption"] + 0.5)
    legend = [
        ("strong", "solid-green-full"),
        ("solid", "solid-green"),
        ("needs work", "solid-amber"),
        ("just started", "hatched"),
        ("not measured", "not_measured"),
    ]
    lx = X1
    for label, tex in reversed(legend):
        lw = pdfmetrics.stringWidth(label, "Inter", SIZE["caption"])
        lx -= lw
        p.text(lx, y, label, "Inter", SIZE["caption"], SOFT)
        lx -= 11
        p.segment(lx, y - 1, 8, 7, tex)
        lx -= 9
    y -= 18
    label_w, bar_w = 150, 150
    for attr in d["attributes"]:
        p.text(X0, y, attr["name"], "Inter-Medium", SIZE["small"], INK)
        bx, by, bh = X0 + label_w, y - 2.5, 10
        if attr["not_measured"]:
            p.segment(bx, by, bar_w, bh, "not_measured")
        elif not attr["segments"] and attr.get("pace_share") is not None:
            p.segment(bx, by, bar_w, bh, "dashed")
            share = max(0.0, min(1.0, attr["pace_share"]))
            if share > 0:
                p.segment(bx, by, bar_w * share, bh, "solid-green" if share >= 0.8 else "solid-amber")
        else:
            total = sum(s["n"] for s in attr["segments"]) or 1
            x = bx
            for s in attr["segments"]:
                w = bar_w * s["n"] / total
                p.segment(x, by, w, bh, s["texture"])
                x += w
        note = attr.get("delta_text") or attr.get("note") or ""
        p.para(
            note,
            bx + bar_w + 12,
            y,
            X1 - (bx + bar_w + 12),
            "Inter",
            SIZE["caption"] + 0.5,
            color=SOFT,
            max_lines=1,
        )
        y -= 19
    if t.get("light_note"):
        y = p.para(t["light_note"], X0, y - 4, CW, "Inter-Italic", SIZE["small"], color=SOFT)


# ── page 2: what is behind it (the analyst's page) ──────────────────────────────────────────────


def page_behind(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    p.masthead("What is behind it")
    y = p.y - 34
    p.text(X0, y, "What is behind it", "Lora-SemiBold", SIZE["h1"])
    y -= 26
    gap = 18
    colw = (CW - gap) / 2
    lx, rx = X0, X0 + colw + gap
    p.caps(lx, y, "Strengths (earned)", size=SIZE["caption"] + 0.5, color=BRAND)
    p.caps(rx, y, "Where it breaks", size=SIZE["caption"] + 0.5, color=AMBER)
    y -= 16
    ly = ry = y
    if d.get("strengths"):
        for i, s in enumerate(d["strengths"], 1):
            ly = p.para(
                f"{i}  {s['name']}", lx, ly, colw, "Inter-SemiBold", SIZE["body"], max_lines=1, href="/skills"
            )
            if s.get("quote"):
                ly = p.para(
                    f"“{s['quote']['quote']}”",
                    lx + 12,
                    ly,
                    colw - 12,
                    "Lora-Italic",
                    SIZE["small"] + 0.5,
                    color=INK,
                    max_lines=3,
                    href=s["quote"]["link"],
                )
            ly = p.para(
                f"Shown {s['observations']} times · {s['trend']}",
                lx + 12,
                ly,
                colw - 12,
                "Inter",
                SIZE["caption"] + 0.5,
                color=SOFT,
            )
            ly -= 6
    else:
        ly = p.para(t["no_strength"], lx, ly, colw, "Inter", SIZE["small"], color=SOFT)
    if d.get("breaks"):
        for i, b in enumerate(d["breaks"], 1):
            href = ((d["facts"].get(b["fact"]) or {}).get("evidence") or [{}])[0].get("link")
            ry = p.para(
                f"{i}  {b['name']}", rx, ry, colw, "Inter-SemiBold", SIZE["body"], max_lines=1, href=href
            )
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
                bits.append("it is core to your goal")
            if bits:
                ry = p.para(
                    " · ".join(bits) + ".",
                    rx + 12,
                    ry,
                    colw - 12,
                    "Inter",
                    SIZE["small"],
                    color=SOFT,
                    max_lines=3,
                )
            if b.get("quote"):
                ry = p.para(
                    f"“{b['quote']['quote']}”",
                    rx + 12,
                    ry,
                    colw - 12,
                    "Lora-Italic",
                    SIZE["small"] + 0.5,
                    max_lines=2,
                    href=b["quote"]["link"],
                )
            ry -= 6
    else:
        ry = p.para(t["no_break"], rx, ry, colw, "Inter", SIZE["small"], color=SOFT)
    y = min(ly, ry) - 14
    p.rule(y + 6)
    marked = d.get("marked") or []
    if marked:
        y -= 10
        p.caps(X0, y, "Every topic marked so far", size=SIZE["caption"] + 0.5)
        p.text(
            X1,
            y,
            "your skill graph's own words ▸",
            "Inter",
            SIZE["caption"],
            SOFT,
            right=True,
            href="/skills",
        )
        y -= 15
        half = (len(marked) + 1) // 2
        for col, items in enumerate((marked[:half], marked[half:])):
            cy = y
            cx = X0 + col * (colw + gap)
            for m in items:
                p.segment(cx, cy - 1.5, 9, 8, m["texture"])
                p.para(
                    m["name"],
                    cx + 15,
                    cy,
                    colw - 120,
                    "Inter-Medium",
                    SIZE["small"],
                    max_lines=1,
                    href="/skills",
                )
                tail = f"{m['label']} · {m['answers']} answer{'s' if m['answers'] != 1 else ''}"
                p.text(cx + colw, cy, tail, "Inter", SIZE["caption"] + 0.5, SOFT, right=True)
                cy -= 14
        y -= 14 * half + 8
        p.rule(y + 6)

    # Where answers drop: small multiples on one scale (§6.5.3).
    for panel in (d.get("drops") or [])[:2]:
        y -= 10
        p.caps(X0, y, panel["title"], size=SIZE["caption"] + 0.5)
        y -= 16
        for b in panel["buckets"]:
            p.text(X0, y, b["label"], "Inter", SIZE["small"], INK)
            bw = 200 * b["rate"] / 100
            p.c.setFillColor(BRAND_MID if b["label"] != panel["cliff"] else AMBER)
            p.c.rect(X0 + 110, y - 2, bw, 9, stroke=0, fill=1)
            p.text(X0 + 116 + bw, y, f"{b['rate']}%  ({b['n']})", "Inter-Medium", SIZE["caption"] + 0.5, SOFT)
            y -= 14
        y = (
            p.para(
                f"The cliff is at the {panel['cliff']}.",
                X0,
                y - 2,
                CW,
                "Inter-Italic",
                SIZE["small"],
                color=SOFT,
            )
            - 6
        )

    # The one line that cost the most (M19's signature element, per window).
    if d.get("one_line"):
        ol = d["one_line"]
        y -= 12
        p.caps(X0, y, "The one line that cost you most", size=SIZE["caption"] + 0.5)
        y -= 26
        top = y + 16
        y = p.para(
            f"“{ol['quote']}”",
            X0 + 14,
            y,
            CW - 14,
            "Lora-Italic",
            SIZE["quote"],
            leading=24,
            max_lines=3,
            href=ol["link"],
        )
        y = (
            p.para(
                f"Asked: {ol['question']}",
                X0 + 14,
                y + 4,
                CW - 14,
                "Inter",
                SIZE["caption"] + 0.5,
                color=SOFT,
                max_lines=2,
            )
            - 6
        )
        p.c.setFillColor(AMBER)
        p.c.rect(X0, y + 8, 3, top - y - 8, stroke=0, fill=1)

    # How you sounded: M17's habits over time.
    y -= 10
    p.caps(X0, y, "How you sounded", size=SIZE["caption"] + 0.5)
    y -= 16
    sounded = d.get("sounded") or {}
    if sounded.get("series"):
        x = X0
        for measure, s in sounded["series"].items():
            p.text(x, y, s["label"] or measure, "Inter", SIZE["caption"] + 0.5, SOFT)
            _spark(p, x, y - 22, 120, 16, s["values"])
            x += 170
        y -= 34
    if t.get("sounded"):
        y = p.para(t["sounded"], X0, y, CW, "Inter", SIZE["small"], color=SOFT, href="/coach/card")


def _spark(p: Pen, x: float, y: float, w: float, h: float, values: list[float]) -> None:
    if len(values) < 2:
        return
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    pts = [(x + w * i / (len(values) - 1), y + h * (v - lo) / span) for i, v in enumerate(values)]
    p.c.setStrokeColor(BRAND)
    p.c.setLineWidth(1.2)
    path = p.c.beginPath()
    path.moveTo(*pts[0])
    for pt in pts[1:]:
        path.lineTo(*pt)
    p.c.drawPath(path, stroke=1, fill=0)
    p.c.setFillColor(BRAND)
    p.c.circle(pts[-1][0], pts[-1][1], 1.8, stroke=0, fill=1)
    p.text(pts[-1][0] + 4, pts[-1][1] - 2, num(values[-1]), "Inter-Medium", SIZE["caption"], INK)


# ── page 3: where to next (the plan) ────────────────────────────────────────────────────────────


def page_next(p: Pen) -> None:
    d, t = p.doc, p.doc["text"]
    p.masthead("Where to next")
    y = p.y - 34
    p.text(X0, y, "Where to next", "Lora-SemiBold", SIZE["h1"])
    y -= 26

    # Roles: bullet graphs of M22's readiness, decomposed (§6.5.3).
    roles = d.get("roles") or []
    if roles:
        p.caps(X0, y, "Roles your evidence fits today", size=SIZE["caption"] + 0.5)
        y -= 17
        bar_x, bar_w = X0 + 190, 220
        for r in roles[:4]:
            tag = {"goal": "your goal", "within_reach": "within reach", "stretch": "stretch"}.get(
                r["relation"], ""
            )
            p.para(r["name"], X0, y, 182, "Inter-SemiBold", SIZE["small"] + 0.5, max_lines=1, href=r["link"])
            p.text(X0, y - 10, tag, "Inter", SIZE["caption"], BRAND if r["relation"] == "goal" else SOFT)
            p.c.setStrokeColor(LINE)
            p.c.setLineWidth(0.6)
            p.c.rect(bar_x, y - 3, bar_w, 11, stroke=1, fill=0)
            x = bar_x
            for key, tex in (
                ("demonstrated", "solid-green-full"),
                ("in_progress", "hatched"),
                ("claimed", "dashed"),
                ("unassessed", "dotted"),
            ):
                w = bar_w * max(0.0, r.get(key) or 0) / 100
                if w > 0.4:
                    p.segment(x, y - 3, w, 11, tex)
                    x += w
            p.c.setStrokeColor(INK)
            p.c.setLineWidth(1.4)
            p.c.line(bar_x + bar_w, y - 6, bar_x + bar_w, y + 11)
            p.text(bar_x + bar_w + 8, y, f"{num(r['readiness'])}%", "Inter-SemiBold", SIZE["body"], INK)
            if r.get("postings"):
                plural = "s" if r["postings"] != 1 else ""
                p.text(
                    X1,
                    y - 10,
                    f"in {r['postings']} campus posting{plural}",
                    "Inter",
                    SIZE["caption"],
                    SOFT,
                    right=True,
                )
            y -= 27
        y = (
            p.para(
                "Readiness counts what you have shown at your target level, not what is on your resume. "
                "Solid: shown · hatched: on its way · outline: only claimed.",
                X0,
                y,
                CW,
                "Inter-Italic",
                SIZE["caption"] + 0.5,
                color=SOFT,
            )
            - 8
        )

    # The one thing.
    actions = d.get("actions") or []
    primary = next((a for a in actions if a.get("primary")), None)
    if primary:
        p.rule(y + 4)
        y -= 14
        p.caps(X0, y, "The one thing · next 14 days", size=SIZE["caption"] + 0.5, color=BRAND)
        p.text(X1, y - 2, "◉", "Sym", 16, BRAND, right=True)
        y -= 25
        y = p.para(primary["title"], X0, y, CW - 40, "Lora-SemiBold", SIZE["quote"], leading=23, max_lines=2)
        if primary.get("detail"):
            y = p.para(
                primary["detail"], X0, y + 2, CW - 40, "Inter", SIZE["small"] + 0.5, color=SOFT, max_lines=2
            )
        label = f"Start · {primary['minutes']} min"
        bw = pdfmetrics.stringWidth(label, "Inter-SemiBold", SIZE["small"]) + 34
        p.c.setFillColor(BRAND)
        p.c.roundRect(X0, y - 14, bw, 20, 10, stroke=0, fill=1)
        p.text(X0 + 13, y - 7, label, "Inter-SemiBold", SIZE["small"], white)
        p.text(X0 + bw - 15, y - 7, "▸", "Sym", SIZE["small"], white)
        p.c.linkURL(link(primary["link"]), (X0, y - 14, X0 + bw, y + 6), relative=0, thickness=0)
        p.para(
            "Say you'll do it in the web report, and the next one tells you whether it happened.",
            X0 + bw + 12,
            y - 7,
            CW - bw - 12,
            "Inter-Italic",
            SIZE["caption"] + 0.5,
            color=SOFT,
            max_lines=2,
            href=f"/reports/{d.get('issue_id', '')}",
        )
        y -= 32
        others = [a for a in actions if not a.get("primary")]
        if others:
            p.text(X0, y, "Also, if there's time:", "Inter-Medium", SIZE["small"], SOFT)
            y -= 14
            for a in others:
                p.text(X0, y, "○", "Sym", SIZE["small"], BRAND)
                p.para(
                    f"{a['title']} · {a['minutes']} min",
                    X0 + 14,
                    y,
                    CW - 30,
                    "Inter",
                    SIZE["small"] + 0.5,
                    max_lines=1,
                    href=a["link"],
                )
                p.text(X1, y, "▸", "Sym", SIZE["small"], BRAND, right=True)
                y -= 14
        y -= 4

    # Last time you said you'd…
    if d.get("commitments_last"):
        p.text(X0, y, "Last time you said you'd:", "Inter-Medium", SIZE["small"], SOFT)
        x = X0 + 128
        for c in d["commitments_last"][:3]:
            mark = {"done": "✓", "not_done": "✗"}.get(c.get("outcome"), "·")
            p.text(x, y, mark, "Sym", SIZE["small"], BRAND if mark == "✓" else AMBER)
            x += 11 + p.text(x + 11, y, (c.get("title") or "")[:34], "Inter", SIZE["small"], INK) + 10
        y -= 18

    # Coming up.
    if d.get("coming_up"):
        parts = [f"{c['label']} · {day(c['date'])} ({c['days']} days)" for c in d["coming_up"]]
        p.text(X0, y, "Coming up:", "Inter-Medium", SIZE["small"], SOFT)
        p.para("   ".join(parts), X0 + 60, y, CW - 60, "Inter", SIZE["small"], max_lines=2)
        y -= 20

    # The closing note, signed.
    if t.get("closing"):
        p.rule(y + 6)
        y -= 16
        y = p.para(t["closing"], X0, y, CW - 10, "Lora-SemiBold", SIZE["h2"], leading=18, max_lines=4)
        p.text(X1, y + 2, f"— {t['signature']}", "Lora-Italic", SIZE["body"], SOFT, right=True)
        y -= 14

    # The method footer: how it was made, who can see it, and the live report.
    qr_size = 54
    fy = M + 22
    _qr(p, X1 - qr_size, fy - 6, qr_size, link(f"/reports/{d.get('issue_id', '')}"))
    p.para(t["method"], X0, fy + 30, CW - qr_size - 16, "Inter", SIZE["caption"], color=SOFT, max_lines=3)
    p.para(
        t["visibility"] + " Open your access log in Report settings.",
        X0,
        fy + 4,
        CW - qr_size - 16,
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


# ── the monthly pages ───────────────────────────────────────────────────────────────────────────


def page_numbers(p: Pen) -> None:
    """M0: your month in numbers. The one page made to be shared; only earned numbers, no comparisons."""
    d = p.doc
    m = d.get("monthly") or {}
    p.masthead("Your month in numbers")
    y = p.y - 60
    p.text(X0, y, "Your month", "Lora-SemiBold", SIZE["headline"])
    y -= 22
    p.text(X0, y, f"{m.get('days', 28)} days, in the numbers you earned", "Inter", SIZE["body"], SOFT)
    y -= 70
    nums = (m.get("numbers") or [])[:3]
    colw = CW / max(1, len(nums))
    for i, n in enumerate(nums):
        x = X0 + i * colw
        p.text(x, y, num(n["value"]), "Inter-SemiBold", SIZE["hero"] + 12, BRAND)
        p.para(n["unit"], x + 2, y - 16, colw - 14, "Inter-Medium", SIZE["small"], color=SOFT)
    if not nums:
        p.para(
            "A quiet month: no numbers to celebrate, and none invented.",
            X0,
            y,
            CW,
            "Lora-Italic",
            SIZE["quote"],
            color=SOFT,
        )
    y -= 70
    if m.get("wins"):
        p.caps(X0, y, "What you earned this month", size=SIZE["caption"] + 1, color=BRAND)
        y -= 20
        for f in m["wins"]:
            p.text(X0, y, "✓", "Sym", SIZE["h2"], BRAND)
            y = p.para(f, X0 + 20, y, CW - 20, "Lora-SemiBold", SIZE["h2"] + 1, max_lines=2) - 4
    if m.get("best_day"):
        y -= 18
        p.caps(X0, y, "Your month's shape", size=SIZE["caption"] + 1, color=BRAND)
        y -= 20
        p.para(f"{m['best_day']}s were your day.", X0, y, CW, "Lora-Italic", SIZE["quote"])
    p.text(
        X0,
        M + 6,
        "Share this page from the web report: only this page, and only the numbers you tick.",
        "Inter-Italic",
        SIZE["caption"] + 0.5,
        SOFT,
        href=f"/reports/{d.get('issue_id', '')}",
    )


def page_month(p: Pen) -> None:
    """M1: your month, the trend."""
    d = p.doc
    m = d.get("monthly") or {}
    p.masthead("Your month")
    y = p.y - 34
    p.text(X0, y, "Your month", "Lora-SemiBold", SIZE["h1"])
    y -= 30
    p.caps(X0, y, "When you practised", size=SIZE["caption"] + 0.5)
    y -= 14
    dates = set(d["activity"].get("dates") or [])
    end = as_utc(d["window"]["end"]).date()
    start = end - timedelta(days=m.get("days", 28))
    first = start - timedelta(days=start.weekday())
    for i, name in enumerate(("M", "T", "W", "T", "F", "S", "S")):
        p.text(X0 + 60 + i * 22, y, name, "Inter-Medium", SIZE["caption"], SOFT)
    y -= 6
    cur, row = first, 0
    while cur < end:
        p.text(X0, y - 12 - row * 20, f"wk {row + 1}", "Inter", SIZE["caption"], SOFT)
        for i in range(7):
            dday = cur + timedelta(days=i)
            x = X0 + 58 + i * 22
            yy = y - 18 - row * 20
            if start <= dday < end:
                if dday.isoformat() in dates:
                    p.c.setFillColor(BRAND)
                    p.c.roundRect(x, yy, 15, 15, 2, stroke=0, fill=1)
                else:
                    p.c.setStrokeColor(LINE)
                    p.c.roundRect(x, yy, 15, 15, 2, stroke=1, fill=0)
        cur += timedelta(days=7)
        row += 1
    y -= 28 + row * 20
    series = [s for s in m.get("readiness_series") or [] if s.get("readiness") is not None]
    if len(series) >= 2:
        p.caps(X0, y, "Goal readiness across the month", size=SIZE["caption"] + 0.5)
        y -= 16
        first_r, last_r = series[0]["readiness"], series[-1]["readiness"]
        p.text(X0, y, f"{num(first_r)}% → {num(last_r)}%", "Lora-SemiBold", SIZE["quote"], INK)
        y -= 26
    for label, item, color in (
        ("The month's biggest move", m.get("biggest_move"), BRAND),
        ("The month's stuck point", m.get("stuck"), AMBER),
    ):
        if item:
            p.caps(X0, y, label, size=SIZE["caption"] + 0.5, color=color)
            y -= 20
            y = (
                p.para(
                    item["text"],
                    X0,
                    y,
                    CW,
                    "Lora-SemiBold",
                    SIZE["h2"],
                    leading=18,
                    max_lines=3,
                    href="/skills",
                )
                - 14
            )
    sounded = d.get("sounded") or {}
    if sounded.get("series"):
        p.caps(X0, y, "How you sounded across the month", size=SIZE["caption"] + 0.5)
        y -= 16
        x = X0
        for measure, s in sounded["series"].items():
            p.text(x, y, s["label"] or measure, "Inter", SIZE["caption"] + 0.5, SOFT)
            _spark(p, x, y - 30, 130, 22, s["values"])
            x += 170


def page_direction(p: Pen) -> None:
    """M2: your direction: on track or not yet, against the nearest deadline (never a probability)."""
    d, t = p.doc, p.doc["text"]
    p.masthead("Your direction")
    y = p.y - 34
    p.text(X0, y, "Your direction", "Lora-SemiBold", SIZE["h1"])
    y -= 30
    if t.get("reality") and (d.get("reality") or {}).get("kind") in ("deadline_gap", "not_started"):
        p.caps(X0, y, "Not yet on track", size=SIZE["small"], color=AMBER)
        y -= 18
        y = p.para(t["reality"], X0, y, CW, "Lora-SemiBold", SIZE["h2"] + 1, leading=19) - 10
    else:
        p.caps(X0, y, "On track as far as the evidence goes", size=SIZE["small"], color=BRAND)
        y -= 22
    roles = d.get("roles") or []
    if roles:
        p.caps(X0, y, "Role fit this month", size=SIZE["caption"] + 0.5)
        y -= 18
        for r in roles[:4]:
            p.para(r["name"], X0, y, 180, "Inter-Medium", SIZE["body"], max_lines=1, href=r["link"])
            bx, bw = X0 + 190, 220
            p.c.setStrokeColor(LINE)
            p.c.rect(bx, y - 3, bw, 11, stroke=1, fill=0)
            x = bx
            for key, tex in (
                ("demonstrated", "solid-green-full"),
                ("in_progress", "hatched"),
                ("claimed", "dashed"),
            ):
                w = bw * max(0.0, r.get(key) or 0) / 100
                if w > 0.4:
                    p.segment(x, y - 3, w, 11, tex)
                    x += w
            p.text(bx + bw + 8, y, f"{num(r['readiness'])}%", "Inter-SemiBold", SIZE["body"])
            y -= 20
        y -= 10
    focus = (d.get("actions") or [])[:3]
    if focus:
        p.caps(X0, y, "Next month's focus", size=SIZE["caption"] + 0.5)
        y -= 18
        for i, a in enumerate(focus, 1):
            y = (
                p.para(
                    f"{i}   {a['title']} · {a['minutes']} min",
                    X0,
                    y,
                    CW - 20,
                    "Inter-Medium",
                    SIZE["body"],
                    max_lines=1,
                    href=a["link"],
                )
                - 4
            )


# ── assembly ────────────────────────────────────────────────────────────────────────────────────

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
        if i + 1 < len(pages):
            nxt_key, nxt_label, _ = pages[i + 1]
            pen.footer(i + 1, len(pages), f"Next: {nxt_label[0].lower()}{nxt_label[1:]}", nxt_key)
        else:
            pen.footer(i + 1, len(pages))
        c.showPage()
    c.save()
    return buf.getvalue()


def page_count(doc: dict) -> int:
    return len(plan_pages(doc))


__all__ = ["page_count", "plan_pages", "render", "link", "date"]
