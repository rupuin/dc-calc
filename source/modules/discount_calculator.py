from datetime import datetime
from source.modules.carrier import Carrier
from source.modules.transaction import Transaction
from source.modules.discounts import Discount, MonthlyCarrier, LowestShipment


class DiscountCalculator:
    """
    Represents a discount calculator for a set of carriers.

    Attributes:
        carriers (list[Carrier]): Carrier objects that provide different pricings for different package sizes.
        discounts (list[Discount]): a list of Discount objects containing the discounts.
        discount_amount (float): the total discount amount applied.
        accumulated_discount (float): the total accumulated discount for the current month.
        remaining_discount (float): remaining discount amount for the current month.
        current_month (str):  current month for which discounts are calculated.
    """

    MAX_MONTHLY_DISCOUNT = 10

    def __init__(self, carriers: list[Carrier], discounts: list[Discount]) -> None:
        """
        Initializes a DiscountCalculator object.

        :param carriers: a list of Carrier objects representing pricings for different package sizes.
        :param discounts: a list of Discount objects containing available discounts.
        """
        self.carriers = carriers
        self.discounts = discounts
        self.discount_amount = 0
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT
        self.current_month = None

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
            self.reset_monthly_limits(discounts=self.discounts)
            self.set_current_month(txn_month)

        # this loop might not be the most elegant solution if the list of discounts becomes too long. however, I left it
        # as it is, because I believe that in real world scenarios discounts are more likely to replace one another
        # rather than keep stacking up
        for discount in self.discounts:
            # rule 1: lowest small shipment
            if isinstance(discount, LowestShipment):
                if not discount.is_valid(package_size=txn_package_size):
                    continue

                self.discount_amount = self.apply_lowest_shipment(txn_price=txn_price, package_size=txn_package_size)

            # rule 2: third free large LP monthly
            if isinstance(discount, MonthlyCarrier):
                if not discount.is_valid(carrier=txn_carrier, package_size=txn_package_size, month=txn_month):
                    continue

                self.discount_amount = self.apply_free_shipment(txn_price=txn_price)

        self.accumulated_discount += self.discount_amount

        # rule 3: return maximum possible discount without exceeding 10 monthly
        if self.discount_amount > self.remaining_discount:
            self.discount_amount = self.remaining_discount

        self.remaining_discount = self.calculate_remaining_discount(self.accumulated_discount)

        return float(self.discount_amount)

    def apply_lowest_shipment(self, txn_price: float, package_size: str) -> float:
        """
        Finds the lowest price for shipment of specific package size among available carriers. Applies the discount
        equal to the difference between current transaction price and lowest shipping price.

        :param txn_price: price of the current transaction.
        :param package_size: the size of the package for which to find cheapest shipment.
        :return: total amount of a discount if transaction price is a number greater than 0 and package pricing is
                 available. Otherwise 0.
        """
        if not isinstance(txn_price, (float, int)) or txn_price <= 0:
            return 0

        current_cheapest = float("inf")

        for carrier in self.carriers:
            if not isinstance(carrier.pricing, dict):
                continue

            carrier_small_price = carrier.pricing.get(package_size)

            if not isinstance(carrier_small_price, (float, int)):
                continue

            if carrier_small_price < current_cheapest:
                current_cheapest = carrier_small_price

        return round(txn_price - current_cheapest, 2)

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

    def reset_monthly_limits(self, discounts: list[Discount]) -> None:
        self.accumulated_discount = 0
        self.remaining_discount = self.MAX_MONTHLY_DISCOUNT

        for discount in discounts:
            if isinstance(discount, MonthlyCarrier):
                discount.counter = 0
                discount.month_applied = None

    def set_current_month(self, month: int) -> None:
        self.current_month = month
