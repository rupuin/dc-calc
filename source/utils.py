import json
from typing import List

from source.modules.carrier import Carrier
from source.modules.transaction import Transaction


def parse_carriers_from_json(file_path: str, carrier_cls: Carrier) -> List[Carrier]:
    """
    Parse carriers from a JSON file and create a Carrier object for each carrier. If carrier code or pricing is not
    found, set corresponding Carrier object attribute to None.

    :param file_path: path to JSON.
    :param carrier_obj: Carrier object.

    :return: a list containing Carrier objects.
    """

    carriers = []
    with open(file_path, "r", encoding="utf-8") as f:
        carriers_json = json.load(f)

        for carrier in carriers_json:
            code = carrier.get("code")  # returns None if key is not in JSON
            pricing = carrier.get("pricing")

            if pricing is not None:
                # if price for size is not a number, set it to None
                for size, price in pricing.items():

                    if isinstance(price, str) and not price.isdigit():
                        pricing[size] = None
                        continue

                    # attempt typecasting price to float
                    pricing[size] = float(price)

            carriers.append(carrier_cls(code=code, pricing=pricing))
    return carriers


def parse_transactions_from_file(file_path: str, transaction_cls: Transaction) -> List[Transaction]:
    """
    Parse transaction data from a .txt file. Each transaction must contain max three elements (date, size, carrier)
    separated by whitespace. If one of the element is missing, fill it with None.

    :param file_path: path to .txt file.
    :return: a list of Transaction objects containing transaction elements if elements <= 3, e.g., [{'carrier': 'LP', \
             'date': '2015-02-10', 'size': 'L'}]. None otherwise.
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

            if len(row) < max_columns:
                row += [None]

            if row != "":
                data_filled_values.append(row)

        for date, size, carrier in data_filled_values:
            transaction = transaction_cls(date=date, package_size=size, carrier=carrier)
            transactions.append(transaction)

    return transactions
