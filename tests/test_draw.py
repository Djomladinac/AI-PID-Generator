"""The drawing engine carried over from the PFD generator still draws a clean sheet."""

from pidgen import check_layout
from pidgen.draw import PID


def test_small_sheet_draws_and_passes_layout_check(tmp_path):
    d = PID(1400, 940)
    d.title("SMOKE TEST", "pidgen scaffold")
    p = d.pump(700, 760, "P-101")
    v = d.vessel(300, 300, 460, 620)
    d.route(v["bottom"], p["suction"])
    out = tmp_path / "smoke.svg"
    d.save(str(out))
    text = out.read_text(encoding="utf-8")
    assert text.startswith("<svg") or text.startswith("<?xml")
    assert "P-101" in text
    assert check_layout.check(str(out)) == 0  # returns the number of findings
