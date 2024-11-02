from datetime import date
from decimal import Decimal
from threading import Lock
from typing import Callable

from .booking import Booking
from .booking_status import BookingStatus
from .flight import Flight
from .passenger import Passenger


class AirlineManagementSystem:
    def __init__(self):
        self.flights: dict[str, Flight] = {}
        self.bookings: dict[str, Booking] = {}
        self._counter = 0
        self._lock = Lock()

    def add_flight(self, flight: Flight) -> None:
        with self._lock:
            if flight.number in self.flights:
                raise ValueError("Flight number already exists")
            self.flights[flight.number] = flight

    def search_flights(self, origin: str, destination: str, travel_date: date) -> list[Flight]:
        route = origin.casefold(), destination.casefold()
        return sorted(
            (
                flight for flight in self.flights.values()
                if (flight.origin.casefold(), flight.destination.casefold()) == route
                and flight.departure.date() == travel_date
                and flight.available_seats()
            ),
            key=lambda flight: flight.departure,
        )

    def book(self, flight_number: str, passenger: Passenger, seat_number: str,
             charge: Callable[[Decimal], bool]) -> Booking:
        with self._lock:
            flight = self.flights.get(flight_number)
            if flight is None:
                raise ValueError("Flight does not exist")
            self._counter += 1
            booking_id = f"B{self._counter:06d}"

        seat = flight.reserve(seat_number, booking_id)
        try:
            if not charge(seat.price):
                raise ValueError("Payment was declined")
            booking = Booking(booking_id, flight, passenger, seat)
            with self._lock:
                self.bookings[booking_id] = booking
            return booking
        except Exception:
            flight.release(seat_number, booking_id)
            raise

    def cancel(self, booking_id: str, refund: Callable[[Decimal], bool]) -> None:
        with self._lock:
            booking = self.bookings.get(booking_id)
            if booking is None or booking.status is BookingStatus.CANCELLED:
                raise ValueError("Active booking does not exist")
            if not refund(booking.seat.price):
                raise ValueError("Refund was declined")
            booking.flight.release(booking.seat.number, booking_id)
            booking.status = BookingStatus.CANCELLED