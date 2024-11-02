from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Seat:
    number: str
    price: Decimal
    reserved_by: str | None = None

    def __post_init__(self):
        self.price = Decimal(str(self.price))
        if not self.number or self.price <= 0:
            raise ValueError("Seat needs a number and a positive price")