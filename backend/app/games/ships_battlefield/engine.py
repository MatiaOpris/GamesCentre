from dataclasses import dataclass, field
import random
from typing import Dict, List, Literal, Optional, Set, Tuple

BOARD_SIZE = 10

FLEET_CONFIG: Dict[str, int] = {
    "carrier": 5,
    "battleship": 4,
    "cruiser": 3,
    "submarine": 3,
    "destroyer": 2,
}

Orientation = Literal["H", "V"]


class BattleshipError(Exception):
    pass


@dataclass
class Ship:
    name: str
    size: int
    coordinates: List[Tuple[int, int]]
    hits: Set[Tuple[int, int]] = field(default_factory=set)

    @property
    def is_sunk(self) -> bool:
        return len(self.hits) >= self.size


class Board:
    """Authoritative 10x10 Battleship board for one player."""

    def __init__(self) -> None:
        self.ships: Dict[str, Ship] = {}
        self.occupied: Dict[Tuple[int, int], str] = {}
        self.attacks: Dict[Tuple[int, int], str] = {}  # coord -> "hit" | "miss"

    def can_place_ship(self, name: str, row: int, col: int, orientation: Orientation) -> List[Tuple[int, int]]:
        if name not in FLEET_CONFIG:
            raise BattleshipError(f"Unknown ship type: {name}")
        if name in self.ships:
            raise BattleshipError(f"Ship '{name}' is already placed")
        size = FLEET_CONFIG[name]
        coords: List[Tuple[int, int]] = []
        for i in range(size):
            r = row if orientation == "H" else row + i
            c = col + i if orientation == "H" else col
            if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE):
                raise BattleshipError(f"Ship '{name}' goes out of bounds")
            if (r, c) in self.occupied:
                raise BattleshipError(f"Ship '{name}' overlaps another ship at ({r}, {c})")
            coords.append((r, c))
        return coords

    def place_ship(self, name: str, row: int, col: int, orientation: Orientation) -> Ship:
        coords = self.can_place_ship(name, row, col, orientation)
        ship = Ship(name=name, size=FLEET_CONFIG[name], coordinates=coords)
        self.ships[name] = ship
        for coord in coords:
            self.occupied[coord] = name
        return ship

    def place_fleet_randomly(self) -> None:
        self.ships.clear()
        self.occupied.clear()
        for name, size in FLEET_CONFIG.items():
            placed = False
            attempts = 0
            while not placed and attempts < 500:
                attempts += 1
                orientation: Orientation = random.choice(["H", "V"])
                max_r = BOARD_SIZE - 1 if orientation == "H" else BOARD_SIZE - size
                max_c = BOARD_SIZE - size if orientation == "H" else BOARD_SIZE - 1
                r = random.randint(0, max_r)
                c = random.randint(0, max_c)
                try:
                    self.place_ship(name, r, c, orientation)
                    placed = True
                except BattleshipError:
                    continue
            if not placed:
                raise BattleshipError(f"Failed to randomly place {name}")

    def all_ships_placed(self) -> bool:
        return len(self.ships) == len(FLEET_CONFIG)

    def receive_attack(self, row: int, col: int) -> Tuple[str, Optional[str]]:
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            raise BattleshipError("Attack coordinates are out of bounds")
        coord = (row, col)
        if coord in self.attacks:
            raise BattleshipError("Coordinate has already been attacked")

        ship_name = self.occupied.get(coord)
        if ship_name is not None:
            self.attacks[coord] = "hit"
            ship = self.ships[ship_name]
            ship.hits.add(coord)
            sunk_name = ship.name if ship.is_sunk else None
            return "hit", sunk_name
        else:
            self.attacks[coord] = "miss"
            return "miss", None

    def all_sunk(self) -> bool:
        return self.all_ships_placed() and all(ship.is_sunk for ship in self.ships.values())

    def ships_remaining(self) -> int:
        return sum(1 for ship in self.ships.values() if not ship.is_sunk)


DIFFICULTY_LABELS: Dict[int, str] = {
    1: "Easy",
    2: "Medium",
    3: "Hard",
    4: "Godlike",
}


class ShipsBattlefieldGame:
    """
    Complete authoritative game state for Ships Battlefield.
    Maintains two independent boards and hides unhit enemy ship positions.
    """

    def __init__(self, difficulty: int = 2) -> None:
        self.difficulty = difficulty if difficulty in DIFFICULTY_LABELS else 2
        self.player_board = Board()
        self.enemy_board = Board()
        self.enemy_board.place_fleet_randomly()
        self.phase: Literal["placement", "battle", "finished"] = "placement"
        self.winner: Optional[Literal["human", "computer"]] = None
        self.player_attacks_count = 0
        self.computer_attacks_count = 0
        self.last_player_result: Optional[str] = None
        self.last_computer_result: Optional[str] = None
        self._ai_target_queue: List[Tuple[int, int]] = []
        self._ai_active_hits: List[Tuple[int, int]] = []

    def place_player_ship(self, name: str, row: int, col: int, orientation: Orientation) -> None:
        if self.phase != "placement":
            raise BattleshipError("Cannot place ships after placement phase")
        self.player_board.place_ship(name, row, col, orientation)
        if self.player_board.all_ships_placed():
            self.phase = "battle"

    def randomize_player_fleet(self) -> None:
        if self.phase != "placement":
            raise BattleshipError("Cannot randomize fleet after placement phase")
        self.player_board.place_fleet_randomly()
        self.phase = "battle"

    def clear_player_placement(self) -> None:
        if self.phase == "finished":
            raise BattleshipError("Game is already finished; restart instead")
        if self.player_attacks_count > 0:
            raise BattleshipError("Cannot clear placement after battle has started")
        self.player_board.ships.clear()
        self.player_board.occupied.clear()
        self.phase = "placement"

    def attack_enemy(self, row: int, col: int) -> Tuple[str, Optional[str]]:
        if self.phase == "placement":
            raise BattleshipError("Place all ships before attacking")
        if self.phase == "finished":
            raise BattleshipError("Game is already over")

        outcome, sunk_name = self.enemy_board.receive_attack(row, col)
        self.player_attacks_count += 1
        if sunk_name:
            self.last_player_result = f"Hit and sunk enemy {sunk_name} at ({row}, {col})!"
        elif outcome == "hit":
            self.last_player_result = f"Hit at ({row}, {col})!"
        else:
            self.last_player_result = f"Miss at ({row}, {col})."

        if self.enemy_board.all_sunk():
            self.phase = "finished"
            self.winner = "human"
            self.last_computer_result = None
            return outcome, sunk_name

        self._computer_turn()
        return outcome, sunk_name

    def _computer_turn(self) -> None:
        coord = self._choose_ai_coordinate()
        outcome, sunk_name = self.player_board.receive_attack(coord[0], coord[1])
        self.computer_attacks_count += 1

        if outcome == "hit":
            if sunk_name:
                self.last_computer_result = f"Enemy sunk your {sunk_name} at {coord}!"
                sunk_coords = set(self.player_board.ships[sunk_name].coordinates)
                self._ai_active_hits = [h for h in self._ai_active_hits if h not in sunk_coords]
                self._ai_target_queue = [
                    c for c in self._ai_target_queue if c not in self.player_board.attacks
                ]
            else:
                self.last_computer_result = f"Enemy hit your ship at {coord}!"
                self._ai_active_hits.append(coord)
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = coord[0] + dr, coord[1] + dc
                    if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                        if (nr, nc) not in self.player_board.attacks and (nr, nc) not in self._ai_target_queue:
                            self._ai_target_queue.append((nr, nc))
        else:
            self.last_computer_result = f"Enemy missed at {coord}."

        if self.player_board.all_sunk():
            self.phase = "finished"
            self.winner = "computer"

    def _choose_ai_coordinate(self) -> Tuple[int, int]:
        available = [
            (r, c)
            for r in range(BOARD_SIZE)
            for c in range(BOARD_SIZE)
            if (r, c) not in self.player_board.attacks
        ]

        # Difficulty 1 (Easy): pure random attack
        if self.difficulty == 1:
            return random.choice(available)

        # Difficulty 3 (Hard): axis-locked targeter prioritizes collinear extensions
        if self.difficulty == 3 and len(self._ai_active_hits) >= 2:
            aligned = self._axis_aligned_targets()
            if aligned:
                return aligned[0]

        # Difficulty 4 (Godlike): probability density heatmap over remaining ship sizes
        if self.difficulty == 4:
            return self._godlike_probability_target(available)

        # Difficulty 2 (Medium) & Hard fallback: target queue + checkerboard parity hunt
        while self._ai_target_queue:
            candidate = self._ai_target_queue.pop(0)
            if candidate not in self.player_board.attacks:
                return candidate

        parity = [(r, c) for (r, c) in available if (r + c) % 2 == 0]
        return random.choice(parity if parity else available)

    def _axis_aligned_targets(self) -> List[Tuple[int, int]]:
        hits = sorted(self._ai_active_hits)
        candidates: List[Tuple[int, int]] = []
        for i in range(len(hits)):
            for j in range(i + 1, len(hits)):
                r1, c1 = hits[i]
                r2, c2 = hits[j]
                if r1 == r2:
                    for nc in (min(c1, c2) - 1, max(c1, c2) + 1):
                        if 0 <= nc < BOARD_SIZE and (r1, nc) not in self.player_board.attacks:
                            candidates.append((r1, nc))
                elif c1 == c2:
                    for nr in (min(r1, r2) - 1, max(r1, r2) + 1):
                        if 0 <= nr < BOARD_SIZE and (nr, c1) not in self.player_board.attacks:
                            candidates.append((nr, c1))
        return candidates

    def _godlike_probability_target(self, available: List[Tuple[int, int]]) -> Tuple[int, int]:
        remaining_sizes = [
            ship.size for ship in self.player_board.ships.values() if not ship.is_sunk
        ]
        if not remaining_sizes:
            remaining_sizes = [2]

        active_hit_set = set(self._ai_active_hits)
        blocked_cells = {
            coord
            for coord, outcome in self.player_board.attacks.items()
            if outcome == "miss" or coord not in active_hit_set
        }

        scores: Dict[Tuple[int, int], int] = {coord: 0 for coord in available}
        for size in remaining_sizes:
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    for dr, dc in ((0, 1), (1, 0)):
                        coords = [(r + dr * k, c + dc * k) for k in range(size)]
                        if all(0 <= cr < BOARD_SIZE and 0 <= cc < BOARD_SIZE for cr, cc in coords):
                            if any(coord in blocked_cells for coord in coords):
                                continue
                            hits_covered = sum(1 for coord in coords if coord in active_hit_set)
                            weight = 1 + hits_covered * 50
                            for coord in coords:
                                if coord in scores:
                                    scores[coord] += weight

        max_score = max(scores.values())
        best = [coord for coord, sc in scores.items() if sc == max_score]
        return random.choice(best)

    def get_sanitized_my_fleet(self) -> List[List[str]]:
        """
        Returns 10x10 grid for My Fleet:
        'water' | 'ship' | 'hit' | 'miss' | 'sunk'
        """
        grid = [["water" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        for coord, ship_name in self.player_board.occupied.items():
            ship = self.player_board.ships[ship_name]
            if ship.is_sunk:
                grid[coord[0]][coord[1]] = "sunk"
            else:
                grid[coord[0]][coord[1]] = "ship"
        for coord, result in self.player_board.attacks.items():
            if result == "miss":
                grid[coord[0]][coord[1]] = "miss"
            elif result == "hit":
                ship_name = self.player_board.occupied[coord]
                grid[coord[0]][coord[1]] = "sunk" if self.player_board.ships[ship_name].is_sunk else "hit"
        return grid

    def get_sanitized_enemy_waters(self) -> List[List[str]]:
        """
        Returns 10x10 grid for Enemy Waters.
        SECURITY: Never exposes unhit enemy ship positions!
        Values: 'unknown' | 'hit' | 'miss' | 'sunk'
        """
        grid = [["unknown" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        for coord, result in self.enemy_board.attacks.items():
            if result == "miss":
                grid[coord[0]][coord[1]] = "miss"
            elif result == "hit":
                ship_name = self.enemy_board.occupied[coord]
                grid[coord[0]][coord[1]] = "sunk" if self.enemy_board.ships[ship_name].is_sunk else "hit"
        return grid

    def get_state_snapshot(self) -> dict:
        placed_ships = list(self.player_board.ships.keys())
        unplaced_ships = [
            {"name": name, "size": size}
            for name, size in FLEET_CONFIG.items()
            if name not in self.player_board.ships
        ]
        enemy_sunk = [name for name, ship in self.enemy_board.ships.items() if ship.is_sunk]
        player_sunk = [name for name, ship in self.player_board.ships.items() if ship.is_sunk]
        return {
            "phase": self.phase,
            "difficulty": self.difficulty,
            "difficulty_label": DIFFICULTY_LABELS[self.difficulty],
            "my_fleet": self.get_sanitized_my_fleet(),
            "enemy_waters": self.get_sanitized_enemy_waters(),
            "placed_ships": placed_ships,
            "unplaced_ships": unplaced_ships,
            "player_ships_remaining": self.player_board.ships_remaining() if self.player_board.all_ships_placed() else len(placed_ships),
            "enemy_ships_remaining": self.enemy_board.ships_remaining(),
            "player_sunk_ships": player_sunk,
            "enemy_sunk_ships": enemy_sunk,
            "player_attacks": self.player_attacks_count,
            "computer_attacks": self.computer_attacks_count,
            "winner": self.winner,
            "game_over": self.phase == "finished",
            "last_player_result": self.last_player_result,
            "last_computer_result": self.last_computer_result,
        }
