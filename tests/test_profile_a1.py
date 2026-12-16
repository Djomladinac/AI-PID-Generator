"""The isa-a1-metric profile: ISA-5.1 on ISO A1 sheets, ISO 5457 zones, DN pipe sizes."""

import re

import pytest

from conftest import EXAMPLES
from pidgen import cli
from pidgen.furniture import Geometry
from pidgen.model import Line
from pidgen.profile import Profile, geometry_for_size, nps_to_dn


@pytest.fixture(scope="module")
def a1():
    return Profile.load("isa-a1-metric")


def _line(**kw):
    base = dict(seq="1001", size=3, service="PL", spec="B1A", fluid="X", to="a:b")
    base.update(kw)
    return Line.model_validate({"from": "c:d", **base})


@pytest.mark.parametrize("kw, text", [
    ({}, "DN80-PL-1001-B1A"),
    ({"insulation": "IH"}, "DN80-PL-1001-B1A-IH"),
    ({"size": 1.5, "service": "LS", "seq": "2001", "spec": "S1A", "insulation": "IP"}, "DN40-LS-2001-S1A-IP"),
    ({"size": 0.75}, "DN20-PL-1001-B1A"),
])
def test_dn_line_number_round_trip(a1, kw, text):
    ln = _line(**kw)
    assert a1.line_number(ln) == text
    d = a1.parse_line_number(text)
    assert d["size"] == ln.size and d["service"] == ln.service and d["seq"] == ln.seq
    assert d["spec"] == ln.spec and d["insulation"] == ln.insulation


def test_dn_is_a_lookup_not_a_conversion():
    assert nps_to_dn(3) == 80 and nps_to_dn(1.5) == 40 and nps_to_dn(4) == 100
    with pytest.raises(ValueError):
        nps_to_dn(2.75)


def test_unknown_dn_does_not_parse(a1):
    assert a1.parse_line_number("DN77-PL-1001-B1A") is None


def test_size_text(a1):
    assert a1.size_text(3) == "DN80" and a1.size_text(None) == "?"
    assert Profile.load("isa-ansi-d").size_text(3) == '3"'


def test_ansi_geometry_unchanged():
    assert Profile.load("isa-ansi-d").geometry() == Geometry()


def test_a1_geometry_and_iso_zones(a1):
    g = a1.geometry()
    assert (g.w, g.h) == (3311, 2339)  # 841 x 594 mm at 100 units to the inch
    assert g.cols == 16 and g.rows == "ABCDEFGHJKLM"
    x0, y0, x1, y1 = g.frame
    assert g.zone_of(x0 + 1, y0 + 1) == "A1"      # ISO 5457: top left
    assert g.zone_of(x1 - 1, y1 - 1) == "M16"     # bottom right
    for z in ("A1", "C7", "M16"):
        assert g.zone_of(*g.zone_center(z)) == z
    assert geometry_for_size(3311, 2339) == g


def test_ansi_zones_still_count_from_the_right():
    g = Geometry()
    x0, y0, x1, y1 = g.frame
    assert g.zone_of(x0 + 1, y0 + 1) == "D8" and g.zone_of(x1 - 1, y1 - 1) == "A1"


def test_build_tk101_on_a1(tmp_path):
    out = tmp_path / "out"
    cli.build(EXAMPLES / "tk101" / "model.json", out, profile_name="isa-a1-metric", render=False)
    svg = (out / "PID-101.svg").read_text(encoding="utf-8")
    assert 'viewBox="0 0 3311 2339"' in svg
    assert "DN80-PL-1001-B1A-IH" in svg
    assert re.search(r"DN\d+xDN\d+", svg)                    # reducers in DN
    head = (out / "lists" / "line-list.csv").read_text(encoding="utf-8-sig").splitlines()[0]
    assert "Size (DN)" in head
    # the drawing-area edge check runs on A1 too (tk101 is laid out for ANSI D, so it finds something)
    assert "crosses the edge of the drawing area" in (out / "review.md").read_text(encoding="utf-8")
