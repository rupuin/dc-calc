from datetime import datetime
from typing import Union
from modules.carrier import Carrier
from modules.transaction import Transaction


class DiscountCalculator:

    MAX_MONTHLY_DISCOUNT = 10

    def __init__(self, carriers: Carrier) -> None:
        self.carriers = carriers
        self.discount_amount = 0
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT
        self.current_month = None

        self.third_free_carrier = "LP"
        self.third_free_counter = 0
        self.third_free_month_applied = None

    def calculate(self, transaction: Transaction) -> Union[float, None]:
        """
        Calculate applicable discount for a small or large transaction.

        :param transaction: a Transaction object with matched carriers.
        :return: total amount of a discount if pricing is available. Otherwise None.
        """

        if transaction.message:
            return None

        self.discount_amount = 0

        txn_price = transaction.carrier.pricing.get(transaction.package_size)
        txn_month = datetime.strptime(transaction.date, "%Y-%m-%d").month
        txn_carrier = transaction.carrier.code

        is_package_small = transaction.package_size == "S"
        is_package_large = transaction.package_size == "L"

        self.remaining_discount = self.get_remaining_discount(self.accumulated_discount)

        # rule 3: track
        if self.current_month != txn_month:
            self.reset_accumulated_discount()
            self.set_current_month(txn_month)
            self.third_free_counter = 0
        # rule 1: match lowest S price
        if is_package_small:
            self.discount_amount = self.apply_small_shipment(txn_price)

        # rule 2: third LP shipment for free once a month
        if is_package_large and txn_carrier == self.third_free_carrier:
            self.third_free_counter += 1
            if self.third_free_counter % 3 == 0 and self.current_month != self.third_free_month_applied:
                print("APPLYTHIRD")
                self.discount_amount = self.apply_third_large_free_monthly(txn_price)
                self.set_third_free_month_applied(txn_month)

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

    def apply_third_large_free_monthly(self, txn_price: float) -> float:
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

    def reset_accumulated_discount(self) -> None:
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT

    def is_third_free_applicable(self, txn_month: int) -> bool:
        is_third = self.third_free_counter % 3 == 0
        is_not_applied = txn_month != self.third_free_month_applied
        return is_third and is_not_applied

    def set_third_free_month_applied(self, txn_month: int) -> None:
        self.third_free_month_applied = txn_month

    def is_third_free_applied(self, txn_month: int) -> bool:
        return self.third_free_month_applied == txn_month

    def is_applied_this_month(self, txn_month: int) -> bool:
        return self.current_month == txn_month

    def set_current_month(self, txn_month: int) -> None:
        self.current_month = txn_month

    # def update_accumulated_disocunt(self,)

    def get_remaining_discount(self, accumulated_discount: float) -> float:
        remaining_discount = self.MAX_MONTHLY_DISCOUNT - accumulated_discount
        if remaining_discount <= 0:
            return 0
        return remaining_discount
        # if self.discount_amount <= remaining_discount:
