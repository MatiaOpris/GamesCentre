from pydantic import BaseModel, Field


class HangmanGuessRequest(BaseModel):
    letter: str = Field(min_length=1, max_length=1)


class HangmanAddSentenceRequest(BaseModel):
    sentence: str = Field(min_length=3, max_length=200)


class HangmanStateResponse(BaseModel):
    session_id: str
    masked_sentence: str
    built_hangman: str
    wrong_guesses: int
    max_wrong_guesses: int
    remaining_attempts: int
    guessed_letters: list[str]
    game_status: int  # -1 playing, 0 lost, 1 won
    game_over: bool
    won: bool
    revealed_sentence: str | None = None
    message: str | None = None
