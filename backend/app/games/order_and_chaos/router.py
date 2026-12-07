from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.order_and_chaos.repository import BoardError, Repository
from app.games.order_and_chaos.schemas import (
    OrderAndChaosLoadRequest,
    OrderAndChaosMoveRequest,
    OrderAndChaosStartRequest,
    OrderAndChaosStateResponse,
)
from app.games.order_and_chaos.services import CoordinatesError, Service
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "order_and_chaos"
router = APIRouter(prefix="/api/games/order-and-chaos", tags=["Order and Chaos"])


def _build_response(session_id: str, service: Service, message: str | None = None) -> OrderAndChaosStateResponse:
    raw_board = service.repository.get_board()
    clean_board = [['' if cell == '1' else cell for cell in row] for row in raw_board]
    game_status, winning_symbol = service.check_game_status()
    return OrderAndChaosStateResponse(
        session_id=session_id,
        board=clean_board,
        status=game_status,
        winning_symbol=winning_symbol,
        saved_boards_count=service.repository.count_saved_boards(),
        message=message,
    )


@router.get("/saved-boards")
def get_saved_boards_count():
    repo = Repository()
    return {"saved_boards_count": repo.count_saved_boards()}


@router.post("/", response_model=OrderAndChaosStateResponse, status_code=status.HTTP_201_CREATED)
def start_order_and_chaos(payload: OrderAndChaosStartRequest | None = None):
    repo = Repository()
    service = Service(repo)
    try:
        if payload and payload.load_index is not None:
            service.start_game(1, payload.load_index)
            msg = f"Loaded saved board #{payload.load_index}"
        else:
            service.start_game(0, 0)
            msg = "Order and Chaos started"
    except BoardError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    session = session_manager.create_session(GAME_TYPE, service)
    return _build_response(session.session_id, service, msg)


@router.get("/{session_id}", response_model=OrderAndChaosStateResponse)
def get_order_and_chaos_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/move", response_model=OrderAndChaosStateResponse)
def make_order_and_chaos_move(session_id: str, payload: OrderAndChaosMoveRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        current_status, _ = service.check_game_status()
        if current_status != "playing":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        try:
            service.human_and_ai_moves(payload.x, payload.y, payload.char)
        except CoordinatesError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        new_status, sym = service.check_game_status()
        if new_status == "order_wins":
            msg = f"Order wins with 5 '{sym}'s in a row!"
        elif new_status == "chaos_wins":
            msg = "Chaos wins! Board is full with no 5 in a row."
        else:
            msg = f"Placed {payload.char} at ({payload.x}, {payload.y})"
        return _build_response(session.session_id, service, msg)


@router.post("/{session_id}/save", response_model=OrderAndChaosStateResponse)
def save_order_and_chaos_game(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        service.save_game()
        return _build_response(session.session_id, service, "Board saved to boards.txt")


@router.post("/{session_id}/load", response_model=OrderAndChaosStateResponse)
def load_order_and_chaos_game(session_id: str, payload: OrderAndChaosLoadRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        try:
            service.start_game(1, payload.index)
        except BoardError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, service, f"Loaded saved board #{payload.index}")


@router.post("/{session_id}/restart", response_model=OrderAndChaosStateResponse)
def restart_order_and_chaos(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        service.start_game(0, 0)
        return _build_response(session.session_id, service, "Board reset")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_order_and_chaos(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
