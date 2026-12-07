from fastapi import APIRouter, HTTPException, status

from app.core.session_manager import session_manager
from app.games.game_of_life.repository import Repository
from app.games.game_of_life.schemas import (
    CellActionRequest,
    GameOfLifeStateResponse,
    PresetInfo,
    PresetRequest,
    TickRequest,
)
from app.games.game_of_life.services import PRESET_SHAPES, BoardException, Service
from app.shared.schemas import DeleteSessionResponse

GAME_TYPE = "game_of_life"
router = APIRouter(prefix="/api/games/game-of-life", tags=["Game of Life"])

_PRESET_LIST = [
    PresetInfo(id=k, label=v["label"], description=v["description"])
    for k, v in PRESET_SHAPES.items()
]


def _new_gol_service() -> Service:
    repo = Repository()
    service = Service(repo)
    service.create_board()
    # Start with the classic '101' oscillator loaded so users can press Start immediately
    service.load_preset("101")
    return service


def _build_response(session_id: str, service: Service, message: str | None = None) -> GameOfLifeStateResponse:
    board = [list(row) for row in service.repository.get_board()]
    rows = len(board)
    cols = len(board[0]) if rows else 0
    alive_count = sum(1 for row in board for cell in row if cell == 'X')
    return GameOfLifeStateResponse(
        session_id=session_id,
        board=board,
        rows=rows,
        cols=cols,
        generation=service.generation_count,
        alive_count=alive_count,
        presets=_PRESET_LIST,
        message=message,
    )


@router.post("/", response_model=GameOfLifeStateResponse, status_code=status.HTTP_201_CREATED)
def start_game_of_life():
    service = _new_gol_service()
    session = session_manager.create_session(GAME_TYPE, service)
    return _build_response(session.session_id, service, "Game of Life started (101 oscillator loaded)")


@router.get("/{session_id}", response_model=GameOfLifeStateResponse)
def get_game_of_life_state(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        return _build_response(session.session_id, session.state)


@router.post("/{session_id}/place", response_model=GameOfLifeStateResponse)
def place_cell(session_id: str, payload: CellActionRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        board = service.repository.get_board()
        if payload.x >= len(board) or payload.y >= len(board[0]):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coordinates out of bounds")
        try:
            service.place_blinker(payload.x, payload.y)
        except BoardException as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        return _build_response(session.session_id, service, f"Placed cell at ({payload.x}, {payload.y})")


@router.post("/{session_id}/toggle", response_model=GameOfLifeStateResponse)
def toggle_cell(session_id: str, payload: CellActionRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        board = service.repository.get_board()
        if payload.x >= len(board) or payload.y >= len(board[0]):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Coordinates out of bounds")
        service.toggle_cell(payload.x, payload.y)
        return _build_response(session.session_id, service, f"Toggled cell ({payload.x}, {payload.y})")


@router.post("/{session_id}/preset", response_model=GameOfLifeStateResponse)
def load_preset_shape(session_id: str, payload: PresetRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        try:
            service.load_preset(payload.preset)
        except BoardException as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
        label = PRESET_SHAPES[payload.preset]["label"]
        return _build_response(session.session_id, service, f"Loaded preset: {label}")


@router.post("/{session_id}/tick", response_model=GameOfLifeStateResponse)
def tick_generations(session_id: str, payload: TickRequest):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        service.tick_generations(payload.generations)
        return _build_response(session.session_id, service, f"Advanced {payload.generations} generation(s)")


@router.post("/{session_id}/save", response_model=GameOfLifeStateResponse)
def save_board(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        service.save_filename()
        return _build_response(session.session_id, service, "Board saved to saved_board.txt")


@router.post("/{session_id}/load", response_model=GameOfLifeStateResponse)
def load_board(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        loaded = service.load_saved_board()
        if not loaded:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No valid saved board found")
        service.generation_count = 0
        return _build_response(session.session_id, service, "Loaded board from saved_board.txt")


@router.post("/{session_id}/restart", response_model=GameOfLifeStateResponse)
def restart_game_of_life(session_id: str):
    session = session_manager.get_session(session_id, GAME_TYPE)
    with session.lock:
        service: Service = session.state
        service.create_board()
        return _build_response(session.session_id, service, "Board cleared")


@router.delete("/{session_id}", response_model=DeleteSessionResponse)
def delete_game_of_life(session_id: str):
    session_manager.delete_session(session_id, GAME_TYPE)
    return DeleteSessionResponse(session_id=session_id)
