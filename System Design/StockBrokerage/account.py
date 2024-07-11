from dataclasses import dataclass, field
from decimal import Decimal
from threading import Lock


@dataclass
class Account:
    account_id: str
    owner: str
    cash: Decimal
    positions: dict[str, int] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self):
        self.cash = Decimal(str(self.cash)).quantize(Decimal("0.01"))
        if self.cash < 0 or not self.account_id or not self.owner:
            raise ValueError("Account details are invalid")

    def balance(self) -> Decimal:
        with self._lock:
            return self.cash

    def holdings(self) -> dict[str, int]:
        with self._lock:
            return self.positions.copy()