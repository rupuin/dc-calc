import argparse
from . import utils
from .modules.transaction import Transaction
from .modules.carrier import Carrier
from .modules.discount_calculator import DiscountCalculator
from .modules.user import User
from .modules.discounts import MonthlyCarrier, LowestShipment


def main() -> None:
    # added argparse for convenience of switching between two .txt input files. carriers added for symetry
    arg_parser = argparse.ArgumentParser(prog="Discount calculator")
    arg_parser.add_argument("-f", "--filename", default="./input.txt")
    arg_parser.add_argument("-c", "--carriers", default="./carriers.json")

    args = arg_parser.parse_args()

    # parse carrier and transaction data from files
    carrier_data = utils.parse_carriers_from_json(file_path=args.carriers)
    transaction_data = utils.parse_transactions_from_file(file_path=args.filename)

    # create objects from parsed data. I decided not to stick with dictionaries believing that having custom objects is
    # a more scalable solution.
    carriers = utils.create_carrier_objects(carrier_data=carrier_data, carrier_cls=Carrier)
    transactions = utils.create_transaction_objects(transaction_data=transaction_data, transaction_cls=Transaction)

    # create discount objects
    lp_discount = MonthlyCarrier(carrier="LP", package_size="L", frequency=3)
    small_shipment_discount = LowestShipment(package_size="S")

    discounts = []
    discounts.append(lp_discount)
    discounts.append(small_shipment_discount)

    user = User()

    for txn in transactions:
        txn.match_with_carrier(carriers=carriers)
        user.add_transaction(transaction=txn)

    dc = DiscountCalculator(carriers=carriers, discounts=discounts)

    for user_txn in user.transactions:
        discount_amount = dc.calculate(transaction=user_txn)
        user_txn.apply_discount(amount=discount_amount)
        print(user_txn)
        # print(user_txn, "ACCU", dc.accumulated_discount, "REMAIN", dc.remaining_discount)


if __name__ == "__main__":
    main()
