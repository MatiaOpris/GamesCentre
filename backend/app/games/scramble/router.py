from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.scramble.repository import Repository
from app.games.scramble.schemas import ScrambleStateResponse, ScrambleSwapRequest
from app.games.scramble.services import SentenceError, Service
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "scramble"
router = APIRouter(prefix="/api/games/scramble", tags=["Scramble"])


def _new_scramble_service() -> Service:
    repo = Repository()
    service = Service(repo)
    service.read_sentence_from_text_file()
    service.scramble_sentence()
    return service


def _build_response(session_id: str, service: Service, message: str | None = None) -> ScrambleStateResponse:
    snap = service.get_state_snapshot()
    return ScrambleStateResponse(session_id=session_id, message=message, **snap)


@router.post("/", response_model=ScrambleStateResponse, status_code=status.HTTP_201_CREATED)
def start_scramble():
    service = _new_scramble_service()
    session = session_manager.create_session(GAME_TYPE, service)
    return _build_response(session.session_id, service, "Scramble game started")


@router.get("/{session_id}", response_model=ScrambleStateResponse)
def get_scramble_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/swap", response_model=ScrambleStateResponse)
def swap_scramble_letters(session_id: str, payload: ScrambleSwapRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        if service.check_game_status() in (0, 1):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        try:
            service.swap_letters(
                payload.first_word,
                payload.first_letter,
                payload.second_word,
                payload.second_letter,
            )
        except SentenceError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

        status_code = service.check_game_status()
        if status_code == 1:
            msg = "Congratulations! You unscrambled the sentence!"
        elif status_code == 0:
            msg = "Out of moves! Game lost."
        else:
            msg = "Swapped letters"
        return _build_response(session.session_id, service, msg)


@router.post("/{session_id}/undo", response_model=ScrambleStateResponse)
def undo_scramble(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        if service.check_game_status() in (0, 1):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        try:
            service.undo_last_operation()
        except SentenceError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, service, "Undid last swap")


@router.post("/{session_id}/restart", response_model=ScrambleStateResponse)
def restart_scramble(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        session.state = _new_scramble_service()
        return _build_response(session.session_id, session.state, "New sentence scrambled")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_scramble(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
