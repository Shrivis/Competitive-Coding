from enum import Enum, auto


class OrderStatus(Enum):
    OPEN = auto()
    FILLED = auto()
    CANCELLED = auto()
    REJECTED = auto()