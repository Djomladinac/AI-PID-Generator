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


def test_every_symbol_has_a_title_and_a_useful_desc():
    import xml.etree.ElementTree as ET

    ns = "{http://www.w3.org/2000/svg}"
    for sid in symbols.catalog():
        root = ET.parse(symbols._path_for(sid)).getroot()
        assert root.get("data-symbol") == sid
        title, desc = root.find(ns + "title"), root.find(ns + "desc")
        assert title is not None and title.text.strip(), sid
        assert desc is not None and len(desc.text.split()) >= 12, f"{sid}: desc too thin"


def test_no_symbol_uses_a_transform():
    for sid in symbols.catalog():
        with open(symbols._path_for(sid), encoding="utf-8") as f:
            assert "transform=" not in f.read(), sid


def test_offpage_connectors_have_back_and_tip():
    for sid in ("sheet/offpage", "sheet/offpage-utility", "sheet/offpage-signal"):
        assert {"back", "tip"} <= set(symbols.anchors(sid))
        assert symbols.anchor_dir(sid, "back") == "left"
        assert symbols.anchor_dir(sid, "tip") == "right"
