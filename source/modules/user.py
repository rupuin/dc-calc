from source.modules.transaction import Transaction


class User:
    """
    Represents a user with a list of transactions.

    Attributes:
        transactons (list[Transaction]): stores Transaction objects.
    """

    def __init__(self) -> None:
        """
        Initializes a User object with an empty list of transactions.
        """
        self.transactions = []

    def add_transaction(self, transaction: Transaction) -> None:
        """
        Adds transaction to the list of user's transactions.

        :param transaction: a Transaction object.
        """
        self.transactions.append(transaction)

    def __str__(self) -> str:
        return f"User(transactions={self.transactions})"
