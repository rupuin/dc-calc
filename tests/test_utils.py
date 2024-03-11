import json
import pytest
from source.modules.carrier import Carrier
from source import utils


@pytest.fixture
def json_file(tmp_path):

    data = [
        {"code": "A", "pricing": {"S": 10, "M": 20, "L": 30}},
        {"coddde": "B", "pricing": {"M": 15, "L": 25}},
        {"code": "C", "pricing": {"M": "25", "L": "asds"}},
        {"code": "D"}
    ]

    file_path = tmp_path / "test.json"

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f)

    return file_path


@pytest.fixture
def carrier_obj():
    return Carrier


def test_parse_carriers_from_json(json_file, carrier_obj):

    result = utils.parse_carriers_from_json(json_file, carrier_obj)

    assert len(result) == 4
    assert isinstance(result, list)
    assert isinstance(result[0], Carrier)
    assert result[0].code == "A"
    assert result[0].pricing.get("M") == 20
    assert result[1].code is None
    assert isinstance(result[1].pricing, dict)
    assert result[1].pricing.get("S") is None
    assert result[2].pricing.get("M") == 25
    assert result[2].pricing.get("L") is None
# def test_parse_carriers_from_json(tmp_path):

#     data = [
#         {"code": "A", "pricing": {"S": 10, "M": 20, "L": 30}},
#         {"coddde": "B", "pricing": {"M": 15, "L": 25}},
#         {"code": "C", "pricing": {"M": "25", "L": "asds"}},
#         {"code": "D"}
#     ]

#     file_path = tmp_path / "test.json"

#     with open(file_path, "w", encoding="utf-8") as f:
#         json.dump(data, f)

#     carrier_obj = Carrier

#     result = utils.parse_carriers_from_json(file_path, carrier_obj)

#     assert len(result) == 4
#     assert isinstance(result, list)
#     assert isinstance(result[0], Carrier)
#     assert result[0].code == "A"
#     assert result[0].pricing.get("M") == 20
#     assert result[1].code is None
#     assert isinstance(result[1].pricing, dict)
#     assert result[1].pricing.get("S") is None
#     assert result[2].pricing.get("M") == 25
#     assert result[2].pricing.get("L") is None
