from pydantic import BaseModel, Field


class PresetInfo(BaseModel):
    id: str
    label: str
    description: str


class GameOfLifeStateResponse(BaseModel):
    session_id: str
    board: list[list[str]]
    rows: int
    cols: int
    generation: int
    alive_count: int
    presets: list[PresetInfo] = []
    message: str | None = None


class CellActionRequest(BaseModel):
    x: int = Field(ge=0, le=100)
    y: int = Field(ge=0, le=100)


class TickRequest(BaseModel):
    generations: int = Field(default=1, ge=1, le=50)


class PresetRequest(BaseModel):
    preset: str = Field(min_length=1, max_length=64)
