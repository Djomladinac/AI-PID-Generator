"""The symbol library loads, passes its own check, and matches its manifest."""

import json

from pidgen import symbols


def test_library_check_is_clean():
    assert symbols.check() == 0


def test_manifest_matches_files():
    with open(symbols.MANIFEST, encoding="utf-8") as f:
        manifest = json.load(f)
    ids = {s["id"] for s in manifest["symbols"]}
    assert ids == set(symbols.catalog())
    assert manifest["count"] == len(ids)


def test_every_valve_body_has_a_stem_and_two_process_ports():
    for sid in symbols.catalog():
        if sid.startswith("valves/bodies/"):
            anchors = set(symbols.anchors(sid))
            assert "stem" in anchors, sid
            assert len(anchors - {"stem"}) >= 2, sid
