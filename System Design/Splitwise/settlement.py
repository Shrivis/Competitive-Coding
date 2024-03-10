from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Settlement:
    debtor_id: str
    creditor_id: str
    total: Decimal