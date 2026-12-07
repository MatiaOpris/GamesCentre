from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.hangman.repository import Repository
from app.games.hangman.schemas import (
    HangmanAddSentenceRequest,
    HangmanGuessRequest,
    HangmanStateResponse,
)
from app.games.hangman.service import SentenceError, Service
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "hangman"
router = APIRouter(prefix="/api/games/hangman", tags=["Hangman"])


def _new_hangman_service() -> Service:
    repo = Repository()
    service = Service(repo)
    service.initialise_sentences()
    service.choose_sentence()
    return service


def _build_response(session_id: str, service: Service, message: str | None = None) -> HangmanStateResponse:
    snap = service.get_state_snapshot()
    return HangmanStateResponse(session_id=session_id, message=message, **snap)


@router.post("/", response_model=HangmanStateResponse, status_code=status.HTTP_201_CREATED)
def start_hangman():
    service = _new_hangman_service()
    session = session_manager.create_session(GAME_TYPE, service)
    return _build_response(session.session_id, service, "Hangman started")


@router.get("/{session_id}", response_model=HangmanStateResponse)
def get_hangman_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/guess", response_model=HangmanStateResponse)
def guess_letter(session_id: str, payload: HangmanGuessRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        if service.check_game_status() in (0, 1):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        prev_wrong = service.get_state_snapshot()["wrong_guesses"]
        service.evaluate_letter(payload.letter)
        snap = service.get_state_snapshot()
        if snap["game_status"] == 1:
            msg = "You won!"
        elif snap["game_status"] == 0:
            msg = "You lost!"
        elif snap["wrong_guesses"] > prev_wrong:
            msg = f"'{payload.letter}' is not in the remaining hidden letters"
        else:
            msg = f"Good guess! Revealed '{payload.letter}'"
        return _build_response(session.session_id, service, msg)


@router.post("/{session_id}/sentences", response_model=HangmanStateResponse)
def add_custom_sentence(session_id: str, payload: HangmanAddSentenceRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        try:
            service.add_sentence(payload.sentence)
        except SentenceError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, service, "Sentence added to sentences.txt")


@router.post("/{session_id}/restart", response_model=HangmanStateResponse)
def restart_hangman(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        session.state = _new_hangman_service()
        return _build_response(session.session_id, session.state, "New sentence chosen")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_hangman(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
