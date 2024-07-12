from threading import Lock

from .direction import Direction
from .ride_request import RideRequest


class Elevator:
    def __init__(self, elevator_id: int, min_floor: int, max_floor: int, capacity: int):
        if min_floor >= max_floor or capacity < 1:
            raise ValueError("Invalid elevator limits")
        self.elevator_id = elevator_id
        self.min_floor = min_floor
        self.max_floor = max_floor
        self.capacity = capacity
        self.floor = min_floor
        self.direction = Direction.IDLE
        self.waiting: list[RideRequest] = []
        self.riders: list[RideRequest] = []
        self._lock = Lock()

    def load(self) -> int:
        with self._lock:
            return self._load()

    def _load(self) -> int:
        return len(self.waiting) + len(self.riders)

    def accepts(self, request: RideRequest) -> bool:
        with self._lock:
            if self._load() >= self.capacity:
                return False
            self.waiting.append(request)
            return True

    def selection_score(self, request: RideRequest) -> tuple[int, int, int, int]:
        with self._lock:
            moving_toward = (
                self.direction is Direction.IDLE
                or (
                    self.direction is request.direction
                    and (request.pickup - self.floor)
                    * (1 if request.direction is Direction.UP else -1) >= 0
                )
            )
            return (
                0 if moving_toward else 1,
                abs(self.floor - request.pickup),
                self._load(),
                self.elevator_id,
            )

    def step(self) -> int:
        with self._lock:
            for rider in self.riders[:]:
                if rider.destination == self.floor:
                    self.riders.remove(rider)
            for request in self.waiting[:]:
                if request.pickup == self.floor:
                    self.waiting.remove(request)
                    self.riders.append(request)

            stops = [request.pickup for request in self.waiting]
            stops.extend(request.destination for request in self.riders)
            if not stops:
                self.direction = Direction.IDLE
                return self.floor

            ahead = [stop for stop in stops if stop > self.floor]
            behind = [stop for stop in stops if stop < self.floor]
            if self.direction is Direction.UP and ahead:
                target = min(ahead)
            elif self.direction is Direction.DOWN and behind:
                target = max(behind)
            else:
                target = min(stops, key=lambda stop: abs(stop - self.floor))

            self.direction = Direction.UP if target > self.floor else Direction.DOWN
            self.floor += 1 if self.direction is Direction.UP else -1
            return self.floor