from enum import Enum
from dataclasses import dataclass


class Direction(Enum):
    UP   =  1
    DOWN = -1
    IDLE =  0


@dataclass
class Request:
    name: str
    from_floor: int
    to_floor: int

    @property
    def direction(self) -> Direction:
        return Direction.UP if self.to_floor > self.from_floor else Direction.DOWN

    def __hash__(self):
        return hash((self.name, self.from_floor, self.to_floor))

    def __repr__(self):
        return f"{self.name}({self.from_floor}->{self.to_floor})"
