from typing import List
from modules.carrier import Carrier


class Transaction:
    def __init__(self, date: str, package_size: str, carrier: str) -> None:
        self.date = date
        self.package_size = package_size
        self.carrier = carrier
        self.price = None
        self.discount = None
        self.message = None

    def apply_discount(self, amount: float) -> None:
        if amount is not None and not self.message:
            self.price = self.price - amount
            self.discount = amount

    def match_carrier_and_pricing(self, carriers: List[Carrier]) -> bool:
        # date = self.transaction.date
        tx_package_size = self.package_size
        tx_carrier = self.carrier

        is_tx_package_size_valid = False
        is_tx_carrier_valid = False

        for carrier in carriers:
            if not tx_carrier == carrier.code:
                continue
            self.carrier = carrier
            is_tx_carrier_valid = True

            price = carrier.pricing.get(tx_package_size)
            if price:
                self.price = price
                is_tx_package_size_valid = True

        if not (is_tx_carrier_valid or is_tx_package_size_valid):
            self.message = "Ignored"
            return False

        return True

    def __repr__(self) -> str:
        return (f"Tx(date={self.date}, package_size={self.package_size}, carrier={self.carrier}, price={self.price}, "
                f"discount={self.discount}, message={self.message})")

    def __str__(self) -> str:
        attributes = []
        for attribute, value in self.__dict__.items():

            if value is not None:
                if attribute in ("price", "discount"):
                    value = f"{value:.2f}"
                    if float(value) == 0 and attribute == "discount" and not self.message:
                        value = "-"
                attributes.append(str(value))
        return " ".join(attributes)
