"""Drafting conventions a reviewing engineer would mark up if they slipped.

Each test pins one convention that went wrong once:
- manual valves drawn with a lever or handwheel;
- a globe and a ball body that could not be told apart;
- an eccentric reducer tilted to meet the line, and drawn flat on the bottom at a pump suction;
- a cap big enough, and far enough from the pipe end, to read as an actuator dome.
"""

import re

import pytest

from conftest import EXAMPLES
from pidgen import cli, symbols
from pidgen.model import Item
from pidgen.symbol_map import VALVE_BODIES, symbol_for


@pytest.fixture(scope="module")
def c201_built(tmp_path_factory):
    out = tmp_path_factory.mktemp("c201-drafting")
    cli.build(str(EXAMPLES / "c201" / "model.json"), out, render=False)
    return out


@pytest.mark.parametrize("body", sorted(VALVE_BODIES))
def test_manual_valves_are_drawn_without_an_operator(body):
    _, act = symbol_for(Item(kind="valve", type=body))
    assert act is None


@pytest.mark.parametrize("sid", [s for s in symbols.catalog() if s.startswith("valves/bodies/")])
def test_bare_bodies_have_no_stem_left_in_the_air(sid):
    inner, a = symbols.load(sid)
    stem_x, stem_y = a["stem"]
    # No line of the body may end at the stem anchor: a bare body must not show a stem.
    for x1, y1, x2, y2 in re.findall(r'<line[^>]*?x1="([\d.]+)" y1="([\d.]+)" x2="([\d.]+)" y2="([\d.]+)"', inner):
        ends = {(float(x1), float(y1)), (float(x2), float(y2))}
        assert (stem_x, stem_y) not in ends, f"{sid} still draws a stem to {stem_x, stem_y}"


def test_composed_valve_has_its_stem():
    # One unbroken stroke from the body centre up into the actuator, with its own stroke set so
    # it can never render as a marker, an arrow or nothing at all.
    import re
    markup = symbols.compose("valves/bodies/globe", "valves/actuators/diaphragm")
    stems = re.findall(r'<line x1="24" y1="32" x2="24" y2="([\d.]+)" stroke="[^"]+" stroke-width="[\d.]+" data-stem="1"/>', markup)
    assert len(stems) == 1, markup
    assert float(stems[0]) <= 16, "the stem must reach the actuator, not stop short of it"


def test_globe_seat_is_solid_and_ball_is_hollow():
    globe, _ = symbols.load("valves/bodies/globe")
    ball, _ = symbols.load("valves/bodies/ball")
    assert re.search(r'<circle[^>]*fill="currentColor"', globe)
    assert not re.search(r'<circle[^>]*fill="currentColor"', ball)
    assert "<line" not in ball, "the ball body needs no bar to tell it from a globe"


@pytest.mark.parametrize("sid", ["fittings/reducer-eccentric", "fittings/reducer-eccentric-fob",
                                 "fittings/reducer-concentric"])
def test_reducer_ends_are_level(sid):
    a = symbols.anchors(sid)
    assert a["large"][1] == a["small"][1]


def test_library_check_rejects_a_tilting_symbol(monkeypatch):
    real = symbols._read

    def fake(sid):
        d = dict(real(sid))
        if sid == "fittings/reducer-eccentric":
            d["anchors"] = {**d["anchors"], "small": (44.0, 37.0)}
        return d

    monkeypatch.setattr(symbols, "_read", fake)
    assert symbols.check() >= 1


def test_cap_is_small_and_on_the_pipe_end():
    w, h = symbols.size("fittings/cap")
    inner, a = symbols.load("fittings/cap")
    assert w <= 24
    # The tail from the inlet to the cap is short.
    tail = re.search(r'<line[^>]*?x1="4" y1="32" x2="([\d.]+)"', inner)
    assert tail and float(tail.group(1)) - 4 <= 6


def test_built_sheets_never_tilt_an_inline_symbol(c201_built):
    for svg in c201_built.glob("PID-1*.svg"):
        text = svg.read_text(encoding="utf-8")
        for a, b, c, d in re.findall(r'matrix\(([-\d.e]+),([-\d.e]+),([-\d.e]+),([-\d.e]+),', text):
            a, b, c, d = (float(v) for v in (a, b, c, d))
            square = (abs(b) < 1e-6 and abs(c) < 1e-6) or (abs(a) < 1e-6 and abs(d) < 1e-6)
            assert square, f"{svg.name}: a symbol is drawn at an angle: matrix({a},{b},{c},{d})"


def test_suction_reducer_is_drawn_flat_on_top(c201_built):
    text = (c201_built / "PID-102.svg").read_text(encoding="utf-8")
    assert 'data-symbol="fittings/reducer-eccentric"' in text
    assert "FOT" in text
