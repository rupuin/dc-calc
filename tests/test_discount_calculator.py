from datetime import datetime
from typing import List
import pytest
from source.modules.carrier import Carrier
from source.modules.transaction import Transaction
from source.modules.discount_calculator import DiscountCalculator, MonthlyCarrierDiscount

# pylint: disable=W0621, W0212


@pytest.fixture
def carriers():
    return [
        Carrier(code="LP", pricing={"S": 1.3, "M": 10, "L": 9}),
        Carrier(code="GP", pricing=None),
        Carrier(code="MR", pricing={"S": 2, "M": 4, "L": 6})
    ]


@pytest.fixture
def dc(carriers: List[Carrier]):
    return DiscountCalculator(carriers)


@pytest.fixture
def txn_s(carriers: List[Carrier]):
    txn = Transaction(date="2022-01-05", package_size="S", carrier="MR")
    txn.match_with_carrier(carriers)
    return txn


@pytest.fixture
def txn_l(carriers: List[Carrier]):
    txn = Transaction(date="2022-02-05", package_size="L", carrier="LP")
    txn.match_with_carrier(carriers)
    return txn


@pytest.fixture
def txn_ignored(carriers: List[Carrier]):
    txn = Transaction(date="2022-01-06", package_size="S", carrier="GP")
    txn.match_with_carrier(carriers)
    return txn


def test_init(dc: DiscountCalculator):
    assert dc.MAX_MONTHLY_DISCOUNT == 10
    assert len(dc.carriers) == 3
    assert isinstance(dc.carriers, list)
    assert isinstance(dc.carriers[0], Carrier)
    assert isinstance(dc.lp_discount, MonthlyCarrierDiscount)
    assert dc.discount_amount == 0
    assert dc.accumulated_discount == 0
    assert dc.current_month is None
    assert dc.remaining_discount == dc.MAX_MONTHLY_DISCOUNT == 10
    assert dc.lp_discount.carrier == "LP"
    assert dc.lp_discount.counter == 0
    assert dc.lp_discount.month_applied is None


def test_is_small_shipment(dc: DiscountCalculator):
    assert dc.is_small_shipment("S")
    assert not dc.is_small_shipment("YES")


def test_is_large_shipment(dc: DiscountCalculator):
    assert dc.is_large_shipment("L")
    assert not dc.is_large_shipment("YES")


def test_set_current_month(dc: DiscountCalculator):
    assert dc.current_month is None
    dc.set_current_month(5)
    assert dc.current_month == 5


def test_reset_monthly_limits(dc: DiscountCalculator):
    assert dc.accumulated_discount == 0
    assert dc.remaining_discount == 10
    dc.accumulated_discount = 4.6
    dc.remaining_discount = 10 - 4.6
    assert dc.accumulated_discount == 4.6
    assert dc.remaining_discount == 10 - 4.6
    dc.reset_monthly_limits()
    assert dc.accumulated_discount == 0
    assert dc.remaining_discount == 10


def test_calculate_remaining_discount(dc: DiscountCalculator):
    assert dc.calculate_remaining_discount(4) == 6
    assert dc.calculate_remaining_discount(0) == dc.MAX_MONTHLY_DISCOUNT

    with pytest.raises(ValueError):
        assert dc.calculate_remaining_discount(-2) == 0


def test_is_third_large_free_applicable(dc: DiscountCalculator):
    result = dc._is_third_large_free_applicable(dc.lp_discount)
    assert dc.lp_discount.counter == 0
    assert dc.lp_discount.month_applied is None
    assert dc.current_month is None
    assert not result

    dc.lp_discount.month_applied = 1
    dc.lp_discount.counter = 3
    assert dc.lp_discount.counter == 3
    assert dc.lp_discount.month_applied == 1
    dc.current_month = 1
    assert not result

    dc.current_month = 2
    dc.lp_discount.counter = 4

    result = dc._is_third_large_free_applicable(dc.lp_discount)
    assert not result

    dc.lp_discount.counter = 30
    result = dc._is_third_large_free_applicable(dc.lp_discount)
    assert dc.lp_discount.counter % 3 == 0
    assert dc.current_month != dc.lp_discount.month_applied
    assert result


def test_reset_monthly_carrier_discount(dc: DiscountCalculator):
    dc.current_month = 1
    dc.lp_discount.month_applied = 1
    dc.lp_discount.counter = 3
    dc._reset_monthly_carrier_discount(dc.lp_discount)
    assert dc.lp_discount.month_applied is None
    assert dc.lp_discount.counter == 0


def test_apply_free_shipment(dc: DiscountCalculator):
    assert dc.apply_free_shipment(20.2) == 20.2
    assert dc.apply_free_shipment(-1) == 0
    assert dc.apply_free_shipment("10") == 0


def test_apply_lowest_small_shipment(dc: DiscountCalculator):
    assert dc.apply_lowest_small_shipment(10) == 8.7
    assert dc.apply_lowest_small_shipment(-1) == 0
    assert dc.apply_lowest_small_shipment("hundred") == 0


def test_calculate_txn_s(dc: DiscountCalculator, txn_s: Transaction):
    result = dc.calculate(txn_s)
    assert isinstance(result, float)
    assert result == 0.7


def test_calculate_txn_l(dc: DiscountCalculator, txn_l: Transaction):
    assert dc.calculate(txn_l) == 0
    assert dc.lp_discount.counter == 1
    dc.lp_discount.counter += 1
    assert dc.lp_discount.counter == 2
    assert txn_l.carrier.code == dc.lp_discount.carrier
    assert dc.current_month == datetime.strptime(txn_l.date, "%Y-%m-%d").month
    assert dc.lp_discount.month_applied != dc.current_month
    assert dc.calculate(txn_l) == txn_l.price


def test_calculate_txn_ignored(dc: DiscountCalculator, txn_ignored: Transaction):
    assert txn_ignored.message == "Ignored"
    assert txn_ignored.carrier.pricing is None
    assert dc.calculate(txn_ignored) == 0
