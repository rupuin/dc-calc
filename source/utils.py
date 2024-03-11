import json
from typing import List

from source.modules.carrier import Carrier


def parse_carriers_from_json(file_path: str, carrier_obj: Carrier) -> List[Carrier]:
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

            carriers.append(carrier_obj(code=code, pricing=pricing))
    return carriers
