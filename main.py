from source.utils import parse_carriers_from_json, parse_transactions_from_file
from source.modules.transaction import Transaction
from source.modules.carrier import Carrier
from source.modules.discount_calculator import DiscountCalculator
from source.modules.user import User


def main() -> None:
    carriers = parse_carriers_from_json(file_path="./carriers.json", carrier_cls=Carrier)
    parsed_transactions = parse_transactions_from_file(file_path="./input.txt", transaction_cls=Transaction)

    user = User()

    for txn in parsed_transactions:
        txn.match_with_carrier(carriers)
        user.add_transaction(txn)

    dc = DiscountCalculator(carriers=carriers)

    for user_txn in user.transactions:
        discount = dc.calculate(user_txn)
        user_txn.apply_discount(discount)

        # print(user_txn)
    print(user.transactions[0])


if __name__ == "__main__":
    main()
