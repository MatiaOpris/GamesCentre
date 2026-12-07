from typing import Literal
from pydantic import BaseModel, Field


class ShipsBattlefieldStartRequest(BaseModel):
    difficulty: int = Field(default=2, ge=1, le=4)


class ShipPlacementRequest(BaseModel):
    ship_name: Literal["carrier", "battleship", "cruiser", "submarine", "destroyer"]
    row: int = Field(ge=0, le=9)
    col: int = Field(ge=0, le=9)
    orientation: Literal["H", "V"]


class AttackRequest(BaseModel):
    row: int = Field(ge=0, le=9)
    col: int = Field(ge=0, le=9)


class UnplacedShipInfo(BaseModel):
    name: str
    size: int


class ShipsBattlefieldStateResponse(BaseModel):
    session_id: str
    phase: Literal["placement", "battle", "finished"]
    difficulty: int = 2
    difficulty_label: str = "Medium"
    my_fleet: list[list[str]]
    enemy_waters: list[list[str]]
    placed_ships: list[str]
    unplaced_ships: list[UnplacedShipInfo]
    player_ships_remaining: int
    enemy_ships_remaining: int
    player_sunk_ships: list[str]
    enemy_sunk_ships: list[str]
    player_attacks: int
    computer_attacks: int
    winner: Literal["human", "computer"] | None = None
    game_over: bool
    last_player_result: str | None = None
    last_computer_result: str | None = None
    message: str | None = None
