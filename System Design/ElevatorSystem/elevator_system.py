from threading import Lock

from .elevator import Elevator
from .ride_request import RideRequest


class ElevatorSystem:
    def __init__(self, elevator_count: int, min_floor: int, max_floor: int, capacity: int):
        if elevator_count < 1:
            raise ValueError("At least one elevator is required")
        self.min_floor = min_floor
        self.max_floor = max_floor
        self.elevators = [
            Elevator(index + 1, min_floor, max_floor, capacity)
            for index in range(elevator_count)
        ]
        self._lock = Lock()

    def request_ride(self, pickup: int, destination: int) -> Elevator:
        if not self.min_floor <= pickup <= self.max_floor:
            raise ValueError("Pickup floor is outside the building")
        if not self.min_floor <= destination <= self.max_floor or pickup == destination:
            raise ValueError("Destination floor is invalid")

        request = RideRequest(pickup, destination)
        with self._lock:
            candidates = sorted(
                self.elevators,
                key=lambda elevator: elevator.selection_score(request),
            )
            for elevator in candidates:
                if elevator.accepts(request):
                    return elevator
        raise RuntimeError("No elevator has room for this request")

    def step(self) -> None:
        for elevator in self.elevators:
            elevator.step()