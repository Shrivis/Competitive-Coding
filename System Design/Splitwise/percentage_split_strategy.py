from decimal import Decimal, ROUND_DOWN

from .split_strategy import SplitStrategy


class PercentageSplitStrategy(SplitStrategy):
    def calculate(self, total: Decimal, participant_ids: list[str],
                  values: list[Decimal | str | int | float] | None) -> dict[str, Decimal]:
        if values is None or len(values) != len(participant_ids):
            raise ValueError("Each participant needs a split value")
        percentages = [Decimal(str(value)) for value in values]
        if any(value < 0 for value in percentages):
            raise ValueError("Split values cannot be negative")
        if sum(percentages) != Decimal("100"):
            raise ValueError("Percentages must add up to 100")

        cent = Decimal("0.01")
        raw = [total * value / Decimal("100") for value in percentages]
        shares = [value.quantize(cent, rounding=ROUND_DOWN) for value in raw]
        cents_left = int((total - sum(shares, Decimal("0.00"))) / cent)
        order = sorted(range(len(raw)), key=lambda index: (raw[index] - shares[index], -index), reverse=True)
        for index in order[:cents_left]:
            shares[index] += cent
        return dict(zip(participant_ids, shares))