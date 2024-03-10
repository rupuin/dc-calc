from dataclasses import dataclass
from datetime import datetime
from typing import Union
from modules.carrier import Carrier
from modules.transaction import Transaction


@dataclass
class ThirdLargeFree:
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
        self.lp_discount = ThirdLargeFree(carrier="LP")

    def calculate(self, transaction: Transaction) -> Union[float, None]:
        """
        Calculate applicable discount for a small or large transaction.

        :param transaction: a Transaction object with matched carriers.
        :return: the total amount of a discount if pricing is available. Otherwise None.
        """

        if transaction.message:
            return None

        self.discount_amount = 0

        txn_price = transaction.carrier.pricing.get(transaction.package_size)
        txn_month = datetime.strptime(transaction.date, "%Y-%m-%d").month
        txn_carrier = transaction.carrier.code
        txn_package_size = transaction.package_size

        self.remaining_discount = self.get_remaining_discount(self.accumulated_discount)

        # reset limits if month of the transaction changed
        if self.current_month != txn_month:
            self.reset_monthly_limits()
            self.reset_lp_discount()
            self.set_current_month(txn_month)

        # rule 1: match lowest S price
        if self.is_small_shipment(txn_package_size):
            self.discount_amount = self.apply_small_shipment(txn_price)

        # rule 2: third LP shipment for free once a month
        if self.is_large_shipment(txn_package_size) and self.lp_discount.carrier == txn_carrier:
            self.lp_discount.counter += 1

            if self.is_third_large_free_applicable(self.lp_discount):
                self.discount_amount = self.apply_third_large_free(txn_price)
                self.lp_discount.month_applied = txn_package_size

        self.accumulated_discount += self.discount_amount

        # rule 3: return maximum possible discount without exceeding 10 monthly
        if self.discount_amount > self.remaining_discount:
            self.discount_amount = self.remaining_discount

        return float(self.discount_amount)

    def apply_small_shipment(self, txn_price: float) -> float:
        """
        Find the lowest price for a small package (S) shipment among all available carriers and apply the discount if
        the price for the current transaction is higher than the lowest available.

        :param txn_price: price of the current transaction.
        :return: total amount of a discount.
        """

        if not isinstance(txn_price, (float, int)):
            return 0

        current_cheapest = float("inf")
        for carrier in self.carriers:
            carrier_small = carrier.pricing.get("S")
            if carrier_small < current_cheapest:
                current_cheapest = carrier_small
        discount = txn_price - current_cheapest
        return discount

    def apply_third_large_free(self, txn_price: float) -> float:
        """
        Apply a 100% discont for the third large (L) shipment every month.

        :param txn_price: price of the transaction.
        :param txn_month: month of the transaction.
        :return: discount equal to transaction price if not yet applied this month. Otherwise 0.
        """

        return txn_price
        # is_applied = self.third_free_month_applied == txn_month
        # if self.third_free_counter % 3 == 0 and not is_applied:
        #     self.third_free_month_applied = txn_month
        #     return txn_price
        # return 0

        # self.third_free_counter += 1
        # if self.third_free_counter % 3 == 0:
        #     return txn_price
        # return 0

    def get_remaining_discount(self, accumulated_discount: float) -> float:
        remaining_discount = self.MAX_MONTHLY_DISCOUNT - accumulated_discount
        if remaining_discount <= 0:
            return 0
        return remaining_discount

    def is_third_large_free_applicable(self, discount_object: ThirdLargeFree) -> bool:
        return discount_object.counter % 3 == 0 and self.current_month != discount_object.month_applied

    def is_large_shipment(self, package_size: str) -> bool:
        return package_size == "L"

    def is_small_shipment(self, package_size: str) -> bool:
        return package_size == "S"

    def reset_lp_discount(self) -> None:
        self.lp_discount.counter = 0
        self.lp_discount.month_applied = None

    def reset_monthly_limits(self) -> None:
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT

    def set_current_month(self, month: int) -> None:
        self.current_month = month
