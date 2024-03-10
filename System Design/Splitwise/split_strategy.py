from abc import ABC, abstractmethod
from decimal import Decimal


class SplitStrategy(ABC):
    @abstractmethod
    def calculate(self, total: Decimal, participant_ids: list[str],
                  values: list[Decimal | str | int | float] | None) -> dict[str, Decimal]:
        raise NotImplementedError