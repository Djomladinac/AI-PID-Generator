"""One PDF for the whole set, one page per sheet, at the sheet's real size.

Each sheet is converted on its own, then the pages are joined in set order
(the legend sheet first):

1. cairosvg, when it and native Cairo are installed: vector output.
2. Headless Chrome or Edge printing the SVG: vector output, and the usual way
   on Windows, where pip does not supply Cairo.
3. Otherwise the sheet is rendered to PNG and embedded as an image. The PDF is
   then raster, and ``make_set`` says so.

Joining needs pypdf; without it, only a raster set can be made (with Pillow).
"""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
from pathlib import Path

UNITS_PER_INCH = 100


def _size_in(svg: Path) -> tuple[float, float]:
    head = svg.read_text(encoding="utf-8")[:600]
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
    w, h = (float(m.group(1)), float(m.group(2))) if m else (3400.0, 2200.0)
    return w / UNITS_PER_INCH, h / UNITS_PER_INCH


def _cairo(svg: Path, pdf: Path) -> bool:
    try:
        import cairosvg

        cairosvg.svg2pdf(url=str(svg), write_to=str(pdf))
        return pdf.is_file()
    except Exception:
        return False


def _chrome_pdf(svg: Path, pdf: Path) -> bool:
    from .draw import _chrome

    exe = _chrome()
    if not exe:
        return False
    w, h = _size_in(svg)
    page = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>@page{{size:{w:g}in {h:g}in;margin:0}}'
            f'html,body{{margin:0;padding:0}}img{{display:block;width:{w:g}in;height:{h:g}in}}</style></head>'
            f'<body><img src="{svg.resolve().as_uri()}"></body></html>')
    with tempfile.TemporaryDirectory() as tmp:
        html = Path(tmp) / "sheet.html"
        html.write_text(page, encoding="utf-8")
        cmd = [exe, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
               f"--print-to-pdf={pdf.resolve()}", html.resolve().as_uri()]
        try:
            subprocess.run(cmd, capture_output=True, timeout=120)
        except Exception:
            return False
    return pdf.is_file() and pdf.stat().st_size > 0


def sheet_pdf(svg, pdf) -> str:
    """Convert one sheet. Returns how: 'vector' or 'raster'. Raises if nothing works."""
    svg, pdf = Path(svg), Path(pdf)
    if pdf.exists():
        pdf.unlink()
    if _cairo(svg, pdf) or _chrome_pdf(svg, pdf):
        return "vector"
    from PIL import Image

    from .draw import render

    png = pdf.with_suffix(".png")
    render(str(svg), str(png), width=3400)
    w, _ = _size_in(svg)
    Image.open(png).convert("RGB").save(pdf, resolution=3400 / w)
    png.unlink(missing_ok=True)
    return "raster"


def make_set(svgs, out_pdf) -> str:
    """Join the sheets, in order, into one PDF. Returns a one-line description of what was made."""
    out_pdf = Path(out_pdf)
    hows = []
    with tempfile.TemporaryDirectory() as tmp:
        parts = []
        for k, svg in enumerate(svgs):
            p = Path(tmp) / f"{k:03d}.pdf"
            hows.append(sheet_pdf(svg, p))
            parts.append(p)
        try:
            from pypdf import PdfWriter
        except ImportError:
            PdfWriter = None
        if PdfWriter is not None:
            w = PdfWriter()
            for p in parts:
                w.append(str(p))
            with open(out_pdf, "wb") as fh:
                w.write(fh)
        elif len(parts) == 1:
            os.replace(parts[0], out_pdf)
        else:
            raise RuntimeError("joining sheets into one PDF needs pypdf (pip install pypdf)")
    kind = "vector" if all(h == "vector" for h in hows) else ("raster" if all(h == "raster" for h in hows) else "mixed")
    return f"{out_pdf.name}: {len(hows)} pages, {kind}"
