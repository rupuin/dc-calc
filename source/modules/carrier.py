class Carrier:
    """
    Represents a Carrier object.

    Attributes:
        code (str): abbreviation of carrier's name.
        pricing (dict[str, float]): mapping of package size and corresponding price.
    """

    def __init__(self, code: str = None, pricing: dict[str, float] = None) -> None:
        self.code = code
        self.pricing = pricing

    def __repr__(self) -> str:
        return f"Carrier(code={self.code}, pricing={self.pricing})"

    def __str__(self) -> str:
        return f"{self.code}"
