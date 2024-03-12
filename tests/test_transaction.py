import pytest
from source.modules.transaction import Transaction
from source.modules.carrier import Carrier

# pylint: disable=W0621, W0212


@pytest.fixture
def txn():
    return Transaction(date="2022-01-05", package_size="L", carrier="LP")


@pytest.fixture
def txn_ignored():
    return Transaction(date="2022-01-05", package_size="M", carrier="GP")


@pytest.fixture
def carriers():
    return [
        Carrier(code="LP", pricing={"S": 1.3, "M": 10, "L": 20}),
        Carrier(code="GP", pricing={"S": 11.2, "M": None, "L": None}),
    ]


def test_init_default(txn):
    assert isinstance(txn, Transaction)
    assert isinstance(txn.carrier, str)
    assert txn.carrier == "LP"
    assert txn.date == "2022-01-05"
    assert txn.package_size == "L"
    assert txn.price is None
    assert txn.discount is None
    assert txn.message is None


def test_match_with_carrier_not_ignored(carriers, txn):
    assert txn.carrier == "LP"
    assert txn.price is None
    txn.match_with_carrier(carriers)
    assert isinstance(txn.carrier, Carrier)
    assert txn.price == 20
    assert txn.date == "2022-01-05"
    assert txn.message is None
    assert txn.discount is None


def test_match_with_carrier_ignored(carriers, txn_ignored):
    assert txn_ignored.carrier == "GP"
    assert txn_ignored.price is None
    assert txn_ignored.message is None
    txn_ignored.match_with_carrier(carriers)
    assert isinstance(txn_ignored.carrier, Carrier)
    assert txn_ignored.price is None
    assert txn_ignored.message == "Ignored"


def test_apply_discount_matched_with_carrier(carriers, txn):
    txn.match_with_carrier(carriers)
    price_before_discount = txn.price
    txn.apply_discount(0.5)
    assert txn.discount == 0.5
    assert txn.price == price_before_discount - 0.5
    assert txn.message != "Ignored"


def test_apply_discount_not_matched_with_carrier(txn):
    txn.apply_discount(0.5)
    assert txn.price is None
    assert txn.discount is None
    assert txn.message is None


def test_apply_discount_matched_with_carrier_ignored(carriers, txn_ignored):
    txn_ignored.match_with_carrier(carriers)
    txn_ignored.apply_discount(0.6)
    assert txn_ignored.discount is None
    assert txn_ignored.price is None
    assert txn_ignored.message == "Ignored"


def test_str_repr_unmached_with_carrier(txn):
    assert str(txn) == "2022-01-05 L LP"
    assert repr(txn) == ("Txn(date=2022-01-05, package_size=L, carrier=LP, price=None, discount=None, "
                         "message=None)")


def test_str_repr_matched_with_carrier(txn, carriers):
    txn.match_with_carrier(carriers)
    price = txn.price
    assert str(txn) == f"2022-01-05 L LP {price:.2f}"
    assert repr(txn) == ("Txn(date=2022-01-05, package_size=L, carrier=LP, price=20, discount=None, "
                         "message=None)")


def test_str_repr_matched_with_carrier_ignored(txn_ignored, carriers):
    txn_ignored.match_with_carrier(carriers)
    assert str(txn_ignored) == "2022-01-05 M GP Ignored"
    assert repr(txn_ignored) == ("Txn(date=2022-01-05, package_size=M, carrier=GP, price=None, discount=None, "
                                 "message=Ignored)")


def test_str_repr_with_discount_matched_with_carrier(txn, carriers):
    txn.match_with_carrier(carriers)
    txn.apply_discount(0.6)
    assert str(txn) == f"2022-01-05 L LP {txn.price:.2f} {txn.discount:.2f}"
    assert repr(txn) == ("Txn(date=2022-01-05, package_size=L, carrier=LP, price=19.4, discount=0.6, "
                         "message=None)")


def test_str_repr_with_0_discount_matched_with_carrier(txn, carriers):
    txn.match_with_carrier(carriers)
    txn.apply_discount(0)
    assert str(txn) == f"2022-01-05 L LP {txn.price:.2f} -"
    assert repr(txn) == ("Txn(date=2022-01-05, package_size=L, carrier=LP, price=20, discount=0, "
                         "message=None)")
