# Low Level Design

A collection of Low Level Design (LLD) implementations in Python.

## Projects

### 1. Elevator System

An async elevator simulation using Python's `asyncio` with the **SCAN (Elevator) algorithm**.

**Key design highlights:**
- Each elevator runs as an independent `asyncio.Task`
- SCAN algorithm: continues in current direction, reverses only when no stops remain ahead
- Smart dispatch: prefers elevators already moving toward the pickup floor; falls back to nearest idle
- Capacity enforcement with overflow queuing and reassignment

**Files:**
| File | Responsibility |
|------|---------------|
| `models.py` | `Direction` enum and `Request` dataclass |
| `elevator.py` | Single elevator logic (SCAN algorithm, boarding, drop-off) |
| `building.py` | Fleet manager — dispatch, pending queue, reassignment |
| `main.py` | Simulation entry point |

**Run:**
```bash
cd ElevatorSystem
python main.py
```

---

### 2. Snake and Ladder

A console-based Snake and Ladder game simulation.

**Key design highlights:**
- Classic 100-square board with configurable snakes and ladders
- Exact-landing rule: must land precisely on square 100 to win
- Turn-based multi-player support

**Files:**
| File | Responsibility |
|------|---------------|
| `board.py` | Board with snake and ladder mappings |
| `dice.py` | Dice roller |
| `player.py` | Player state (name, position) |
| `game.py` | Game loop — turn management, win detection |
| `main.py` | Entry point — prompts for player names |

**Run:**
```bash
cd snake_and_ladder
python main.py
```

---

## Requirements

- Python 3.10+
