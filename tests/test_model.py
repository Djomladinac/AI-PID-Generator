import json

import pytest
from pydantic import ValidationError

from conftest import EXAMPLES
from pidgen.model import PidModel, load, schema


def test_example_validates():
    m = load(EXAMPLES / "tk101" / "model.json")
    assert m.equipment[0].tag == "TK-101"
    assert m.lines[0].from_.startswith("bl:")


def test_unknown_fields_are_rejected():
    data = json.loads((EXAMPLES / "tk101" / "model.json").read_text(encoding="utf-8"))
    data["lines"][0]["colour"] = "blue"
    with pytest.raises(ValidationError):
        PidModel.model_validate(data)


def test_schema_uses_from_alias():
    s = json.dumps(schema())
    assert '"from"' in s and "from_" not in s
