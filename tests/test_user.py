import pytest
from source.modules.user import User


@pytest.fixture
def input_file(tmp_path):

    data = """2015-02-01 S MR\n2015-02-02 S MR\n2015-02-03 L LP\n2015-02-05 S LP"""

    file_path = tmp_path / "test.txt"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(data)

    return file_path


@pytest.fixture
def user_obj():
    return User()


def test_parse_transactions_from_file(user_obj, input_file):
    user_obj.parse_transactions_from_file(input_file)

    assert len(user_obj.transactions) == 4
