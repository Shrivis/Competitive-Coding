from decimal import Decimal, ROUND_HALF_UP


CENT = Decimal("0.01")


def amount(value: Decimal | str | int | float) -> Decimal:
    result = Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)
    if result <= 0:
        raise ValueError("Amount must be positive")
    return result