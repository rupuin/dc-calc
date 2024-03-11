from source.utils import parse_carriers_from_json

from source.modules.carrier import Carrier
from source.modules.discount_calculator import DiscountCalculator
from source.modules.user import User


def main() -> None:
    carriers = parse_carriers_from_json(file_path="./carriers.json", carrier_obj=Carrier)

    user1 = User()
    user1.parse_transactions_from_file(file_path="./input.txt")

    dc = DiscountCalculator(carriers=carriers)

    for transaction in user1.transactions:
        transaction.match_with_carrier(carriers)
        discount_amount = dc.calculate(transaction)
        transaction.apply_discount(discount_amount)
        print(transaction)

    # print(carriers)


if __name__ == "__main__":
    main()
