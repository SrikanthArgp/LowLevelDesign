import asyncio
from collections import deque

from elevator import Elevator
from models import Direction, Request


class Building:
    """
    Manages a set of elevators and a pending queue for unassigned requests.

    Dispatch priority:
      1. Elevator already moving toward the pickup floor in the same direction.
      2. Nearest idle elevator.
      3. Queue the request; reassign when an elevator becomes free.
    """

    def __init__(self, num_floors: int, num_elevators: int, capacity: int = 8):
        self.num_floors = num_floors
        self.elevators = [Elevator(i + 1, capacity) for i in range(num_elevators)]
        self._pending: deque[Request] = deque()

    # ── lifecycle ─────────────────────────────────────────────────────────────

    async def start(self) -> list[asyncio.Task]:
        return [asyncio.create_task(e.run()) for e in self.elevators]

    def stop(self) -> None:
        for e in self.elevators:
            e.stop()

    # ── public API ────────────────────────────────────────────────────────────

    def request(self, req: Request) -> None:
        elevator = self._best_elevator(req)
        if elevator:
            print(f"[Building] Assigned {req} -> Elevator {elevator.eid}")
            elevator.add_request(req)
        else:
            self._pending.append(req)
            print(f"[Building] No elevator available, queued {req}")

    def reassign_pending(self) -> None:
        """Try to assign any queued requests to a now-available elevator."""
        remaining: deque[Request] = deque()
        while self._pending:
            req = self._pending.popleft()
            elevator = self._best_elevator(req)
            if elevator:
                print(f"[Building] Reassigned {req} -> Elevator {elevator.eid}")
                elevator.add_request(req)
            else:
                remaining.append(req)
        self._pending = remaining

    def all_done(self) -> bool:
        return not self._pending and all(not e.is_busy for e in self.elevators)

    # ── dispatch ──────────────────────────────────────────────────────────────

    def _best_elevator(self, req: Request) -> Elevator | None:
        best: Elevator | None = None
        best_dist = float("inf")

        # Pass 1: elevator moving in the same direction and not yet past the pickup floor.
        for e in self.elevators:
            if e.direction == req.direction:
                if req.direction == Direction.UP and e.current_floor <= req.from_floor:
                    d = req.from_floor - e.current_floor
                    if d < best_dist:
                        best_dist, best = d, e
                elif req.direction == Direction.DOWN and e.current_floor >= req.from_floor:
                    d = e.current_floor - req.from_floor
                    if d < best_dist:
                        best_dist, best = d, e

        if best:
            return best

        # Pass 2: nearest idle elevator.
        for e in self.elevators:
            if e.direction == Direction.IDLE:
                d = abs(e.current_floor - req.from_floor)
                if d < best_dist:
                    best_dist, best = d, e

        return best
