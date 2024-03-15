import json
from typing import List

from source.modules.carrier import Carrier
from source.modules.transaction import Transaction


def parse_carriers_from_json(file_path: str) -> List[dict]:
    """
    Parse carriers from a JSON file. If code or pricing are not available, set it to None. Attempt to convert the price
    to a float if it's a numeric string.

    :param file_path: path to JSON.
    :return: a list containing dictionaries with carrier data.
    """
    carriers = []

    with open(file_path, "r", encoding="utf-8") as f:
        carriers_json = json.load(f)

        for carrier in carriers_json:
            code = carrier.get("code")  # returns None if key is not in JSON
            pricing = carrier.get("pricing")

            if not isinstance(pricing, dict):
                continue

            for size, price in pricing.items():
                # if price for size is not a number, set it to None
                if isinstance(price, str) and not price.isdigit():
                    pricing[size] = None
                    continue

                # attempt typecasting price to float
                pricing[size] = float(price)

            carrier = {"code": code, "pricing": pricing}
            carriers.append(carrier)

    return carriers


def create_carrier_objects(carrier_data: List[dict], carrier_cls: Carrier) -> List[Carrier]:
    """
    Create carrier objects using data parsed from JSON.

    :param carrier_data: list of dictionaries with carrier data.
    :param carrier_cls: Carrier class to create a Carrier object.
    :return: a list of Carrier objects.
    """
    carrier_objects = []

    for carrier in carrier_data:
        code = carrier.get("code")
        pricing = carrier.get("pricing")
        carrier_object = carrier_cls(code=code, pricing=pricing)
        carrier_objects.append(carrier_object)

    return carrier_objects


def parse_transactions_from_file(file_path: str) -> List[dict]:
    """
    Parse transaction data from a .txt file. Each transaction must contain max three elements (date, size, carrier)
    separated by whitespace. If any element is missing, None will be appended.

    :param file_path: path to .txt file.
    :return: a list of dictionaries containing transaction data, e.g., [{'date': '2015-02-05', 'package_size': 'S',
             'carrier': 'LP'}].
    """
    max_columns = 3

    transactions = []
    with open(file_path, "r", encoding="utf-8") as f:
        data_matrix = [line.strip().split() for line in f.readlines()]

        data_filled_values = []
        for row_idx, row in enumerate(data_matrix):
            if len(row) > max_columns:
                raise IndexError(f"Data matrix at row index {row_idx} contains more elements than can be parsed. "
                                 f"Found {len(row)}, expected <= {max_columns}")
            if not row:
                continue

            # add none to row if it's missing a value
            if len(row) < max_columns:
                row += [None]

            data_filled_values.append(row)

        for date, size, carrier in data_filled_values:
            transaction = {"date": date, "package_size": size, "carrier": carrier}
            transactions.append(transaction)

    return transactions


def create_transaction_objects(transaction_data: List[dict], transaction_cls: Transaction) -> List[Transaction]:
    """
    Create Transaction objects using data parsed from text file.

    :param transaction_data: list of dictionaries with transaction data.
    :param transaction_cls: transaction class to create a Transaction object.
    :return: a list of Transaction objects.
    """
    transaction_objects = []

    for transaction in transaction_data:
        date = transaction.get("date")
        carrier = transaction.get("carrier")
        size = transaction.get("package_size")
        transaction_object = transaction_cls(date=date, package_size=size, carrier=carrier)
        transaction_objects.append(transaction_object)

    return transaction_objects
