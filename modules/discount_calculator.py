from typing import List, Union
from modules.carrier import Carrier
from modules.transaction import Transaction
from modules.user import User


class DiscountCalculator:
    def __init__(self, carriers: Carrier) -> None:
        self.carriers = carriers
        self.large_lp_counter = 0
        self.discount = 0

    def calculate(self, transaction: Transaction) -> Union[float, None]:
        if transaction.message:
            return None

        self.discount = 0

        current_txn_price = transaction.carrier.pricing.get(transaction.package_size)

        is_package_small = transaction.package_size == "S"
        is_package_large = transaction.package_size == "L"

        if is_package_small:
            # cheapest_small = self.__apply_small_shipment()
            # self.discount = txn_price - cheapest_small
            self.discount = self.__apply_small_shipment(current_txn_price)

        if is_package_large:
            self.large_lp_counter += 1
            if self.large_lp_counter % 4 == 0:
                self.discount = current_txn_price

        return float(self.discount)

    def __apply_small_shipment(self, txn_price: float) -> float:
        current_cheapest = float("inf")
        for carrier in self.carriers:
            carrier_small = carrier.pricing.get("S")
            if carrier_small < current_cheapest:
                current_cheapest = carrier_small
        discount = txn_price - current_cheapest
        return discount

    def __apply_third_monthly_free(self) -> float:
        pass

    # def calculate(self, transaction: Transaction) -> Union[float, None]:

    #     if not transaction.is_valid(carriers=self.carriers):
    #         return None

    #     txn_price = transaction.carrier.pricing.get(transaction.package_size)
    #     # print("txm_pr", txn_price)
    #     is_package_small = transaction.package_size == "S"

    #     if is_package_small:
    #         cheapest_small = self.__get_cheapest_small_shipment()
    #         transaction.discount = txn_price - cheapest_small
    #         transaction.discount = txn_price - cheapest_small
    #         txn_price = cheapest_small

    #     transaction.price = txn_price
    #     return txn_price

    # def __get_cheapest_small_shipment(self) -> float:
    #     current_cheapest = float("inf")
    #     for carrier in self.carriers:
    #         carrier_small = carrier.pricing.get("S")
    #         if carrier_small < current_cheapest:
    #             current_cheapest = carrier_small
    #     return current_cheapest

    # def __is_transaction_valid(self) -> bool:
    #     # date = self.transaction.date
    #     tx_package_size = self.transaction.package_size
    #     tx_carrier = self.transaction.carrier

    #     is_tx_package_size_valid = False
    #     is_tx_carrier_valid = False

    #     for carrier in self.carriers:

    #         if carrier.pricing.get(tx_package_size) is not None:
    #             is_tx_package_size_valid = True

    #         if carrier.code == tx_carrier:
    #             is_tx_carrier_valid = True
    #             self.transaction.carrier = carrier

    #     if not (is_tx_carrier_valid or is_tx_package_size_valid):
    #         self.transaction.message = "Ignored"
    #         return False
    #     return True
