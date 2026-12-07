from typing import Literal
from pydantic import BaseModel, Field


class ConnectFourStartRequest(BaseModel):
    difficulty: int = Field(default=2, ge=1, le=4)


class ConnectFourMoveRequest(BaseModel):
    column: int = Field(ge=1, le=7)


class ConnectFourStateResponse(BaseModel):
    session_id: str
    board: list[list[str]]  # 6x7 playable grid ('0', '1', '2')
    difficulty: int
    difficulty_label: str
    game_over: bool
    winner: Literal["human", "computer", "draw"] | None = None
    winning_cells: list[list[int]] = []
    message: str | None = None
