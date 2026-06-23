import asyncio

from models import Direction, Request


class Elevator:
    """
    One asyncio Task per elevator. Uses the SCAN algorithm:
      - While passengers are aboard, continue in current direction.
      - Pick up same-direction riders en route.
      - Reverse only when no more stops lie ahead.
      - Suspend (await Event) when there is nothing to do.

    No locks needed: asyncio is single-threaded, so shared state is
    only mutated between await points.
    """

    def __init__(self, eid: int, capacity: int = 8):
        self.eid = eid
        self.capacity = capacity
        self.current_floor = 1
        self.direction = Direction.IDLE

        self._event = asyncio.Event()
        self._running = True

        self._passengers: list[Request] = []
        self._dropoff_floors: set[int] = set()
        self._pickup_floors: dict[int, list[Request]] = {}

    # ── public API ────────────────────────────────────────────────────────────

    def add_request(self, req: Request) -> None:
        self._pickup_floors.setdefault(req.from_floor, []).append(req)
        self._event.set()

    @property
    def is_busy(self) -> bool:
        return bool(self._pickup_floors or self._dropoff_floors)

    def stop(self) -> None:
        self._running = False
        self._event.set()

    # ── task loop ─────────────────────────────────────────────────────────────

    async def run(self) -> None:
        while self._running:
            if not self._pickup_floors and not self._dropoff_floors:
                self._event.clear()
                await self._event.wait()

            if not self._running:
                break

            target = self._next_stop()
            if target is None:
                continue

            await self._travel_to(target)
            self._service_floor()

    # ── internal helpers ──────────────────────────────────────────────────────

    def _next_stop(self) -> int | None:
        all_stops = set(self._dropoff_floors) | set(self._pickup_floors)

        if not all_stops:
            return None

        if self.direction == Direction.UP:
            ahead = [f for f in all_stops if f >= self.current_floor]
            if ahead:
                return min(ahead)
            behind = [f for f in all_stops if f < self.current_floor]
            if behind:
                self.direction = Direction.DOWN
                return max(behind)

        elif self.direction == Direction.DOWN:
            ahead = [f for f in all_stops if f <= self.current_floor]
            if ahead:
                return max(ahead)
            behind = [f for f in all_stops if f > self.current_floor]
            if behind:
                self.direction = Direction.UP
                return min(behind)

        else:  # IDLE — head to nearest stop
            nearest = min(all_stops, key=lambda f: abs(f - self.current_floor))
            self.direction = Direction.UP if nearest >= self.current_floor else Direction.DOWN
            return nearest

        return None

    async def _travel_to(self, floor: int) -> None:
        if floor == self.current_floor:
            await asyncio.sleep(0)  # always yield so the event loop isn't starved
            return
        step = 1 if floor > self.current_floor else -1
        while self.current_floor != floor:
            await asyncio.sleep(0.5)
            self.current_floor += step
        print(f"Elevator {self.eid} arrived at floor {self.current_floor}")

    def _service_floor(self) -> None:
        """Drop off all passengers at this floor, then board everyone waiting here.

        Boarding ignores the passenger's travel direction — they ride along and are
        dropped at their destination once the elevator sweeps that way.  This avoids
        the direction-mismatch tight-loop that starves the asyncio event loop.
        """
        floor = self.current_floor

        # 1. Drop off anyone whose destination is this floor.
        dropped = [p for p in self._passengers if p.to_floor == floor]
        self._passengers = [p for p in self._passengers if p.to_floor != floor]
        self._dropoff_floors.discard(floor)
        for p in dropped:
            print(f"Elevator {self.eid} dropped off {p.name} at floor {floor}")

        # 2. Board everyone waiting here (capacity overflow stays for reassignment).
        waiting = self._pickup_floors.pop(floor, [])
        overflow: list[Request] = []
        for req in waiting:
            if len(self._passengers) < self.capacity:
                self._passengers.append(req)
                self._dropoff_floors.add(req.to_floor)
                print(
                    f"Elevator {self.eid} picked up {req.name} "
                    f"at floor {floor} -> floor {req.to_floor}"
                )
            else:
                overflow.append(req)
        if overflow:
            self._pickup_floors[floor] = overflow

        # 3. Flip direction if no stops remain ahead.
        remaining = set(self._dropoff_floors) | set(self._pickup_floors)
        if not remaining:
            self.direction = Direction.IDLE
        elif self.direction == Direction.UP and not any(f > floor for f in remaining):
            self.direction = (
                Direction.DOWN if any(f < floor for f in remaining) else Direction.IDLE
            )
        elif self.direction == Direction.DOWN and not any(f < floor for f in remaining):
            self.direction = (
                Direction.UP if any(f > floor for f in remaining) else Direction.IDLE
            )
