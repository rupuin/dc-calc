from source.modules.transaction import Transaction


class User:
    def __init__(self) -> None:
        self.accumulated_discount = 0
        self.large_lp_shipments_counter = 0
        self.transactions = []

    def parse_transactions_from_file(self, file_path: str) -> None:
        """
        Parse transaction data from a .txt file. Each transaction must contain max three elements (date, size, carrier)
        separated by whitespace. If one of the element is missing, fill it with None.

        :param file_path: path to .txt file.
        :return: a list of dictionaries containing transaction elements if elements <= 3, e.g., [{'carrier': 'LP', \
                 'date': '2015-02-10', 'size': 'L'}]. None otherwise.
        """
        max_columns = 3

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
                transaction = Transaction(date=date, package_size=size, carrier=carrier)
                self.transactions.append(transaction)

    def __str__(self) -> str:
        return f"User(transacations={self.transactions})"
