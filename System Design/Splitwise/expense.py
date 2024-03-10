from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Expense:
    expense_id: str
    group_id: str
    description: str
    total: Decimal
    payer_id: str
    shares: dict[str, Decimal]