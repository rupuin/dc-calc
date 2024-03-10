import json
from typing import Dict, List, Union

from modules.carrier import Carrier


def parse_transaction_data(file_path: str) -> Union[List[Dict], None]:
    """
    Parse transaction data from a .txt file. Each transaction must contain max three elements (date, size, carrier)
    separated by whitespace. If one of the element is missing, fill it with None.

    :param file_path: path to .txt file.
    :return: a list of dictionaries containing transaction elements if elements <= 3, e.g., [{'carrier': 'LP', 'date': \
    '2015-02-10', 'size': 'L'}]. None otherwise.
    """
    max_columns = 3
    parsed_data = []

    with open(file_path, "r", encoding="utf-8") as f:
        data_matrix = [line.strip().split() for line in f.readlines()]

        data_filled_values = []
        for row in data_matrix:

            if len(row) > max_columns:
                return None

            if len(row) < max_columns:
                row += [None]

            data_filled_values.append(tuple(row))

        for date, size, carrier in data_filled_values:
            transaction = {
                "date": date,
                "size": size,
                "carrier": carrier
            }

            parsed_data.append(transaction)

    return parsed_data


def parse_carriers_from_json(file_path: str, carrier_obj: Carrier) -> List[Carrier]:

    carriers = []
    with open(file_path, "r", encoding="utf-8") as f:
        carriers_json = json.load(f)

        for carrier in carriers_json:
            code = carrier.get("code")
            pricing = carrier.get("pricing")

            carriers.append(carrier_obj(code=code, pricing=pricing))
    return carriers
