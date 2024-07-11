from dataclasses import dataclass, field
from decimal import Decimal
from threading import Lock

from .money import money


@dataclass
class Stock:
    symbol: str
    name: str
    price: Decimal
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self):
        self.symbol = self.symbol.strip().upper()
        self.price = money(self.price)
        if not self.symbol or not self.name.strip():
            raise ValueError("Stock symbol and name are required")

    def quote(self) -> Decimal:
        with self._lock:
            return self.price

    def update_price(self, price: Decimal | str | int | float) -> None:
        with self._lock:
            self.price = money(price)