"""The CT-601 cooling water set: tower and pumps, water treatment, and the exchangers it cools.

It is the one example where a signal ends on a machine (the fan motor, through the tower symbol's
signal anchor), where a sheet heading has more entries than fit at the usual spacing, and where
thermal reliefs leave the cooling water side of an exchanger.
"""

import re

import pytest

from conftest import EXAMPLES
from pidgen import cli

CT601 = EXAMPLES / "ct601" / "model.json"


@pytest.fixture(scope="module")
def ct601(tmp_path_factory):
    out = tmp_path_factory.mktemp("ct601")
    code = cli.build(str(CT601), out, render=False)
    return code, out


def test_ct601_set_builds_with_no_blocking_findings(ct601):
    code, out = ct601
    assert code == 0, (out / "review.md").read_text(encoding="utf-8")


def test_fan_speed_signal_ends_on_the_tower_motor(ct601):
    # TIC-613 sets the fan VFD: the signal must end on the motor drawn in the tower symbol.
    _, out = ct601
    svg = (out / "PID-601.svg").read_text(encoding="utf-8")
    assert 'data-port="CT-601:signal"' in svg


def test_thermal_relief_is_not_taken_for_the_coolant_return(ct601):
    # TR-06 asks for a TI on the coolant return; a relief line off the same side is not that return.
    _, out = ct601
    assert "TR-06" not in (out / "review.md").read_text(encoding="utf-8")


def test_crowded_equipment_heading_stays_inside_the_frame(ct601):
    # P&ID-602 heads eight items; the strip closes up rather than pushing the first past the border.
    _, out = ct601
    svg = (out / "PID-602.svg").read_text(encoding="utf-8")
    strip = re.search(r'<g data-furniture="equipment-strip">(.*?)</g>', svg, re.S).group(1)
    xs = [float(v) for v in re.findall(r'<line x1="([-\d.]+)"', strip)]
    assert len(xs) == 8 and min(xs) >= 80, xs
