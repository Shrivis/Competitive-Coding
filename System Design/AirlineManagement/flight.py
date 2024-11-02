from dataclasses import dataclass, field
from datetime import datetime
from threading import Lock

from .seat import Seat


@dataclass
class Flight:
    number: str
    origin: str
    destination: str
    departure: datetime
    arrival: datetime
    seats: dict[str, Seat] = field(default_factory=dict)
    _lock: Lock = field(default_factory=Lock, init=False, repr=False)

    def __post_init__(self):
        if not self.number or not self.origin or not self.destination:
            raise ValueError("Flight details cannot be empty")
        if self.origin == self.destination or self.arrival <= self.departure:
            raise ValueError("Flight route or schedule is invalid")
        if any(number != seat.number for number, seat in self.seats.items()):
            raise ValueError("Seat map keys must match seat numbers")

    def available_seats(self) -> list[Seat]:
        with self._lock:
            return [seat for seat in self.seats.values() if seat.reserved_by is None]

    def reserve(self, seat_number: str, booking_id: str) -> Seat:
        with self._lock:
            seat = self.seats.get(seat_number)
            if seat is None or seat.reserved_by is not None:
                raise ValueError("Seat is unavailable")
            seat.reserved_by = booking_id
            return seat

    def release(self, seat_number: str, booking_id: str) -> None:
        with self._lock:
            seat = self.seats[seat_number]
            if seat.reserved_by != booking_id:
                raise ValueError("Seat reservation does not match")
            seat.reserved_by = None