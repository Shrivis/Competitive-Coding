from decimal import Decimal
from threading import Lock

from .account import Account
from .order import Order
from .order_kind import OrderKind
from .order_status import OrderStatus
from .side import Side
from .stock import Stock


class StockBrokerage:
    def __init__(self):
        self.accounts: dict[str, Account] = {}
        self.stocks: dict[str, Stock] = {}
        self.orders: dict[str, Order] = {}
        self._counter = 0
        self._lock = Lock()

    def add_account(self, account: Account) -> None:
        with self._lock:
            if account.account_id in self.accounts:
                raise ValueError("Account ID already exists")
            self.accounts[account.account_id] = account

    def add_stock(self, stock: Stock) -> None:
        with self._lock:
            if stock.symbol in self.stocks:
                raise ValueError("Stock symbol already exists")
            self.stocks[stock.symbol] = stock

    def place_order(self, account_id: str, symbol: str, side: Side, quantity: int,
                    kind: OrderKind = OrderKind.MARKET,
                    limit_price: Decimal | str | int | float | None = None) -> Order:
        with self._lock:
            account = self.accounts.get(account_id)
            stock = self.stocks.get(symbol.upper())
            if account is None or stock is None:
                raise ValueError("Account or stock was not found")
            self._counter += 1
            order = Order(f"O{self._counter:06d}", account, stock, side, quantity, kind, limit_price)
            self.orders[order.order_id] = order

        self._execute(order)
        return order

    def _execute(self, order: Order) -> None:
        with order._lock:
            if order.status is not OrderStatus.OPEN:
                return
            quote = order.stock.quote()
            if order.kind is OrderKind.LIMIT:
                if order.side is Side.BUY and quote > order.limit_price:
                    return
                if order.side is Side.SELL and quote < order.limit_price:
                    return

            total = quote * order.quantity
            account = order.account
            with account._lock:
                if order.side is Side.BUY:
                    if account.cash < total:
                        order.status = OrderStatus.REJECTED
                        return
                    account.cash -= total
                    account.positions[order.stock.symbol] = (
                        account.positions.get(order.stock.symbol, 0) + order.quantity
                    )
                else:
                    held = account.positions.get(order.stock.symbol, 0)
                    if held < order.quantity:
                        order.status = OrderStatus.REJECTED
                        return
                    remaining = held - order.quantity
                    if remaining:
                        account.positions[order.stock.symbol] = remaining
                    else:
                        account.positions.pop(order.stock.symbol)
                    account.cash += total

            order.fill_price = quote
            order.status = OrderStatus.FILLED

    def process_open_orders(self) -> None:
        with self._lock:
            open_orders = [order for order in self.orders.values() if order.status is OrderStatus.OPEN]
        for order in open_orders:
            self._execute(order)

    def cancel_order(self, order_id: str) -> None:
        with self._lock:
            order = self.orders.get(order_id)
            if order is None or order.status is not OrderStatus.OPEN:
                raise ValueError("Only open orders can be cancelled")
            order.status = OrderStatus.CANCELLED