import pytest
from source.modules.carrier import Carrier
from source.utils import create_carrier_objects

# pylint: disable=W0621, W0212


@pytest.fixture
def carrier_cls():
    return Carrier


@pytest.fixture
def carrier_data():
    data = [
        {"code": "A", "pricing": {"S": 10, "M": 20, "L": 30}},
        {"coddde": "B", "pricing": {"M": 15, "L": 25}},
        {"code": "C", "pricing": {"M": "25", "L": None}},
        {"code": "D"}
    ]
    return data


def test_create_carrier_objects(carrier_data, carrier_cls):
    result = create_carrier_objects(carrier_data, carrier_cls)

    assert len(result) == 4
    assert isinstance(result[0], Carrier)
    assert result[0].code == "A"
    assert result[0].pricing.get("S") == 10
    assert result[1].code is None
    assert result[1].pricing is not None
    assert result[1].pricing.get("S") is None
    assert result[2].pricing.get("L") is None
    assert result[3].code == "D"
    assert result[3].pricing is None
