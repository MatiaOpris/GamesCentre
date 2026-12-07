from typing import Literal
from pydantic import BaseModel, Field


class SnakeStateResponse(BaseModel):
    session_id: str
    board: list[list[str]]
    board_size: int
    snake_body: list[list[int]] = []
    score: int
    snake_size: int
    direction: Literal["up", "right", "down", "left"]
    game_status: int
    game_over: bool
    message: str | None = None


class SnakeDirectionRequest(BaseModel):
    direction: Literal["up", "right", "down", "left"]


class SnakeMoveRequest(BaseModel):
    distance: int = Field(default=1, ge=1, le=20)
