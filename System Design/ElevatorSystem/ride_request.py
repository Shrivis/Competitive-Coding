from dataclasses import dataclass

from .direction import Direction


@dataclass(frozen=True)
class RideRequest:
    pickup: int
    destination: int

    @property
    def direction(self) -> Direction:
        return Direction.UP if self.destination > self.pickup else Direction.DOWN