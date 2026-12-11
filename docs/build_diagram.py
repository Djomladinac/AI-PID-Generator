"""Draw docs/how-it-works.svg, the diagram at the top of the README's "How it works".

Run:  python docs/build_diagram.py

Edit only the CONTENT section. Everything below it lays the boxes out on a grid,
so boxes in a row share one height and arrows are always straight.

Box kinds (colour and the small label at the top of each box):
    "in"      you provide        your files and inputs
    "you"     you decide         a step where the user approves or answers
    "claude"  Claude             reading, judgement, writing
    "script"  tested scripts     arithmetic, building, checking: same result every time
    "out"     you get            the files or answers that come out

Arrows join boxes in the same row (horizontal) or the same column (vertical).
A diagonal arrow raises an error: move a box instead. LOOPS draw a return arrow
underneath a row, for steps that send work back (for example a QA check).
No third-party packages are needed.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from xml.sax.saxutils import escape

# ---------------------------------------------------------------- CONTENT ---
TITLE = "How the AI P&ID Generator works"
DESC = ("You give a process description in plain language, or a PFD. Claude designs the P&ID as a plant model, "
        "applying a written practice rulebook; tested scripts check it against the rules and draw "
        "the sheets; Claude reviews the drawings and fixes the model until the checks are clean; "
        "you get the P&ID set, its lists and a DEXPI file.")

BOXES = [
    ("input",  0, 0, "in",     None, "Your process",        "A process description in plain language, or a PFD."),
    ("design", 1, 0, "claude", 1,    "Claude designs it",   "Writes every valve, line and instrument, giving a reason for each judgment call."),
    ("rules",  2, 0, "script", 2,    "Practice checks",     "Rules list what is missing, such as a check valve or a car-sealed relief block."),
    ("draw",   3, 0, "script", 3,    "Draw the set",        "Lays out the sheets, pairs the off-page connectors and checks the drawing."),
    ("review", 3, 1, "claude", 4,    "Claude reviews it",   "Looks at close-ups of every sheet and fixes the model, not the drawing."),
    ("out",    2, 1, "out",    None, "Your P&ID set",       "Sheets as SVG and PDF, the lists and a DEXPI file."),
]
ARROWS = [("input", "design"), ("design", "rules"), ("rules", "draw"), ("draw", "review"), ("review", "out")]
LOOPS = [("rules", "design", "findings go back to Claude")]
# ----------------------------------------------------------- END CONTENT ---

COL_W, COL_GAP, MARGIN = 236, 56, 24
PAD, BADGE_R = 16, 13
TITLE_SIZE, BODY_SIZE, TAG_SIZE = 17, 14, 11
TITLE_LH, BODY_LH = 22, 19
LOOP_DROP = 34          # how far a loop path drops below its row
ROW_GAP_PLAIN, ROW_GAP_LOOP = 56, 86
FONT = '-apple-system, "Segoe UI", Helvetica, Arial, sans-serif'
INK, MUTED, ARROW, BG = "#1e293b", "#475569", "#64748b", "#f8fafc"
KINDS = {  # stroke, fill, tag text, legend text
    "in":     ("#2563eb", "#eff6ff", "YOU PROVIDE",    "your inputs"),
    "you":    ("#7c3aed", "#f5f3ff", "YOU DECIDE",     "you review or approve"),
    "claude": ("#c2410c", "#fff7ed", "CLAUDE",         "Claude: reading and judgement"),
    "script": ("#15803d", "#f0fdf4", "TESTED SCRIPTS", "tested scripts: same result every time"),
    "out":    ("#475569", "#ffffff", "YOU GET",        "what you get"),
}
# Average glyph width as a share of font size, kept on the generous side so the
# estimate errs towards wrapping early rather than text running off a box.
CHAR_W = {"title": 0.57, "body": 0.51, "tag": 0.68}


@dataclass
class Box:
    id: str
    col: int
    row: int
    kind: str
    num: int | None
    title: str
    body: str
    x: float = 0
    y: float = 0
    h: float = 0
    title_lines: list[str] | None = None
    body_lines: list[str] | None = None


def text_width(s: str, size: float, style: str) -> float:
    return len(s) * size * CHAR_W[style]


def wrap(text: str, size: float, style: str, width: float) -> list[str]:
    lines: list[str] = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            if text_width(word, size, style) > width:
                raise ValueError(f"word too long for a box: {word!r}. Shorten it or widen COL_W.")
            trial = f"{cur} {word}".strip()
            if text_width(trial, size, style) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def layout(boxes: list[Box]) -> tuple[float, float, dict[int, tuple[float, float]]]:
    ids = [b.id for b in boxes]
    if len(set(ids)) != len(ids):
        raise ValueError("two boxes share an id")
    cells = [(b.col, b.row) for b in boxes]
    if len(set(cells)) != len(cells):
        raise ValueError("two boxes share a grid cell")
    for b in boxes:
        if b.kind not in KINDS:
            raise ValueError(f"{b.id}: unknown kind {b.kind!r}; use one of {', '.join(KINDS)}")
        inner = COL_W - 2 * PAD - (2 * BADGE_R + 8 if b.num is not None else 0)
        b.title_lines = wrap(b.title, TITLE_SIZE, "title", inner)
        b.body_lines = wrap(b.body, BODY_SIZE, "body", COL_W - 2 * PAD)
    nrows = max(b.row for b in boxes) + 1
    ncols = max(b.col for b in boxes) + 1
    loop_rows = {next(b.row for b in boxes if b.id == f) for f, _, _ in LOOPS}
    rows: dict[int, tuple[float, float]] = {}
    y = MARGIN
    for r in range(nrows):
        in_row = [b for b in boxes if b.row == r]
        h = max((PAD + TAG_SIZE + 10 + len(b.title_lines) * TITLE_LH + 8
                 + len(b.body_lines) * BODY_LH + PAD) for b in in_row) if in_row else 0
        rows[r] = (y, h)
        y += h + (ROW_GAP_LOOP if r in loop_rows else ROW_GAP_PLAIN)
    for b in boxes:
        b.x = MARGIN + b.col * (COL_W + COL_GAP)
        b.y, b.h = rows[b.row]
    width = 2 * MARGIN + ncols * COL_W + (ncols - 1) * COL_GAP
    height = y - (ROW_GAP_LOOP if (nrows - 1) in loop_rows else ROW_GAP_PLAIN) + \
        (LOOP_DROP + 26 if (nrows - 1) in loop_rows else 0) + 26 + 40
    return width, height, rows


def svg_text(x, y, s, size, fill, weight="400", anchor="start", spacing=None) -> str:
    extra = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def draw_box(b: Box) -> list[str]:
    stroke, fill, tag, _ = KINDS[b.kind]
    out = [f'<rect x="{b.x:.0f}" y="{b.y:.0f}" width="{COL_W}" height="{b.h:.0f}" rx="12" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
    ty = b.y + PAD + TAG_SIZE - 2
    out.append(svg_text(b.x + PAD, ty, tag, TAG_SIZE, stroke, "700", spacing="0.6"))
    ty += 10
    tx = b.x + PAD
    if b.num is not None:
        cy = ty + TITLE_LH / 2 + 1
        out.append(f'<circle cx="{tx + BADGE_R:.0f}" cy="{cy:.0f}" r="{BADGE_R}" fill="{stroke}"/>')
        out.append(svg_text(tx + BADGE_R, cy + 5, str(b.num), 14, "#ffffff", "700", "middle"))
        tx += 2 * BADGE_R + 8
    for ln in b.title_lines:
        ty += TITLE_LH
        out.append(svg_text(tx, ty - 5, ln, TITLE_SIZE, INK, "700"))
    ty += 8
    for ln in b.body_lines:
        ty += BODY_LH
        out.append(svg_text(b.x + PAD, ty - 4, ln, BODY_SIZE, MUTED))
    return out


def draw_arrow(a: Box, b: Box, boxes: list[Box]) -> str:
    if a.row == b.row:
        step = 1 if b.col > a.col else -1
        blocked = [c.id for c in boxes if c.row == a.row and min(a.col, b.col) < c.col < max(a.col, b.col)]
        x1 = a.x + (COL_W if step > 0 else 0)
        x2 = b.x + (0 if step > 0 else COL_W)
        y1 = y2 = a.y + a.h / 2
    elif a.col == b.col:
        step = 1 if b.row > a.row else -1
        blocked = [c.id for c in boxes if c.col == a.col and min(a.row, b.row) < c.row < max(a.row, b.row)]
        x1 = x2 = a.x + COL_W / 2
        y1 = a.y + (a.h if step > 0 else 0)
        y2 = b.y + (0 if step > 0 else b.h)
    else:
        raise ValueError(f"arrow {a.id} -> {b.id} would be diagonal: put both boxes in one row or one column")
    if blocked:
        raise ValueError(f"arrow {a.id} -> {b.id} would pass through {', '.join(blocked)}")
    # Stop short of the target so the arrowhead sits just outside its border.
    if y1 == y2:
        x2 -= 4 * (1 if x2 > x1 else -1)
    else:
        y2 -= 4 * (1 if y2 > y1 else -1)
    return (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{ARROW}" '
            f'stroke-width="2.5" marker-end="url(#arrow)"/>')


def draw_loop(a: Box, b: Box, label: str, rows: dict[int, tuple[float, float]]) -> list[str]:
    if a.row != b.row:
        raise ValueError(f"loop {a.id} -> {b.id}: both boxes must be in the same row")
    ry, rh = rows[a.row]
    bottom = ry + rh
    xa, xb = a.x + COL_W / 2, b.x + COL_W / 2
    yl = bottom + LOOP_DROP
    path = f"M{xa:.0f},{bottom:.0f} V{yl:.0f} H{xb:.0f} V{bottom + 4:.0f}"
    mid = (xa + xb) / 2
    return [f'<path d="{path}" fill="none" stroke="{ARROW}" stroke-width="2" stroke-dasharray="6 5" '
            f'marker-end="url(#arrow)"/>',
            svg_text(mid, yl + 20, label, 13, MUTED, "400", "middle")]


def main() -> int:
    boxes = [Box(*row) for row in BOXES]
    by_id = {b.id: b for b in boxes}
    for f, t in ARROWS:
        if f not in by_id or t not in by_id:
            raise ValueError(f"arrow names an unknown box: {f} -> {t}")
    width, height, rows = layout(boxes)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
         f'width="{width:.0f}" height="{height:.0f}" role="img" aria-labelledby="t d" font-family=\'{FONT}\'>',
         f'<title id="t">{escape(TITLE)}</title>',
         f'<desc id="d">{escape(DESC)}</desc>',
         '<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
         f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ARROW}"/></marker></defs>',
         f'<rect x="0" y="0" width="{width:.0f}" height="{height:.0f}" rx="16" fill="{BG}"/>']
    for b in boxes:
        o += draw_box(b)
    for f, t in ARROWS:
        o.append(draw_arrow(by_id[f], by_id[t], boxes))
    for f, t, label in LOOPS:
        if text_width(label, 13, "body") > abs(by_id[f].x - by_id[t].x) + COL_W:
            raise ValueError(f"loop label too long for the space under the boxes: {label!r}")
        o += draw_loop(by_id[f], by_id[t], label, rows)

    # Legend: only the kinds this diagram uses, in a fixed order.
    used = [k for k in KINDS if any(b.kind == k for b in boxes)]
    lx, ly = MARGIN, height - 26
    for k in used:
        stroke, fill, _, text = KINDS[k]
        o.append(f'<rect x="{lx}" y="{ly - 12}" width="16" height="16" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        o.append(svg_text(lx + 24, ly + 1, text, 13, MUTED))
        lx += 24 + text_width(text, 13, "body") + 28
    if lx - 28 > width - MARGIN:
        raise ValueError("legend is wider than the diagram: add a column or shorten KINDS legend text")
    o.append("</svg>")

    ncols = max(b.col for b in boxes) + 1
    if ncols > 4:
        print(f"warning: {ncols} columns. GitHub shows README images about 880px wide, so the "
              "text will be small. Use at most 4 columns and a second row.", file=sys.stderr)

    out = Path(__file__).with_name("how-it-works.svg")
    out.write_text("\n".join(o) + "\n", encoding="utf-8")
    print(f"wrote {out} ({width:.0f} x {height:.0f}px, {len(boxes)} boxes, "
          f"{len(ARROWS)} arrows, {len(LOOPS)} loops)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as e:
        print(f"diagram error: {e}", file=sys.stderr)
        sys.exit(1)
