from threading import Lock

from .driver import Driver
from .location import Location
from .trip import Trip
from .trip_status import TripStatus


class RideSharingService:
    def __init__(self, base_fare: float = 2.5, per_km: float = 1.4, search_radius_km: float = 8):
        if base_fare < 0 or per_km < 0 or search_radius_km <= 0:
            raise ValueError("Pricing and search radius must be non-negative")
        self.base_fare = base_fare
        self.per_km = per_km
        self.search_radius_km = search_radius_km
        self.drivers: dict[str, Driver] = {}
        self.trips: dict[str, Trip] = {}
        self._counter = 0
        self._lock = Lock()

    def add_driver(self, driver: Driver) -> None:
        with self._lock:
            if not driver.driver_id or driver.driver_id in self.drivers:
                raise ValueError("Driver ID is empty or already registered")
            self.drivers[driver.driver_id] = driver

    def request_trip(self, rider_id: str, pickup: Location, dropoff: Location,
                     vehicle_type: str) -> Trip:
        if not rider_id or not vehicle_type or pickup == dropoff:
            raise ValueError("Rider, vehicle, and distinct locations are required")
        distance = pickup.distance_to(dropoff)
        with self._lock:
            candidates = sorted(
                (
                    driver for driver in self.drivers.values()
                    if driver.available
                    and driver.vehicle_type.casefold() == vehicle_type.casefold()
                    and driver.location.distance_to(pickup) <= self.search_radius_km
                ),
                key=lambda driver: driver.location.distance_to(pickup),
            )
            self._counter += 1
            trip = Trip(
                f"T{self._counter:06d}", rider_id, pickup, dropoff, vehicle_type,
                distance, round(self.base_fare + distance * self.per_km, 2),
                tuple(driver.driver_id for driver in candidates),
            )
            self.trips[trip.trip_id] = trip
            return trip

    def accept_trip(self, driver_id: str, trip_id: str) -> Trip:
        with self._lock:
            driver = self.drivers.get(driver_id)
            trip = self.trips.get(trip_id)
            if driver is None or trip is None:
                raise KeyError("Driver or trip was not found")
            if trip.status is not TripStatus.REQUESTED or driver_id not in trip.candidate_ids:
                raise ValueError("Trip is not available to this driver")
            if not driver.available:
                raise ValueError("Driver already has an active trip")
            driver.available = False
            trip.driver_id = driver_id
            trip.status = TripStatus.ACCEPTED
            return trip

    def start_trip(self, trip_id: str) -> Trip:
        with self._lock:
            trip = self._get_trip(trip_id)
            if trip.status is not TripStatus.ACCEPTED:
                raise ValueError("Only accepted trips can start")
            trip.status = TripStatus.IN_PROGRESS
            return trip

    def complete_trip(self, trip_id: str) -> Trip:
        with self._lock:
            trip = self._get_trip(trip_id)
            if trip.status is not TripStatus.IN_PROGRESS:
                raise ValueError("Only active trips can complete")
            driver = self.drivers[trip.driver_id]
            driver.location = trip.dropoff
            driver.available = True
            trip.status = TripStatus.COMPLETED
            return trip

    def cancel_trip(self, trip_id: str) -> Trip:
        with self._lock:
            trip = self._get_trip(trip_id)
            if trip.status not in (TripStatus.REQUESTED, TripStatus.ACCEPTED):
                raise ValueError("Trip can no longer be cancelled")
            if trip.driver_id:
                self.drivers[trip.driver_id].available = True
            trip.status = TripStatus.CANCELLED
            return trip

    def _get_trip(self, trip_id: str) -> Trip:
        trip = self.trips.get(trip_id)
        if trip is None:
            raise KeyError("Trip was not found")
        return trip