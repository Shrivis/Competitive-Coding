from enum import Enum, auto


class BookingStatus(Enum):
    CONFIRMED = auto()
    CANCELLED = auto()