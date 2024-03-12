from source.modules.carrier import Carrier

# pylint: disable=W0621, W0212


def test_init_default():
    carrier = Carrier()
    assert carrier.code is None
    assert carrier.pricing is None


def test_init_with_attributes():
    carrier = Carrier(code="LP", pricing={"S": 11, "M": 20, "L": 40})
    assert carrier.code == "LP"
    assert isinstance(carrier.pricing, dict)
    assert carrier.pricing.get("S") == 11
    assert carrier.pricing.get("M") == 20
    assert carrier.pricing.get("L") == 40


def test_str_representation():
    carrier = Carrier(code="MR", pricing={"M": 20, "L": 40})
    assert str(carrier) == "MR"
    assert repr(carrier) == "Carrier(code=MR, pricing={'M': 20, 'L': 40})"
