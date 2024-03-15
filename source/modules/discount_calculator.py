from dataclasses import dataclass
from datetime import datetime
from source.modules.carrier import Carrier
from source.modules.transaction import Transaction


@dataclass
class MonthlyCarrierDiscount:
    carrier: str
    counter: int = 0
    month_applied: int = None


class DiscountCalculator:

    MAX_MONTHLY_DISCOUNT = 10

    def __init__(self, carriers: Carrier) -> None:
        self.carriers = carriers
        self.discount_amount = 0
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT
        self.current_month = None

        # third large monthly free discount for specific carrier
        self.lp_discount = MonthlyCarrierDiscount(carrier="LP")

    def calculate(self, transaction: Transaction) -> float:
        """
        Calculates applicable discount for a transaction. If monthly or custom discount limits are exceeded, the
        discount is not applied. When calculated discount is greater than remaining discount, partial discount is
        applied.

        :param transaction: a Transaction object with matched carriers.
        :return: the total amount of a discount if applicable. Otherwise 0.
        """
        if not isinstance(transaction.carrier, Carrier):
            return 0

        if transaction.message == "Ignored":
            return 0

        self.discount_amount = 0

        txn_price = transaction.carrier.pricing.get(transaction.package_size)
        txn_month = datetime.strptime(transaction.date, "%Y-%m-%d").month
        txn_carrier = transaction.carrier.code
        txn_package_size = transaction.package_size

        # reset limits for different calendar month
        if self.current_month != txn_month:
            self.reset_monthly_limits()
            self._reset_monthly_carrier_discount(self.lp_discount)
            self.set_current_month(txn_month)

        # rule 1: match lowest S price
        if self.is_small_shipment(txn_package_size):
            self.discount_amount = self.apply_lowest_small_shipment(txn_price)

        # rule 2: third LP shipment for free once a month
        if self.is_large_shipment(txn_package_size) and self.lp_discount.carrier == txn_carrier:

            self.lp_discount.counter += 1

            if self._is_third_large_free_applicable(self.lp_discount):
                self.discount_amount = self.apply_free_shipment(txn_price)
                self.lp_discount.month_applied = txn_month

        self.accumulated_discount += self.discount_amount

        # rule 3: return maximum possible discount without exceeding 10 monthly
        if self.discount_amount > self.remaining_discount:
            self.discount_amount = self.remaining_discount

        self.remaining_discount = self.calculate_remaining_discount(self.accumulated_discount)

        return float(self.discount_amount)

    def apply_lowest_small_shipment(self, txn_price: float) -> float:
        """
        Finds the lowest price for a small package (S) shipment among all available carriers. Applies the discount equal
        to the difference between current transaction price and lowest shipping price.

        :param txn_price: price of the current transaction.
        :return: total amount of a discount if transaction price is a number greater than 0 and small package pricing is
                 available. Otherwise 0.
        """
        if not isinstance(txn_price, (float, int)) or txn_price <= 0:
            return 0

        current_cheapest = float("inf")

        for carrier in self.carriers:

            if not isinstance(carrier.pricing, dict):
                continue

            carrier_small_price = carrier.pricing.get("S")

            if not isinstance(carrier_small_price, (float, int)):
                continue

            if carrier_small_price < current_cheapest:
                current_cheapest = carrier_small_price

        discount = txn_price - current_cheapest

        return discount

    def apply_free_shipment(self, txn_price: float) -> float:
        """
        Apply free shipment.

        :param txn_price: price of the transaction.
        :return: discount equal to transaction price.
        """
        if not isinstance(txn_price, (float, int)) or txn_price <= 0:
            return 0

        return txn_price

    def calculate_remaining_discount(self, accumulated_discount: float) -> float:
        """
        Calculate remaining discount.

        :param accumulated_discount: amount of discount accumulated. Has to be > 0.
        :return: remaining discount if the discount balance is not exceeded. Otherwise 0. If accumulated discount is < 0
                 return maximum monthly amount.
        """
        if accumulated_discount < 0:
            raise ValueError(f"Accumulated discount cannot be a negative number ({accumulated_discount} < 0)")

        remaining_discount = self.MAX_MONTHLY_DISCOUNT - accumulated_discount

        if remaining_discount <= 0:
            return 0

        return round(remaining_discount, 2)

    def is_large_shipment(self, package_size: str) -> bool:
        return package_size == "L"

    def is_small_shipment(self, package_size: str) -> bool:
        return package_size == "S"

    def reset_monthly_limits(self) -> None:
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT

    def set_current_month(self, month: int) -> None:
        self.current_month = month

    def _is_third_large_free_applicable(self, discount_obj: MonthlyCarrierDiscount) -> bool:
        return discount_obj.counter % 3 == 0 and self.current_month != discount_obj.month_applied

    def _reset_monthly_carrier_discount(self, discount_obj: MonthlyCarrierDiscount) -> None:
        discount_obj.counter = 0
        discount_obj.month_applied = None
