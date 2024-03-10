from decimal import Decimal, ROUND_DOWN

from .split_strategy import SplitStrategy


class EqualSplitStrategy(SplitStrategy):
    def calculate(self, total: Decimal, participant_ids: list[str],
                  values: list[Decimal | str | int | float] | None = None) -> dict[str, Decimal]:
        cent = Decimal("0.01")
        base = (total / len(participant_ids)).quantize(cent, rounding=ROUND_DOWN)
        shares = {participant_id: base for participant_id in participant_ids}
        remainder = int((total - base * len(participant_ids)) / cent)
        for participant_id in participant_ids[:remainder]:
            shares[participant_id] += cent
        return shares