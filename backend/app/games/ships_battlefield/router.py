from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.ships_battlefield.engine import (
    DIFFICULTY_LABELS,
    BattleshipError,
    ShipsBattlefieldGame,
)
from app.games.ships_battlefield.schemas import (
    AttackRequest,
    ShipPlacementRequest,
    ShipsBattlefieldStartRequest,
    ShipsBattlefieldStateResponse,
)
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "ships_battlefield"
router = APIRouter(prefix="/api/games/ships-battlefield", tags=["Ships Battlefield"])


def _build_response(
    session_id: str,
    game: ShipsBattlefieldGame,
    message: str | None = None,
) -> ShipsBattlefieldStateResponse:
    snap = game.get_state_snapshot()
    return ShipsBattlefieldStateResponse(session_id=session_id, message=message, **snap)


@router.post("/", response_model=ShipsBattlefieldStateResponse, status_code=status.HTTP_201_CREATED)
def start_ships_battlefield(payload: ShipsBattlefieldStartRequest | None = None):
    difficulty = payload.difficulty if payload else 2
    game = ShipsBattlefieldGame(difficulty=difficulty)
    session = session_manager.create_session(GAME_TYPE, game)
    return _build_response(
        session.session_id,
        game,
        f"Place your fleet on My Fleet ({DIFFICULTY_LABELS[difficulty]})",
    )


@router.get("/{session_id}", response_model=ShipsBattlefieldStateResponse)
def get_ships_battlefield_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/place", response_model=ShipsBattlefieldStateResponse)
def place_ship(session_id: str, payload: ShipPlacementRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        game: ShipsBattlefieldGame = session.state
        try:
            game.place_player_ship(payload.ship_name, payload.row, payload.col, payload.orientation)
        except BattleshipError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        msg = (
            "All ships placed! Battle phase started — fire on Enemy Waters."
            if game.phase == "battle"
            else f"Placed {payload.ship_name}"
        )
        return _build_response(session.session_id, game, msg)


@router.post("/{session_id}/randomize", response_model=ShipsBattlefieldStateResponse)
def randomize_fleet(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        game: ShipsBattlefieldGame = session.state
        try:
            game.randomize_player_fleet()
        except BattleshipError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, game, "Fleet placed randomly! Battle phase started.")


@router.post("/{session_id}/clear-placement", response_model=ShipsBattlefieldStateResponse)
def clear_placement(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        game: ShipsBattlefieldGame = session.state
        try:
            game.clear_player_placement()
        except BattleshipError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, game, "Placement cleared")


@router.post("/{session_id}/attack", response_model=ShipsBattlefieldStateResponse)
def attack_enemy(session_id: str, payload: AttackRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        game: ShipsBattlefieldGame = session.state
        try:
            game.attack_enemy(payload.row, payload.col)
        except BattleshipError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        if game.phase == "finished":
            msg = "Victory! You sunk the entire enemy fleet!" if game.winner == "human" else "Defeat! Your fleet was destroyed."
        else:
            msg = game.last_player_result
        return _build_response(session.session_id, game, msg)


@router.post("/{session_id}/restart", response_model=ShipsBattlefieldStateResponse)
def restart_ships_battlefield(session_id: str, payload: ShipsBattlefieldStartRequest | None = None):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        current_diff = session.state.difficulty
        new_diff = payload.difficulty if payload is not None else current_diff
        session.state = ShipsBattlefieldGame(difficulty=new_diff)
        return _build_response(
            session.session_id,
            session.state,
            f"Ships Battlefield restarted ({DIFFICULTY_LABELS[new_diff]})",
        )


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_ships_battlefield(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
