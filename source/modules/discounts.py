from dataclasses import dataclass
# dataclasses to represent


@dataclass
class Discount:
    package_size: str


@dataclass
class MonthlyCarrier(Discount):
    carrier: str
    package_size: str
    frequency: int
    counter: int = 0
    month_applied: int = None

    def is_valid(self, carrier: str, package_size: str, month: int) -> bool:
        """
        Verifies if the discount can be applied. If carrier and package size of the transaction matches values of the
        object, counter is increased by one to track the frequency criteria of the discount.

        """
        if self.carrier == carrier and self.package_size == package_size:
            self.counter += 1
            if self.is_applicable(month=month):
                self.month_applied = month
                return True
        return False

    def is_applicable(self, month: int) -> bool:
        return self.counter % self.frequency == 0 and self.month_applied != month


@dataclass
class LowestShipment(Discount):
    package_size: str

    def is_valid(self, package_size: str):
        return self.package_size == package_size
