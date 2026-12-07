from pydantic import BaseModel


class DeleteSessionResponse(BaseModel):
    session_id: str
    deleted: bool = True
    message: str = "Session ended"


class HealthResponse(BaseModel):
    status: str = "ok"
    games: list[str]
