from dataclasses import dataclass, field
from decimal import Decimal
from threading import Lock

from .account import Account
from .money import money
from .order_kind import OrderKind
from .order_status import OrderStatus
from .side import Side
from .stock import Stock


@dataclass
class Order:
    order_id: str
    account: Account
    stock: Stock
    side: Side
    quantity: int
    kind: OrderKind = OrderKind.MARKET
    limit_price: Decimal | None = None
    status: OrderStatus = OrderStatus.OPEN
    fill_price: Decimal | None = None
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self):
        if not self.order_id or self.quantity < 1:
            raise ValueError("Order needs an ID and a positive quantity")
        if self.kind is OrderKind.LIMIT:
            if self.limit_price is None:
                raise ValueError("Limit order needs a price")
            self.limit_price = money(self.limit_price)
        elif self.limit_price is not None:
            raise ValueError("Market orders cannot have a limit price")