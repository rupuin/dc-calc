from utils import get_carriers_from_json

from modules.carrier import Carrier
from modules.discount_calculator import DiscountCalculator
from modules.user import User

# pprint(parsed_data)

user1 = User()
user1.parse_transactions_from_file(file_path="./input.txt")
# pprint(user1.transactions)

carriers = get_carriers_from_json(file_path="./carriers.json", carrier_obj=Carrier)
dc = DiscountCalculator(carriers=carriers)

for transaction in user1.transactions:
    transaction.match_carrier_and_pricing(carriers)
    discount_amount = dc.calculate(transaction)
    # print(discount_amount)
    # small_pck = dc.apply_small_shipment(transaction.price)
    # print(small_pck)
    transaction.apply_discount(discount_amount)
    # transaction.apply_discount(small_pck)

    # print(transaction, "remaining", round(dc.remaining_discount, 2),
    #       "acu", dc.accumulated_discount, "dc", dc.discount_amount, "max", dc.MAX_MONTHLY_DISCOUNT)
    print(transaction)
    # print("---------------------------------------------")
