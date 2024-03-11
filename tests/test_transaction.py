import pytest
from source.modules.transaction import Transaction
from source.modules.carrier import Carrier


@pytest.fixture
def transaction():
    return Transaction(date="2022-01-05", package_size="L", carrier="LP")


@pytest.fixture
def transaction_none():
    return Transaction(date="2022-01-05", package_size="M", carrier="GP")


@pytest.fixture
def carriers():
    return [Carrier(code="LP", pricing={"S": 1.3, "M": 10, "L": 20}),
            Carrier(code="GP", pricing={"S": 11.2, "M": None, "L": None})]


def test_init_default(transaction):
    assert isinstance(transaction, Transaction)
    assert isinstance(transaction.carrier, str)
    assert transaction.carrier == "LP"
    assert transaction.date == "2022-01-05"
    assert transaction.package_size == "L"
    assert transaction.price is None
    assert transaction.discount is None
    assert transaction.message is None


def test_match_with_carrier_no_none_values(carriers, transaction):
    assert transaction.carrier == "LP"
    assert transaction.price is None
    transaction.match_with_carrier(carriers)
    assert isinstance(transaction.carrier, Carrier)
    assert transaction.price == 20
    assert transaction.date == "2022-01-05"
    assert transaction.message is None
    assert transaction.discount is None


def test_match_with_carrier_with_none_values(carriers, transaction_none):
    assert transaction_none.carrier == "GP"
    assert transaction_none.price is None
    assert transaction_none.message is None
    transaction_none.match_with_carrier(carriers)
    assert isinstance(transaction_none.carrier, Carrier)
    assert transaction_none.price is None
    assert transaction_none.message == "Ignored"


def test_apply_discount_matched_with_carrier(carriers, transaction):
    transaction.match_with_carrier(carriers)
    price_before_discount = transaction.price
    transaction.apply_discount(0.5)
    assert transaction.discount == 0.5
    assert transaction.price == price_before_discount - 0.5
    assert transaction.message != "Ignored"


def test_apply_discount_not_matched_with_carrier(transaction):
    transaction.apply_discount(0.5)
    assert transaction.price is None
    assert transaction.discount is None
    assert transaction.message is None


def test_apply_discount_matched_with_carrier_none_values(carriers, transaction_none):
    transaction_none.match_with_carrier(carriers)
    transaction_none.apply_discount(0.6)
    assert transaction_none.discount is None
    assert transaction_none.price is None
    assert transaction_none.message == "Ignored"

# TODO: test str and repr
