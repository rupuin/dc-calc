import pytest
from source.modules.discounts import MonthlyCarrier, LowestShipment

# pylint: disable=W0621, W0212


@pytest.fixture
def lowest_shipment():
    return LowestShipment(package_size="M")


@pytest.fixture
def monthly_carrier():
    return MonthlyCarrier(carrier="LP", package_size="L", frequency=3)


def test_init_monthly_carrier(monthly_carrier: MonthlyCarrier):
    assert monthly_carrier.carrier == "LP"
    assert monthly_carrier.package_size == "L"
    assert monthly_carrier.frequency == 3
    assert monthly_carrier.month_applied is None
    assert monthly_carrier.counter == 0


def test_monthly_carrier_is_applicable(monthly_carrier: MonthlyCarrier):
    assert monthly_carrier.month_applied is None
    assert monthly_carrier.is_applicable(month=3)
    monthly_carrier.month_applied = 3
    assert not monthly_carrier.is_applicable(month=3)


def test_monthly_carrier_is_valid(monthly_carrier: MonthlyCarrier):
    assert monthly_carrier.counter == 0
    assert monthly_carrier.month_applied is None
    assert not monthly_carrier.is_valid(carrier="LP", package_size="L", month=1)
    assert monthly_carrier.counter == 1
    assert monthly_carrier.counter % monthly_carrier.frequency != 0
    monthly_carrier.counter = 2
    assert monthly_carrier.month_applied is None
    assert monthly_carrier.is_valid(carrier="LP", package_size="L", month=1)
    assert monthly_carrier.counter == 3


def test_init_lowest_shipment(lowest_shipment: LowestShipment):
    assert lowest_shipment.package_size == "M"


def test_lowes_shipment_is_valid(lowest_shipment: LowestShipment):
    assert not lowest_shipment.is_valid(package_size=3)
    assert not lowest_shipment.is_valid(package_size="S")
    assert lowest_shipment.is_valid(package_size="M")
