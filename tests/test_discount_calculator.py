from datetime import datetime
import pytest
from source.modules.carrier import Carrier
from source.modules.transaction import Transaction
from source.modules.discount_calculator import DiscountCalculator
from source.modules.discounts import Discount, MonthlyCarrier, LowestShipment

# pylint: disable=W0621, W0212


@pytest.fixture
def carriers():
    return [
        Carrier(code="LP", pricing={"S": 1.3, "M": 10, "L": 9}),
        Carrier(code="GP", pricing=None),
        Carrier(code="MR", pricing={"S": 2, "M": 4, "L": 6})
    ]


@pytest.fixture
def discounts():
    return [
        MonthlyCarrier(package_size="M", carrier="MR", frequency=4),
        LowestShipment(package_size="S"),
        MonthlyCarrier(package_size="L", carrier="LP", frequency=3),
    ]


@pytest.fixture
def dc(carriers: list[Carrier], discounts: list[Discount]):
    return DiscountCalculator(carriers, discounts)


@pytest.fixture
def txn_s(carriers: list[Carrier]):
    txn = Transaction(date="2022-01-05", package_size="S", carrier="MR")
    txn.match_with_carrier(carriers)
    return txn


@pytest.fixture
def txn_l(carriers: list[Carrier]):
    txn = Transaction(date="2022-02-05", package_size="L", carrier="LP")
    txn.match_with_carrier(carriers)
    return txn


@pytest.fixture
def txn_ignored(carriers: list[Carrier]):
    txn = Transaction(date="2022-01-06", package_size="S", carrier="GP")
    txn.match_with_carrier(carriers)
    return txn


def test_init(dc: DiscountCalculator):
    assert dc.MAX_MONTHLY_DISCOUNT == 10
    assert len(dc.carriers) == 3
    assert isinstance(dc.carriers, list)
    assert isinstance(dc.carriers[0], Carrier)
    assert isinstance(dc.discounts, list)
    assert dc.discount_amount == 0
    assert dc.accumulated_discount == 0
    assert dc.current_month is None
    assert dc.remaining_discount == dc.MAX_MONTHLY_DISCOUNT == 10
    assert getattr(dc.discounts[0], "carrier", None) == "MR"
    assert getattr(dc.discounts[0], "counter", None) == 0
    assert getattr(dc.discounts[0], "month_applied", None) is None
    assert getattr(dc.discounts[1], "carrier", None) is None
    assert getattr(dc.discounts[1], "counter", None) is None
    assert getattr(dc.discounts[1], "package_size", None) == "S"
    assert getattr(dc.discounts[2], "package_size", None) == "L"


def test_set_current_month(dc: DiscountCalculator):
    assert dc.current_month is None
    dc.set_current_month(5)
    assert dc.current_month == 5


def test_reset_monthly_limits(dc: DiscountCalculator, discounts: list[Discount]):
    assert dc.accumulated_discount == 0
    assert dc.remaining_discount == 10
    dc.accumulated_discount = 4.6
    dc.remaining_discount = 10 - 4.6
    assert dc.accumulated_discount == 4.6
    assert dc.remaining_discount == 10 - 4.6
    dc.reset_monthly_limits(discounts)
    assert dc.accumulated_discount == 0
    assert dc.remaining_discount == 10


def test_calculate_remaining_discount(dc: DiscountCalculator):
    assert dc.calculate_remaining_discount(4) == 6
    assert dc.calculate_remaining_discount(0) == dc.MAX_MONTHLY_DISCOUNT

    with pytest.raises(ValueError):
        assert dc.calculate_remaining_discount(-2) == 0


def test_apply_free_shipment(dc: DiscountCalculator):
    assert dc.apply_free_shipment(20.2) == 20.2
    assert dc.apply_free_shipment(-1) == 0
    assert dc.apply_free_shipment("10") == 0


def test_apply_lowest_shipment(dc: DiscountCalculator):
    assert dc.apply_lowest_shipment(10, "M") == 6
    assert dc.apply_lowest_shipment(-1, "S") == 0
    assert dc.apply_lowest_shipment("hundred", "L") == 0


def test_calculate_txn_s(dc: DiscountCalculator, txn_s: Transaction):
    result = dc.calculate(txn_s)
    assert isinstance(result, float)
    assert result == 0.7


def test_calculate_monthly_carrier_l(dc: DiscountCalculator, txn_l: Transaction):
    assert dc.calculate(txn_l) == 0
    monthly_lp_l = dc.discounts[2]
    assert monthly_lp_l.counter == 1
    monthly_lp_l.counter += 1
    assert monthly_lp_l.counter == 2
    assert txn_l.carrier.code == monthly_lp_l.carrier
    assert dc.current_month == datetime.strptime(txn_l.date, "%Y-%m-%d").month
    assert monthly_lp_l.month_applied != dc.current_month
    assert dc.calculate(txn_l) == txn_l.price


def test_calculate_txn_ignored(dc: DiscountCalculator, txn_ignored: Transaction):
    assert txn_ignored.message == "Ignored"
    assert txn_ignored.carrier.pricing is None
    assert dc.calculate(txn_ignored) == 0
