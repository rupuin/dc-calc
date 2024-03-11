from typing import Dict


class Carrier:
    def __init__(self, code: str = None, pricing: Dict[str, float] = None) -> None:
        self.code = code
        self.pricing = pricing

    def __repr__(self) -> str:
        return f"Carrier(code={self.code}, pricing={self.pricing})"

    def __str__(self) -> str:
        return f"{self.code}"
