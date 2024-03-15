import json
import pytest
from source.utils import parse_carriers_from_json

# pylint: disable=W0621, W0212


@pytest.fixture
def json_file(tmp_path):

    data = [
        {"code": "A", "pricing": {"S": 10, "M": 20, "L": 30}},
        {"coddde": "B", "pricing": {"M": 15, "L": 25}},
        {"code": "C", "pricing": {"M": "25", "L": "asds"}},
        {"code": "D", "pricing": {"ML": "25", "L": "asds"}},
        {"code": "E"}
    ]

    file_path = tmp_path / "test.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f)

    return file_path


def test_parse_carriers_from_json(json_file):

    result = parse_carriers_from_json(json_file)

    assert len(result) == 4
    assert isinstance(result[0], dict)
    assert result[0].get("code") == "A"
    assert result[1].get("code") is None
    assert result[1].get("pricing").get("S") is None
    assert result[2].get("pricing").get("M") == 25
    assert result[2].get("pricing").get("L") is None
    assert result[3].get("pricing").get("S") is None
