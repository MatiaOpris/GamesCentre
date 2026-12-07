from pydantic import BaseModel, Field


class ScrambleSwapRequest(BaseModel):
    first_word: int = Field(ge=0)
    first_letter: int = Field(ge=0)
    second_word: int = Field(ge=0)
    second_letter: int = Field(ge=0)


class ScrambleStateResponse(BaseModel):
    session_id: str
    sentence: str
    words: list[str]
    score: int
    can_undo: bool
    game_status: int | None
    game_over: bool
    won: bool
    target_sentence: str | None = None
    message: str | None = None
