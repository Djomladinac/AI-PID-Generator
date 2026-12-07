"""Reading a PFD from the PFD generator into a starter P&ID model.

The PFD SVGs are small fixtures copied from the PFD generator. The starter must
validate as a model, recover the PFD's topology (what connects to what, in
which order), its instruments and its loops, and leave the P&ID-only detail to
the rule checks, which must then say what is missing.
"""

from pathlib import Path

import pytest

from pidgen import elaborate
from pidgen.check_model import check
from pidgen.from_pfd import read_pfd
from pidgen.model import PidModel
from pidgen.profile import Profile

FIX = Path(__file__).parent / "fixtures" / "pfd"


@pytest.fixture(scope="module")
def tk101():
    data, issues = read_pfd(FIX / "tk-101-hold-tank.svg", title="TK-101 hold tank")
    return data, issues


@pytest.fixture(scope="module")
def c201():
    data, issues = read_pfd(FIX / "c-201-distillation-column.svg")
    return data, issues


def _lines(data):
    return {(ln["from"].split(":")[0], ln["to"].split(":")[0]): ln for ln in data["lines"]}


def test_starter_validates_as_a_model(tk101, c201):
    for data, _ in (tk101, c201):
        PidModel.model_validate(data)


def test_tk101_topology(tk101):
    data, issues = tk101
    assert issues == []
    assert {e["tag"] for e in data["equipment"]} == {"TK-101", "P-100"}
    ends = [(ln["from"], ln["to"]) for ln in data["lines"]]
    assert ("bl:Upstream storage", "P-100:suction") in ends
    assert any(f == "P-100:discharge" and t.startswith("TK-101:") for f, t in ends)
    assert any(f.startswith("TK-101:") and t == "bl:Downstream recovery" for f, t in ends)
    steam = next(ln for ln in data["lines"] if ln["from"].startswith("utility:Steam"))
    assert steam["fluid"] == "LPS" and steam["service"] == "LS"
    assert [i.get("tag") for i in steam["items"] if i.get("tag")][-3:] == ["TV-101", "FE-201", "FT-201"]


def test_control_valves_carry_tag_and_fail_position(tk101):
    data, _ = tk101
    cvs = {i["tag"]: i for ln in data["lines"] for i in ln["items"] if i["kind"] == "control_valve"}
    assert set(cvs) == {"TV-101", "LV-101"}
    assert all(cv["fail"] == "FC" for cv in cvs.values())


def test_instruments_and_cascade(tk101):
    data, _ = tk101
    tags = {i["tag"] for i in data["instruments"]}
    assert {"TIC-101", "FIC-201", "LIC-101", "TT-101", "FT-201", "LT-101"} <= tags
    loops = {lp["controller"]: lp for lp in data["loops"]}
    assert loops["LIC-101"]["final"] == ["LV-101"]
    assert loops["TIC-101"]["final"] == ["FIC-201"]
    assert loops["FIC-201"]["master"] == loops["TIC-101"]["id"]
    assert loops["FIC-201"]["kind"] == "cascade"


def test_temperature_taps_become_thermowells(tk101):
    data, _ = tk101
    kinds = {i["tag"]: i["kind"] for ln in data["lines"] for i in ln["items"] if i.get("tag")}
    assert kinds["TI-201"] == "thermowell" and kinds["PI-201"] == "tap"


def test_c201_branch_utilities_and_vapour(c201):
    data, _ = c201
    assert {e["tag"] for e in data["equipment"]} >= {"C-201", "E-201", "V-201", "P-201", "E-202"}
    tee = next(ln for ln in data["lines"] if ln["from"].startswith("tee:"))
    host = next(ln for ln in data["lines"] if any(i.get("id") == tee["from"][4:] for i in ln["items"]))
    assert host["from"] == "P-201:discharge"
    assert tee["to"] == "bl:Distillate to product storage"
    fluids = {ln["fluid"] for ln in data["lines"]}
    assert {"PROC", "PROCV", "CW", "LPS", "SC"} <= fluids
    cw = sorted(ln["service"] for ln in data["lines"] if ln["fluid"] == "CW")
    assert cw == ["CWR", "CWS"]
    feed = next(ln for ln in data["lines"] if ln["from"] == "bl:Feed from upstream")
    assert feed["fluid"] == "PROC"   # the label wins over the PFD's colour


def test_starter_holds_say_it_is_a_starter(tk101):
    data, _ = tk101
    assert any("placeholders" in h for h in data["holds"])


def test_rules_then_list_what_a_pid_needs(tk101):
    data, _ = tk101
    model = PidModel.model_validate(data)
    profile = Profile.load(model.profile)
    rules = {f.rule for f in check(model, profile)}
    # A PFD leaves out isolation, relief, pump protection and the trap station.
    assert {"CV-02", "PMP-01", "PMP-02", "REL-01", "STM-03", "ISO-04"} <= rules
    changes, _ = elaborate.elaborate(model, profile)   # in place
    assert changes
    left = {f.rule for f in check(model, profile) if f.severity == "error"}
    assert "ISO-04" not in left and {"CV-02", "PMP-02", "REL-01"} <= left


# ---------------------------------------------------------------- round-trip gold file

def test_gold_matches_the_committed_round_trip_file():
    """`pidgen gold` must keep writing what the C-201 round trip was scored against."""
    import json

    from conftest import EXAMPLES
    from pidgen import legend
    from pidgen.gold import gold
    from pidgen.model import load

    model = load(EXAMPLES / "c201" / "model.json")
    g = gold(model, legend=legend.LEGEND_NUMBER)
    committed = json.loads((EXAMPLES / "c201" / "roundtrip" / "gold.json").read_text(encoding="utf-8"))
    assert g == committed


def test_gold_follows_tees_for_spared_pumps():
    from conftest import EXAMPLES
    from pidgen.gold import gold
    from pidgen.model import load

    g = gold(load(EXAMPLES / "c201" / "model.json"))
    feeds = {tuple(f) for f in g["feeds"]}
    # Both reflux pumps feed the column, though the header line starts at P-202B.
    assert {("P-202A", "C-201"), ("P-202B", "C-201"), ("V-202", "P-202A"), ("V-202", "P-202B")} <= feeds
    assert g["instrument_at"]["PI-202A"] == "P-202A"
    assert g["loops"]["T-203"] == ["FIC-202", "TIC-203", "TT-203"]
    assert "TK-101" not in str(g["loops"])
