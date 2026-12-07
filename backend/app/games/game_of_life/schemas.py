from pydantic import BaseModel, Field


class GameOfLifeStateResponse(BaseModel):
    session_id: str
    board: list[list[str]]
    generation: int
    alive_count: int
    message: str | None = None


class CellActionRequest(BaseModel):
    x: int = Field(ge=0, le=7)
    y: int = Field(ge=0, le=7)


class TickRequest(BaseModel):
    generations: int = Field(default=1, ge=1, le=50)
