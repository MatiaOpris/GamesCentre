from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.snake.repository import Repository
from app.games.snake.schemas import (
    SnakeDirectionRequest,
    SnakeMoveRequest,
    SnakeStateResponse,
)
from app.games.snake.services import Service
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "snake"
router = APIRouter(prefix="/api/games/snake", tags=["Snake"])


def _new_snake_service() -> Service:
    repo = Repository()
    service = Service(repo)
    service.create_board()
    service.place_apples()
    service.place_snake()
    return service


def _build_response(session_id: str, service: Service, message: str | None = None) -> SnakeStateResponse:
    snap = service.get_state_snapshot()
    return SnakeStateResponse(session_id=session_id, message=message, **snap)


@router.post("/", response_model=SnakeStateResponse, status_code=status.HTTP_201_CREATED)
def start_snake_game():
    service = _new_snake_service()
    session = session_manager.create_session(GAME_TYPE, service)
    return _build_response(session.session_id, service, "Snake game started")


@router.get("/{session_id}", response_model=SnakeStateResponse)
def get_snake_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/direction", response_model=SnakeStateResponse)
def change_snake_direction(session_id: str, payload: SnakeDirectionRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        if service.check_game_status() == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        result = service.change_direction(payload.direction)
        if result == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You can't turn 180 degrees")
        return _build_response(session.session_id, service, f"Direction set to {payload.direction}")


@router.post("/{session_id}/move", response_model=SnakeStateResponse)
def move_snake(session_id: str, payload: SnakeMoveRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        if service.check_game_status() == 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        service.move_distance(payload.distance)
        msg = "Game over" if service.check_game_status() == 0 else "Moved"
        return _build_response(session.session_id, service, msg)


@router.post("/{session_id}/restart", response_model=SnakeStateResponse)
def restart_snake_game(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        session.state = _new_snake_service()
        return _build_response(session.session_id, session.state, "Snake game restarted")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_snake_game(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
