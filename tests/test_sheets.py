"""Multi-sheet sets: splitting, connector pairs, the set check and the legend sheet.

The C-201 example is the quality gate for a set: it must build with no findings
on any sheet and in the set check. The seeded-error tests then prove that
check_set catches each kind of fault that only shows up across sheets.
"""

import re

import pytest

from conftest import EXAMPLES
from pidgen import check_layout, check_set, cli, legend, sheets
from pidgen.model import load
from pidgen.profile import Profile

C201 = EXAMPLES / "c201" / "model.json"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    out = tmp_path_factory.mktemp("c201")
    code = cli.build(str(C201), out, render=False)
    model = load(C201)
    files = {s.number: out / f"{cli._file_stem(s.number)}.svg" for s in model.sheets}
    return code, out, model, files


def test_c201_set_builds_clean(built):
    code, out, _, _ = built
    assert code == 0, (out / "review.md").read_text(encoding="utf-8")


def test_split_makes_one_view_per_sheet():
    model = load(C201)
    views = sheets.split(model, Profile.load(model.profile))
    assert [v.number for v in views] == [s.number for s in model.sheets]
    for v in views:
        tags = {e.tag for e in v.model.equipment}
        assert tags == {e.tag for e in model.equipment if e.sheet == v.number}


def test_cross_sheet_lines_become_connector_pairs():
    model = load(C201)
    views = sheets.split(model, Profile.load(model.profile))
    conns = [c for v in views for c in v.connectors]
    by_id = {}
    for c in conns:
        by_id.setdefault(c.id, []).append(c)
    for cid, pair in by_id.items():
        assert sorted(c.which for c in pair) == ["from", "to"], cid
        a, b = pair
        assert a.sheet == b.partner_sheet and b.sheet == a.partner_sheet
        assert a.sheet != b.sheet
        assert a.line_number == b.line_number
    lines = {c.id for c in conns if c.kind == "line"}
    assert {"2010", "2030", "2050", "2051", "2095"} <= lines
    assert any(c.kind == "signal" for c in conns)


def test_partner_zones_point_at_the_partner(built):
    _, _, model, files = built
    assert check_set.check(model, files, legend="P&ID-000") == []
    facts = {n: check_set._sheet_facts(p) for n, p in files.items()}
    seen = 0
    for n, fx in facts.items():
        for c in fx["connectors"]:
            assert c["partner"] in files and c["partner"] != n
            assert re.fullmatch(r"[A-D][1-8]", c["partner_zone"])
            seen += 1
    assert seen >= 14


def _rewrite(files, number, tmp_path, old, new, count=1):
    out = dict(files)
    text = files[number].read_text(encoding="utf-8")
    assert old in text
    p = tmp_path / files[number].name
    p.write_text(text.replace(old, new, count), encoding="utf-8")
    out[number] = p
    return out


def _codes(model, files):
    return {f.rule for f in check_set.check(model, files, legend="P&ID-000")}


def test_unpaired_connector_is_caught(built, tmp_path):
    _, _, model, files = built
    f = _rewrite(files, "P&ID-102", tmp_path, 'data-connector="2010:', 'data-connector="9999:')
    assert "SET-01" in _codes(model, f)


def test_wrong_partner_zone_is_caught(built, tmp_path):
    _, _, model, files = built
    text = files["P&ID-101"].read_text(encoding="utf-8")
    zone = re.search(r'data-connector="2010:to"[^>]*data-partner-zone="([A-D][1-8])"', text).group(1)
    wrong = "A1" if zone != "A1" else "B1"
    f = _rewrite(files, "P&ID-101", tmp_path, f'data-partner-zone="{zone}"', f'data-partner-zone="{wrong}"')
    assert "SET-02" in _codes(model, f)


def test_mismatched_line_number_is_caught(built, tmp_path):
    _, _, model, files = built
    text = files["P&ID-102"].read_text(encoding="utf-8")
    ln = re.search(r'data-connector="2010:from"[^>]*data-line-number="([^"]+)"', text).group(1)
    f = _rewrite(files, "P&ID-102", tmp_path, f'data-line-number="{ln}"', 'data-line-number="X"')
    assert "SET-03" in _codes(model, f)


def test_two_to_ends_are_caught(built, tmp_path):
    _, _, model, files = built
    f = _rewrite(files, "P&ID-102", tmp_path, 'data-connector="2010:from"', 'data-connector="2010:to"')
    assert {"SET-01"} <= _codes(model, f)


def test_equipment_on_two_sheets_is_caught(built, tmp_path):
    _, _, model, files = built
    f = _rewrite(files, "P&ID-102", tmp_path, 'data-equipment="E-201"', 'data-equipment="C-201"')
    assert "SET-05" in _codes(model, f)


def test_wrong_sheet_count_is_caught(built, tmp_path):
    _, _, model, files = built
    f = _rewrite(files, "P&ID-103", tmp_path, ">4 OF 4<", ">4 OF 5<")
    assert "SET-06" in _codes(model, f)


def test_legend_is_drawn_for_a_set_only():
    assert legend.wanted(load(C201))
    assert not legend.wanted(load(EXAMPLES / "tk101" / "model.json"))


def test_legend_shows_what_the_set_uses(built):
    _, out, model, _ = built
    svg = (out / "PID-000.svg").read_text(encoding="utf-8")
    used = legend.used_symbols(model)
    for sid in used:
        assert f'data-symbol="{sid}' in svg, sid
    assert "sheet/offpage" in legend.used_symbols(model, [sheets.Connector("x", "line", "a", "to", "b", "", "")])
    assert "P&amp;ID-103" in svg and "LEGEND AND DRAWING INDEX" in svg
    findings, _ = check_layout.find(str(out / "PID-000.svg"))
    assert findings == []


def test_review_lists_connector_pairs(built):
    _, out, _, _ = built
    md = (out / "review.md").read_text(encoding="utf-8")
    assert "## The set (check_set)" in md
    assert re.search(r"- line 2010: TO on P&ID-101 \([A-D][1-8]\) -> P&ID-102", md)


def test_layout_check_catches_a_line_through_a_balloon(tmp_path):
    from pidgen import symbols

    def sheet(y):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 600">'
                f'{symbols.place("instruments/bubble-field", at=(400, 200))}'
                f'<path d="M100,{y} L900,{y}" stroke="#000" fill="none"/></svg>')

    w, h = symbols.size("instruments/bubble-field")
    hit, clear = tmp_path / "hit.svg", tmp_path / "clear.svg"
    hit.write_text(sheet(200 + h / 2), encoding="utf-8")
    clear.write_text(sheet(200 + h + 40), encoding="utf-8")
    assert any("runs through" in f for f in check_layout.find(str(hit))[0])
    assert not any("runs through" in f for f in check_layout.find(str(clear))[0])
