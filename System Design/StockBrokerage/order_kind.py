from enum import Enum, auto


class OrderKind(Enum):
    MARKET = auto()
    LIMIT = auto()