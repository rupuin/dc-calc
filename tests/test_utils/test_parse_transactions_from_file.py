import pytest
from source.utils import parse_transactions_from_file

# pylint: disable=W0621, W0212


@pytest.fixture
def input_file(tmp_path):

    data = """2015-02-01 S MR\n2015-02-02 S MR\n2015-02-03 L LP\n \n2015-02-05 S LP"""

    file_path = tmp_path / "test.txt"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(data)

    return file_path


@pytest.fixture
def input_file_exception(tmp_path):

    data = """2015-02-01 S MR\n2015-02-02 S MR CUSPS\n2015-02-03 L LP\n \n2015-02-05 S LP"""

    file_path = tmp_path / "test_exception.txt"

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(data)

    return file_path


def test_parse_transactions_from_file(input_file):
    result = parse_transactions_from_file(input_file)
    assert len(result) == 4
    assert result[0].get("date") == "2015-02-01"
    assert result[0].get("package_size") == "S"
    assert result[1].get("carrier") == "MR"
    assert result[2].get("package_size") != "S"
    assert result[3].get("package_size") == "S"


def test_parse_transactions_from_file_exception(input_file_exception):
    with pytest.raises(IndexError):
        assert parse_transactions_from_file(input_file_exception)
