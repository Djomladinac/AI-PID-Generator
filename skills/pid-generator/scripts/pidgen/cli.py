"""Build a P&ID set from a model and review it.

    python -m pidgen build model.json -o out/ [--no-render] [--profile NAME]

One build is one round of the review loop:

1. ``check_model``: engineering practices, before anything is drawn.
2. Each sheet is drawn to ``out/<drawing number>.svg``.
3. ``check_drawing``: the drawing says what the model says.
4. ``check_layout``: nothing overlaps, crosses or dangles.
5. Unless ``--no-render``, each sheet is rendered to PNG and cut into close-up
   crops in ``out/review/`` for the visual review.
6. ``out/review.md`` lists every finding with its zone, the crops to look at,
   and the assumptions register.

Fix what the review finds in the model or its layout hints, never in the SVG,
and build again. The exit code is the number of findings that block issue:
model errors plus drawing, layout and builder findings, capped at 125. Model
warnings are listed but do not count.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

from pydantic import ValidationError

from . import check_drawing, check_layout, check_model, draw
from .model import load
from .profile import Profile
from .sheet import SheetBuilder

CROP_GRID = (3, 2)   # columns x rows over the drawing area


def _file_stem(number: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "", number.replace("&", "")) or "sheet"


def _crops(png, out_dir, stem, geometry, width):
    """Cut the drawing area into overlapping close-ups, named by the zones they cover."""
    try:
        from PIL import Image
    except ImportError:
        return []
    im = Image.open(png).convert("RGB")
    k = im.width / geometry.w
    x0, y0, x1, y1 = geometry.draw_area
    y0 = geometry.frame[1]
    cols, rows = CROP_GRID
    cw, rh = (x1 - x0) / cols, (y1 - y0) / rows
    pad = 60
    made = []
    for r in range(rows):
        for c in range(cols):
            bx0, by0 = x0 + c * cw - pad, y0 + r * rh - pad
            bx1, by1 = x0 + (c + 1) * cw + pad, y0 + (r + 1) * rh + pad
            z0 = geometry.zone_of(bx0 + pad, by0 + pad)
            z1 = geometry.zone_of(bx1 - pad - 1, by1 - pad - 1)
            box = tuple(int(v * k) for v in (max(0, bx0), max(0, by0), min(geometry.w, bx1), min(geometry.h, by1)))
            crop = im.crop(box)
            scale = 1400 / crop.width
            crop = crop.resize((1400, int(crop.height * scale)), Image.LANCZOS)
            name = f"{stem}-{z0}-{z1}.png"
            crop.save(out_dir / name)
            made.append((name, f"{z0} to {z1}"))
    return made


def build(model_path, out, profile_name=None, render=True, width=3400) -> int:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    try:
        model = load(model_path)
    except ValidationError as e:
        print(f"model does not validate:\n{e}")
        return 1
    profile = Profile.load(profile_name or model.profile)
    md = [f"# Review: {model.title}", "", f"Model: `{model_path}`", ""]
    blocking = 0

    findings = check_model.check(model, profile)
    errors = [f for f in findings if f.severity == "error"]
    blocking += len(errors)
    md += ["## 1. Engineering practices (check_model)", ""]
    md += [f"- `{f.severity}` **{f.rule}** {f.where}: {f.message}" for f in findings] or ["None."]
    md.append("")

    sheets = model.sheets or [None]
    summary = []
    for no, sh in enumerate(sheets, 1):
        number = sh.number if sh else "P&ID-001"
        stem = _file_stem(number)
        b = SheetBuilder(model, profile, number if sh else None, sheet_no=no, sheet_count=len(sheets))
        svg = out / f"{stem}.svg"
        b.save(svg)
        drawn = check_drawing.check(model, svg, profile, number if sh else None)
        layout, _ = check_layout.find(str(svg))
        blocking += len(b.issues) + len(drawn) + len(layout)
        summary.append((number, len(b.issues), len(drawn), len(layout)))
        md += [f"## {number}", "", f"Sheet: `{svg.name}`", ""]
        md += ["### Builder (what it could not place well)", ""]
        md += [f"- {x}" for x in b.issues] or ["None."]
        md += ["", "### Drawing against model (check_drawing)", ""]
        md += [f"- **{f.rule}** {f.where}: {f.message}" for f in drawn] or ["None."]
        md += ["", "### Layout (check_layout)", ""]
        md += [f"- {x} [zone {_zone_in(x, b.g)}]" if _zone_in(x, b.g) else f"- {x}" for x in layout] or ["None."]
        if render:
            png = out / f"{stem}.png"
            try:
                draw.render(str(svg), str(png), width=width)
                rev = out / "review"
                rev.mkdir(exist_ok=True)
                crops = _crops(png, rev, stem, b.g, width)
                md += ["", "### Visual review", "",
                       f"Look at `{png.name}` whole, then at each close-up, against "
                       "`references/review-checklist.md`:", ""]
                md += [f"- `review/{n}` (zones {z})" for n, z in crops]
            except Exception as e:  # rendering is optional; the checks above are not
                md += ["", f"Rendering failed: {e}"]
        md.append("")

    reg = check_model.basis_register(model)
    md += ["## Assumptions register", ""]
    md += [f"- {w} ({r}): {why}" for w, r, why in reg] or ["None recorded."]
    md += ["", "## Holds", ""] + ([f"- {h}" for h in model.holds] or ["None."])
    md.append("")
    (out / "review.md").write_text("\n".join(md), encoding="utf-8", newline="\n")

    print(f"model: {len(errors)} errors, {len(findings) - len(errors)} warnings")
    for number, nb, nd, nl in summary:
        print(f"{number}: builder {nb}, drawing {nd}, layout {nl}")
    print(f"review: {out / 'review.md'}")
    return min(blocking, 125)


def _zone_in(finding, g):
    m = re.search(r"at \((\d+(?:\.\d+)?),\s*(\d+(?:\.\d+)?)\)", finding)
    return g.zone_of(float(m.group(1)), float(m.group(2))) if m else ""


#: Subcommands that are another module's command line.
DELEGATES = {
    "check": ("check_model", "check the model against the practice rules"),
    "elaborate": ("elaborate", "add what the practice rules demand and the model lacks"),
    "expand": ("templates", "expand template calls; --list shows the templates"),
}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in DELEGATES:
        import importlib

        mod = importlib.import_module(f".{DELEGATES[argv[0]][0]}", __package__)
        return mod.main(argv[1:])
    ap = argparse.ArgumentParser(prog="pidgen", description=__doc__.split("\n\n")[0],
                                 epilog="Also: " + "; ".join(f"pidgen {k}: {v[1]}" for k, v in DELEGATES.items()))
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="draw every sheet, check it and write review.md")
    b.add_argument("model")
    b.add_argument("-o", "--out", default="out")
    b.add_argument("--profile")
    b.add_argument("--no-render", action="store_true", help="skip PNG and close-ups (CI, or no renderer)")
    a = ap.parse_args(argv)
    if a.cmd == "build":
        return build(a.model, a.out, a.profile, render=not a.no_render)
    return 2


if __name__ == "__main__":
    sys.exit(main())
