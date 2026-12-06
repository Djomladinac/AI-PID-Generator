"""The DEXPI writer and two-layer validator work in this package."""

from pidgen.dexpi.validate import validate_bytes
from pidgen import __version__
from pidgen.dexpi.writer import DateTime, Obj, to_xml


def _doc(tank_class):
    root = Obj("Core/EngineeringModel")
    root.set("ExportDateTime", DateTime("2026-12-06T00:00:00Z"))
    for prop in ("OriginatingSystemName", "OriginatingSystemVendorName"):
        root.set(prop, "pid-generator")
    root.set("OriginatingSystemVersion", __version__)
    plant = root.add("ConceptualModel", Obj("Plant/PlantModel", "PlantModel"))
    plant.add("TaggedPlantItems", Obj(tank_class, "Tank_TK_101").set("TagName", "TK-101"))
    return to_xml(root, "smoke", "urn:pid-generator:smoke", {})


def test_minimal_model_is_valid():
    r = validate_bytes(_doc("Plant/ProcessEquipment.Tank"))
    assert r.ok, r.xsd_errors + r.model_errors
    assert r.objects == 3


def test_unknown_class_is_rejected():
    r = validate_bytes(_doc("Plant/ProcessEquipment.NotAThing"))
    assert not r.ok
