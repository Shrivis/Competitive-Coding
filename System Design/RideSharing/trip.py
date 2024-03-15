from dataclasses import dataclass

from .location import Location
from .trip_status import TripStatus


@dataclass
class Trip:
    trip_id: str
    rider_id: str
    pickup: Location
    dropoff: Location
    vehicle_type: str
    distance_km: float
    fare: float
    candidate_ids: tuple[str, ...]
    driver_id: str | None = None
    status: TripStatus = TripStatus.REQUESTED