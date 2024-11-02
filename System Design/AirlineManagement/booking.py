from dataclasses import dataclass

from .booking_status import BookingStatus
from .flight import Flight
from .passenger import Passenger
from .seat import Seat


@dataclass
class Booking:
    booking_id: str
    flight: Flight
    passenger: Passenger
    seat: Seat
    status: BookingStatus = BookingStatus.CONFIRMED