from dataclasses import dataclass

from .location import Location


@dataclass
class Driver:
    driver_id: str
    name: str
    vehicle_type: str
    location: Location
    available: bool = True