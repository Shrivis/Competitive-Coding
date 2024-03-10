from decimal import Decimal, ROUND_HALF_UP

from .split_strategy import SplitStrategy


class ExactSplitStrategy(SplitStrategy):
    def calculate(self, total: Decimal, participant_ids: list[str],
                  values: list[Decimal | str | int | float] | None) -> dict[str, Decimal]:
        if values is None or len(values) != len(participant_ids):
            raise ValueError("Each participant needs a split value")
        numbers = [Decimal(str(value)) for value in values]
        if any(value < 0 for value in numbers):
            raise ValueError("Split values cannot be negative")
        shares = [value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) for value in numbers]
        if sum(shares, Decimal("0.00")) != total:
            raise ValueError("Exact shares must add up to the expense total")
        return dict(zip(participant_ids, shares))