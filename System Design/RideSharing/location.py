from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt


@dataclass(frozen=True)
class Location:
    latitude: float
    longitude: float

    def __post_init__(self):
        if not -90 <= self.latitude <= 90 or not -180 <= self.longitude <= 180:
            raise ValueError("Coordinates are outside their valid range")

    def distance_to(self, other: "Location") -> float:
        lat1, lat2 = radians(self.latitude), radians(other.latitude)
        delta_lat = lat2 - lat1
        delta_lon = radians(other.longitude - self.longitude)
        value = sin(delta_lat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
        return 6371 * 2 * asin(sqrt(value))