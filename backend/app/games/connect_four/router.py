from dataclasses import dataclass
from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.connect_four.board import Board
from app.games.connect_four.board_repository import (
    BoardActions,
    BoardException,
    ComputerStrategy,
)
from app.games.connect_four.schemas import (
    ConnectFourMoveRequest,
    ConnectFourStartRequest,
    ConnectFourStateResponse,
)
from app.games.connect_four.services import Services
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "connect_four"
router = APIRouter(prefix="/api/games/connect-four", tags=["Connect Four"])

DIFFICULTY_LABELS = {1: "Easy", 2: "Medium", 3: "Hard", 4: "Godlike"}


@dataclass
class ConnectFourSessionState:
    services: Services
    difficulty: int


def _new_connect_four_state(difficulty: int) -> ConnectFourSessionState:
    board = Board()
    board_action = BoardActions(board, None)
    computer_strategy = ComputerStrategy(board_action)
    board_action.computer_strategy = computer_strategy
    services = Services(board_action)
    return ConnectFourSessionState(services=services, difficulty=difficulty)


def _build_response(
    session_id: str,
    state: ConnectFourSessionState,
    message: str | None = None,
) -> ConnectFourStateResponse:
    raw_board = state.services.get_board()
    playable_board = [raw_board[row][1:8] for row in range(1, 7)]
    game_over, winner_code = state.services.is_game_over()
    winner = None
    winning_cells: list[list[int]] = []
    if game_over:
        if winner_code == '1':
            winner = "human"
            winning_cells = BoardActions.get_winning_cells_on_board(raw_board, '1')
        elif winner_code == '2':
            winner = "computer"
            winning_cells = BoardActions.get_winning_cells_on_board(raw_board, '2')
        else:
            winner = "draw"
    return ConnectFourStateResponse(
        session_id=session_id,
        board=playable_board,
        difficulty=state.difficulty,
        difficulty_label=DIFFICULTY_LABELS[state.difficulty],
        game_over=game_over,
        winner=winner,
        winning_cells=winning_cells,
        message=message,
    )


@router.post("/", response_model=ConnectFourStateResponse, status_code=status.HTTP_201_CREATED)
def start_connect_four(payload: ConnectFourStartRequest | None = None):
    difficulty = payload.difficulty if payload else 2
    state = _new_connect_four_state(difficulty)
    session = session_manager.create_session(GAME_TYPE, state)
    return _build_response(
        session.session_id,
        state,
        f"Connect Four started ({DIFFICULTY_LABELS[difficulty]})",
    )


@router.get("/{session_id}", response_model=ConnectFourStateResponse)
def get_connect_four_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/move", response_model=ConnectFourStateResponse)
def make_connect_four_move(session_id: str, payload: ConnectFourMoveRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        state: ConnectFourSessionState = session.state
        game_over, _ = state.services.is_game_over()
        if game_over:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Game is already over")
        try:
            state.services.add_move_on_board(payload.column, '1')
        except BoardException as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

        game_over, winner_code = state.services.is_game_over()
        if not game_over:
            state.services.computer_move(state.difficulty)
            game_over, winner_code = state.services.is_game_over()

        if game_over:
            if winner_code == '1':
                msg = "You win!"
            elif winner_code == '2':
                msg = "Computer wins!"
            else:
                msg = "Draw!"
        else:
            msg = f"Dropped piece in column {chr(ord('A') + payload.column - 1)}"
        return _build_response(session.session_id, state, msg)


@router.post("/{session_id}/restart", response_model=ConnectFourStateResponse)
def restart_connect_four(session_id: str, payload: ConnectFourStartRequest | None = None):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        state: ConnectFourSessionState = session.state
        if payload is not None:
            state.difficulty = payload.difficulty
        state.services.restart_game()
        return _build_response(session.session_id, state, "Connect Four restarted")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_connect_four(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
