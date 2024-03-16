from source.modules.carrier import Carrier


class Transaction:
    """
    Represents a Transaction object.

    Attributes:
        date (str): date of the transaction.
        package_size (str): package size of the transacation.
        carrier (list): a list of strings with carrier codes. After calling match_witch_transaction(carriers) string
                        objects are replaced by Carrier objects where possible.
        price (float, optional): the price if transaction if available, otherwise None.
        discount (float, optional): amount of discount applied after calling apply_discount(amount) method, otherwise 0.
        message (str, optional): indicator of transaction's validity. If carrier or pricing is not available message is
                                 set to "Ignored". None othewrise.
    """

    def __init__(self, date: str, package_size: str, carrier: list[Carrier | str]) -> None:
        """
        Initializes a Transaction object with date, package size and carrier.
        """
        self.date = date
        self.package_size = package_size
        self.carrier = carrier
        self.price = None
        self.discount = None
        self.message = None

    def apply_discount(self, amount: float) -> None:
        """
        Applies a discount to the transaction if the message is not set to "Ignored" and price is not None.

        :param amount: the amount of a discount.
        """
        if not isinstance(self.price, (int, float)):
            return

        if self.message != "Ignored" and self.price is not None:
            self.price -= amount
            self.discount = amount

    def match_with_carrier(self, carriers: list[Carrier]) -> bool:
        """
        Match the transaction with available carrier and set appropriate attributes. If carrier is not matched,
        transaction's message is set to "Ignored".

        :param carriers: a list of Carrier objects representing available carriers.
        :return: True if a matching carrier is found. False otherwise.
        """
        txn_package_size = self.package_size
        txn_carrier = self.carrier

        is_carrier_found = False
        is_price_found = False
        is_size_found = False

        for carrier in carriers:
            if not txn_carrier == carrier.code:
                continue

            self.carrier = carrier
            is_carrier_found = True

            if not isinstance(carrier.pricing, dict):
                continue

            if txn_package_size not in carrier.pricing.keys():
                continue

            is_size_found = True

            price = carrier.pricing.get(txn_package_size)

            if not isinstance(price, (float, int)):
                continue

            self.price = price
            is_price_found = True

        # all conditions must be met in order for the transaction not to be ignored
        if not all((is_carrier_found, is_price_found, is_size_found)):
            self.message = "Ignored"
            return False

        return True

    def __repr__(self) -> str:
        return (f"Txn(date={self.date}, package_size={self.package_size}, carrier={self.carrier}, price={self.price}, "
                f"discount={self.discount}, message={self.message})")

    def __str__(self) -> str:
        """
        String representation of a Transaction object in the following format: date package_size carrier price discount.
        If discount is not applied (i. e. is set to 0), dash symbol is displayed. For invalid transactions message
        "Ignored" is appended.
        """
        attributes = []
        for attribute, value in self.__dict__.items():

            if value is None:
                continue

            if attribute in ("price", "discount"):
                value = f"{value:.2f}"

                # display dash instead of 0.00 when discount is not applied
                if attribute == "discount" and float(value) == 0 and not self.message:
                    value = "-"

            attributes.append(str(value))

        return " ".join(attributes)
