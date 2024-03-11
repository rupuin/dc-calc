from source import utils
from source.modules.transaction import Transaction
from source.modules.carrier import Carrier
from source.modules.discount_calculator import DiscountCalculator
from source.modules.user import User


def main() -> None:
    carrier_data = utils.parse_carriers_from_json(file_path="./carriers.json")
    transaction_data = utils.parse_transactions_from_file(file_path="./input2.txt")
    print(transaction_data)
    # create objects from parsed data
    carriers = utils.create_carrier_objects(carrier_data=carrier_data, carrier_cls=Carrier)
    transactions = utils.create_transaction_objects(transaction_data=transaction_data, transaction_cls=Transaction)

    user = User()

    for txn in transactions:
        txn.match_with_carrier(carriers=carriers)
        user.add_transaction(transaction=txn)

    dc = DiscountCalculator(carriers=carriers)

    for user_txn in user.transactions:
        discount_amount = dc.calculate(transaction=user_txn)
        user_txn.apply_discount(amount=discount_amount)
        # print(user_txn)


if __name__ == "__main__":
    main()
