import argparse
from . import utils
from .modules.transaction import Transaction
from .modules.carrier import Carrier
from .modules.discount_calculator import DiscountCalculator
from .modules.user import User
from .modules.discounts import MonthlyCarrier, LowestShipment

# a note on the workflow of the app:
# 1. parse transaction and carrier data
# 2. initialize Carrier and Transaction objects with parsed data
# 3. initialize Discount objects and store them in a list
# 4. match Transaction attribute 'carrier' with Carrier object
# 5. create User object and assign matched Transactions
# 6. initialize DiscountCalculator object
# 7. iterate through User transactions:
#   7.1. calculate the discount for each Transaction
#   7.2. apply the discount by modifying Transaction object
#   7.3. print the updated Transaction


def main() -> None:
    # added argparse for convenience of switching between two .txt input files. carriers added for symetry
    arg_parser = argparse.ArgumentParser(prog="Discount calculator")
    arg_parser.add_argument("-f", "--filename", default="./input.txt")
    arg_parser.add_argument("-c", "--carriers", default="./carriers.json")

    args = arg_parser.parse_args()

    # parse carrier and transaction data from files.
    # though only parsing from txt was required, I made a parser for carriers in order to simulate a more real world
    # scenario where carrier data is not hardcoded in the app.
    carrier_data = utils.parse_carriers_from_json(file_path=args.carriers)
    transaction_data = utils.parse_transactions_from_file(file_path=args.filename)

    # create objects from parsed data.
    carriers = utils.create_carrier_objects(carrier_data=carrier_data, carrier_cls=Carrier)
    transactions = utils.create_transaction_objects(transaction_data=transaction_data, transaction_cls=Transaction)

    # create discount objects. each discount as a separate object allows for a more flexible discount managing
    lp_discount = MonthlyCarrier(carrier="LP", package_size="L", frequency=3)
    small_shipment_discount = LowestShipment(package_size="S")

    discounts = []
    discounts.append(lp_discount)
    discounts.append(small_shipment_discount)

    # initialize user class to hold transactions. though not strictly needed, it allows assigning transactions to
    # specific users. again, seemed like a solution that is closer to the real world scenario
    user = User()

    for txn in transactions:
        # match transactions that were parsed from txt file with carrier objects to get the pricing
        txn.match_with_carrier(carriers=carriers)
        user.add_transaction(transaction=txn)

    dc = DiscountCalculator(carriers=carriers, discounts=discounts)

    for user_txn in user.transactions:
        discount_amount = dc.calculate(transaction=user_txn)
        user_txn.apply_discount(amount=discount_amount)
        print(user_txn)


if __name__ == "__main__":
    main()
