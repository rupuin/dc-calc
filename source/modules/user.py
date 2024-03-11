from source.modules.transaction import Transaction


class User:
    def __init__(self) -> None:
        self.transactions = []

    def add_transaction(self, transaction: Transaction) -> None:
        self.transactions.append(transaction)

    def __str__(self) -> str:
        return f"User(transacations={self.transactions})"
