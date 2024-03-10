from enum import Enum, auto


class SplitMethod(Enum):
    EQUAL = auto()
    EXACT = auto()
    PERCENT = auto()