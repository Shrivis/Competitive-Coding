from decimal import Decimal


def money(value: Decimal | str | int | float) -> Decimal:
    amount = Decimal(str(value)).quantize(Decimal("0.01"))
    if amount <= 0:
        raise ValueError("Amount must be positive")
    return amount