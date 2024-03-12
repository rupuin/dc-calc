from source.modules.user import User
from source.modules.carrier import Carrier
from source.modules.transaction import Transaction

# pylint: disable=W0621, W0212


def test_init():
    user = User()
    assert isinstance(user, User)
    assert isinstance(user.transactions, list)
    assert len(user.transactions) == 0


def test_str_representation():
    user = User()
    assert str(user) == "User(transactions=[])"


def test_add_transaction():

    carrier1 = Carrier(code="LP", pricing={"S": 1.3, "M": 10, "L": None})
    carrier2 = Carrier(code="DPS", pricing={"S": 100, "M": 200, "L": 400})

    txn1 = Transaction(date="2010-12-02", package_size="L", carrier=carrier1)
    txn2 = Transaction(date="2022-02-24", package_size="M", carrier=carrier2)

    user = User()

    user.add_transaction(txn1)
    user.add_transaction(txn2)

    assert len(user.transactions) == 2
    assert isinstance(user.transactions[0], Transaction)
    assert isinstance(user.transactions[1].carrier, Carrier)
    assert user.transactions[0].carrier.code == "LP"
    assert user.transactions[0].carrier.pricing.get("L") is None
    assert user.transactions[1].package_size == "M"
    assert user.transactions[1].price is None
