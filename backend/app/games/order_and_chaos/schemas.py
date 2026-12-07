from typing import Literal
from pydantic import BaseModel, Field


class OrderAndChaosStartRequest(BaseModel):
    load_index: int | None = Field(default=None, ge=0)
    difficulty: int = Field(default=2, ge=1, le=4)


class OrderAndChaosMoveRequest(BaseModel):
    x: int = Field(ge=0, le=5)
    y: int = Field(ge=0, le=5)
    char: Literal["X", "O"]


class OrderAndChaosLoadRequest(BaseModel):
    index: int = Field(ge=0)


class OrderAndChaosStateResponse(BaseModel):
    session_id: str
    board: list[list[str]]
    difficulty: int = 2
    difficulty_label: str = "Medium"
    status: Literal["playing", "order_wins", "chaos_wins"]
    winning_symbol: str | None = None
    saved_boards_count: int
    message: str | None = None
