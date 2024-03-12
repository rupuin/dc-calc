import pytest
from source.modules.transaction import Transaction
from source.utils import create_transaction_objects

# pylint: disable=W0621, W0212


@pytest.fixture
def transaction_cls():
    return Transaction


@pytest.fixture
def transaction_data():
    data = [{'date': '2015-02-01', 'package_size': 'SLK', 'carrier': 'MRU'},
            {'date': '2015-02-02', 'package_size': 'S', 'carrier': 'MR'},
            {'date': '2015-02-02', 'package_size': 'L', 'carrier': 'LP'}]
    return data


def test_create_transaction_objects(transaction_data, transaction_cls):
    result = create_transaction_objects(transaction_data, transaction_cls)

    assert len(result) == 3
    assert isinstance(result[0], Transaction)
    assert result[0].package_size == "SLK"
    assert result[0].carrier == "MRU"
    assert result[1].date == "2015-02-02"
    assert result[2].date == result[1].date
