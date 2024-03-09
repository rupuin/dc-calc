from datetime import datetime
from typing import Union
from modules.carrier import Carrier
from modules.transaction import Transaction


class DiscountCalculator:
    def __init__(self, carriers: Carrier) -> None:
        self.carriers = carriers
        self.discount_amount = 0

        self.third_free_counter = 0
        self.third_free_carrier = "LP"
        self.third_free_last_applied_month = None

        # self.

    def calculate(self, transaction: Transaction) -> Union[float, None]:
        """
        Calculate applicable discount for a transaction.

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

        # rule 1: match lowest S price
        if is_package_small:
            self.discount_amount = self.__apply_small_shipment(txn_price)

        # rule 2: third LP shipment for free once a month
        if is_package_large and txn_carrier == self.third_free_carrier:
            self.discount_amount = self.__apply_third_free_monthly(txn_price, txn_month)

        # TODO: rule 3: need to use the month for both rule 2 and 3

        return float(self.discount_amount)

    def __apply_small_shipment(self, txn_price: float) -> float:
        """
        Find the lowest price for a small package (S) shipment among all available carriers and apply the discount if
        the price for the current transaction is higher than the lowest available.

        :param txn_price: price of the current transaction.
        :return: total amount of a discount.
        """

        current_cheapest = float("inf")
        for carrier in self.carriers:
            carrier_small = carrier.pricing.get("S")
            if carrier_small < current_cheapest:
                current_cheapest = carrier_small
        discount = txn_price - current_cheapest
        return discount

    def __apply_third_free_monthly(self, txn_price: float, txn_month: int) -> float:
        """
        Apply a 100% discont for the third large (L) shipment every month.

        :param txn_price: price of the transaction.
        :param txn_month: month of the transaction.
        :return: discount that matches the transaction price if not yet applied this month. Otherwise 0.
        """

        self.third_free_counter += 1
        is_applied_this_month = self.third_free_last_applied_month == txn_month
        if self.third_free_counter % 3 == 0 and not is_applied_this_month:
            self.third_free_last_applied_month = txn_month
            return txn_price
        return 0
