from datetime import datetime
from typing import Union
from modules.carrier import Carrier
from modules.transaction import Transaction


class DiscountCalculator:
    def __init__(self, carriers: Carrier) -> None:
        self.carriers = carriers
        self.discount = 0

        self.third_free_counter = 0
        self.third_free_carrier = "LP"
        self.third_free_last_applied_month = None

    def calculate(self, transaction: Transaction) -> Union[float, None]:
        if transaction.message:
            return None

        self.discount = 0

        txn_price = transaction.carrier.pricing.get(transaction.package_size)
        txn_date = datetime.strptime(transaction.date, "%Y-%m-%d")
        txn_carrier = transaction.carrier.code

        is_package_small = transaction.package_size == "S"
        is_package_large = transaction.package_size == "L"

        if is_package_small:
            self.discount = self.__apply_small_shipment(txn_price)

        if is_package_large and txn_carrier == self.third_free_carrier:
            self.discount = self.__apply_third_free_monthly(txn_price, txn_date)

        return float(self.discount)

    def __apply_small_shipment(self, txn_price: float) -> float:
        current_cheapest = float("inf")
        for carrier in self.carriers:
            carrier_small = carrier.pricing.get("S")
            if carrier_small < current_cheapest:
                current_cheapest = carrier_small
        discount = txn_price - current_cheapest
        return discount

    def __apply_third_free_monthly(self, txn_price: float, txn_date: datetime) -> float:
        is_applied_this_month = self.third_free_last_applied_month == txn_date.month
        print(is_applied_this_month)
        if self.third_free_counter % 3 == 0 and not is_applied_this_month:
            self.third_free_last_applied_month = txn_date
            self.third_free_counter += 1
            return txn_price
        return 0
