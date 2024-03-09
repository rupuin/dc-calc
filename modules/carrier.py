from typing import Dict


class Carrier:
    def __init__(self, code: str = None, pricing: Dict[str, float] = None) -> None:
        self.code = code
        self.pricing = pricing
        self.price_s = None
        self.price_m = None
        self.price_l = None

    # @property
    # def pricing(self) -> Dict[str, float]:
    #     self.price_s = self.pricing.get("S")
    #     self.price_m = self.pricing.get("M")
    #     self.price_l = self.pricing.get("L")
    #     return self.pricing

    def __repr__(self) -> str:
        return f"Carrier(code={self.code}, pricing={self.pricing})"

    def __str__(self) -> str:
        return f"{self.code}"
