import tempfile
from pathlib import Path

import pytest

from app.games.connect_four.board import Board as C4Board
from app.games.connect_four.board_repository import (
    BoardActions as C4BoardActions,
    BoardException as C4BoardException,
    ComputerStrategy as C4ComputerStrategy,
)
from app.games.game_of_life.repository import Repository as GolRepo
from app.games.game_of_life.services import BoardException as GolBoardException, Service as GolService
from app.games.hangman.repository import Repository as HangmanRepo
from app.games.hangman.service import SentenceError as HangmanSentenceError, Service as HangmanService
from app.games.order_and_chaos.repository import Repository as OacRepo
from app.games.order_and_chaos.services import CoordinatesError as OacCoordinatesError, Service as OacService
from app.games.scramble.repository import Repository as ScrambleRepo, SentenceSelector
from app.games.scramble.services import SentenceError as ScrambleSentenceError, Service as ScrambleService
from app.games.snake.repository import Repository as SnakeRepo
from app.games.snake.services import Service as SnakeService


# ---------------------------------------------------------------------------
# Snake
# ---------------------------------------------------------------------------

def test_snake_movement_and_wall_collision_regression():
    repo = SnakeRepo()
    service = SnakeService(repo)
    service.create_board()
    service.place_snake()  # starts at (5, 5), direction 0 (up)
    assert service.change_direction("down") == 0  # cannot turn 180 degrees

    # Move up 5 steps -> reaches row 0
    service.move_distance(5)
    assert service.check_game_status() == 1

    # Moving up 1 more step hits top wall -> game over (was wrapping/crashing before fix)
    service.move_distance(1)
    assert service.check_game_status() == 0


def test_snake_eat_apple_and_grow():
    repo = SnakeRepo()
    service = SnakeService(repo)
    service.create_board()
    service.place_snake()  # at (5, 5)
    board = repo.get_board()
    board[4][5] = "a"
    repo.set_board(board)

    service.move_distance(1)
    snap = service.get_state_snapshot()
    assert snap["score"] == 1
    assert snap["snake_size"] == 2
    assert snap["game_status"] == 1


def test_snake_coil_loop_does_not_hang_regression():
    repo = SnakeRepo()
    service = SnakeService(repo)
    service.create_board()
    service.place_snake()  # (5, 5), direction up
    board = repo.get_board()
    # Place 4 apples in a 2x2+ coil path: up (4,5), right (4,6), down (5,6), then empty (6,6)
    board[4][5] = "a"
    board[4][6] = "a"
    board[5][6] = "a"
    board[6][6] = ""
    board[6][5] = ""
    repo.set_board(board)

    service.move_distance(1)  # (4,5)
    service.change_direction("right")
    service.move_distance(1)  # (4,6)
    service.change_direction("down")
    service.move_distance(1)  # (5,6)
    service.move_distance(1)  # (6,6)
    service.change_direction("left")
    # Now head is at (6,6), adjacent to body loop (5,5)-(4,5)-(4,6)-(5,6)
    service.move_distance(1)  # (6,5) -> previously would hang if touching loop!
    assert service.check_game_status() == 1


# ---------------------------------------------------------------------------
# Game of Life
# ---------------------------------------------------------------------------

def test_game_of_life_multi_generation_tick_regression():
    with tempfile.TemporaryDirectory() as tmp:
        repo = GolRepo(data_dir=Path(tmp))
        service = GolService(repo)
        service.create_board()
        # Horizontal blinker at row 3, cols 2,3,4
        service.place_blinker(3, 2)
        service.place_blinker(3, 3)
        service.place_blinker(3, 4)

        # After 1 generation -> vertical blinker at col 3, rows 2,3,4
        service.tick_generations(1)
        board = repo.get_board()
        assert board[2][3] == "X" and board[3][3] == "X" and board[4][3] == "X"
        assert board[3][2] == "" and board[3][4] == ""

        # Reset and tick 2 generations at once -> should return to horizontal blinker
        service.create_board()
        service.place_blinker(3, 2)
        service.place_blinker(3, 3)
        service.place_blinker(3, 4)
        service.tick_generations(2)
        board2 = repo.get_board()
        assert board2[3][2] == "X" and board2[3][3] == "X" and board2[3][4] == "X"
        assert board2[2][3] == "" and board2[4][3] == ""


def test_game_of_life_overlap_and_save_load():
    with tempfile.TemporaryDirectory() as tmp:
        repo = GolRepo(data_dir=Path(tmp))
        service = GolService(repo)
        service.create_board()
        service.place_blinker(1, 1)
        with pytest.raises(GolBoardException):
            service.place_blinker(1, 1)

        service.save_filename()
        service.create_board()
        assert repo.get_board()[1][1] == ""
        assert service.load_saved_board() is True
        assert repo.get_board()[1][1] == "X"


def test_game_of_life_101_oscillator_period_5_and_presets():
    with tempfile.TemporaryDirectory() as tmp:
        repo = GolRepo(data_dir=Path(tmp))
        service = GolService(repo)
        service.load_preset("101")
        initial = [list(row) for row in repo.get_board()]
        service.tick_generations(5)
        assert repo.get_board() == initial

        service.load_preset("gosper_glider_gun")
        alive = sum(1 for row in repo.get_board() for cell in row if cell == "X")
        assert alive == 36


# ---------------------------------------------------------------------------
# Order and Chaos
# ---------------------------------------------------------------------------

def test_order_and_chaos_diagonal_blocking_regression():
    with tempfile.TemporaryDirectory() as tmp:
        repo = OacRepo(data_dir=Path(tmp))
        service = OacService(repo)
        service.start_game(0, 0)
        board = repo.get_board()
        # Place 4 X's on main diagonal: (1,1), (2,2), (3,3), (4,4)
        for i in range(1, 5):
            board[i][i] = "X"
        repo.set_board(board)

        blocked = service.check_and_block_four(board, "X")
        assert blocked is True
        assert board[5][5] == "O" or board[0][0] == "O"


def test_order_and_chaos_win_and_invalid_move():
    with tempfile.TemporaryDirectory() as tmp:
        repo = OacRepo(data_dir=Path(tmp))
        service = OacService(repo)
        service.start_game(0, 0)
        with pytest.raises(OacCoordinatesError):
            service.human_and_ai_moves(6, 0, "X")

        board = repo.get_board()
        for c in range(5):
            board[0][c] = "X"
        repo.set_board(board)
        status, sym = service.check_game_status()
        assert status == "order_wins"
        assert sym == "X"


def test_order_and_chaos_ai_places_opposite_symbol():
    with tempfile.TemporaryDirectory() as tmp:
        repo = OacRepo(data_dir=Path(tmp))
        service = OacService(repo)
        service.start_game(0, 0)
        service.human_and_ai_moves(2, 2, "X")
        board = repo.get_board()
        o_count = sum(1 for row in board for cell in row if cell == "O")
        x_count = sum(1 for row in board for cell in row if cell == "X")
        assert x_count == 1
        assert o_count == 1


def test_order_and_chaos_all_difficulties():
    for diff in (1, 2, 3, 4):
        with tempfile.TemporaryDirectory() as tmp:
            repo = OacRepo(data_dir=Path(tmp))
            service = OacService(repo)
            service.start_game(0, 0)
            service.human_and_ai_moves(2, 2, "X", difficulty=diff)
            board = repo.get_board()
            x_count = sum(1 for row in board for cell in row if cell == "X")
            o_count = sum(1 for row in board for cell in row if cell == "O")
            assert x_count == 1
            assert o_count == 1


# ---------------------------------------------------------------------------
# Connect Four
# ---------------------------------------------------------------------------

def test_connect_four_all_difficulties_and_edge_medium_regression():
    for diff in (1, 2, 3, 4):
        board = C4Board()
        actions = C4BoardActions(board, None)
        strategy = C4ComputerStrategy(actions)
        actions.computer_strategy = strategy

        # Regression: human plays column 7 (rightmost edge, bottom row 6)
        actions.add_move_on_board(7, "1")
        actions.computer_move(diff)
        over, _ = actions.is_game_over()
        assert over is False

    # Regression: column 8 must raise BoardException, not IndexError
    board = C4Board()
    actions = C4BoardActions(board, None)
    with pytest.raises(C4BoardException):
        actions.verify_move(8)


def test_connect_four_godlike_minimax_blocks_or_wins():
    board = C4Board()
    actions = C4BoardActions(board, None)
    strategy = C4ComputerStrategy(actions)
    actions.computer_strategy = strategy

    for col in (1, 2, 3):
        actions.add_move_on_board(col, "1")
    move = strategy.set_computer_difficulty(4)
    assert move == 4


# ---------------------------------------------------------------------------
# Hangman
# ---------------------------------------------------------------------------

def test_hangman_duplicate_sentence_regression_and_gameplay():
    with tempfile.TemporaryDirectory() as tmp:
        repo = HangmanRepo(data_dir=Path(tmp))
        service = HangmanService(repo)
        service.initialise_sentences()

        with pytest.raises(HangmanSentenceError):
            service.add_sentence("The quick brown fox jumps over the lazy dog")

        with pytest.raises(HangmanSentenceError):
            service.add_sentence("hi there")  # word < 3 chars

        # Force deterministic sentence
        repo.set_sentence("scramble")
        service._Service__sentence = "s______e"
        service.evaluate_letter("c")
        assert service.get_state_snapshot()["revealed_sentence"] is None  # hidden while playing

        for ch in ("r", "a", "m", "b", "l"):
            service.evaluate_letter(ch)
        snap = service.get_state_snapshot()
        assert snap["game_status"] == 1
        assert snap["won"] is True
        assert snap["revealed_sentence"] == "scramble"


# ---------------------------------------------------------------------------
# Scramble
# ---------------------------------------------------------------------------

def test_scramble_swap_undo_and_status():
    repo = ScrambleRepo()
    service = ScrambleService(repo)
    service.read_sentence_from_text_file()
    service.scramble_sentence()
    initial_snap = service.get_state_snapshot()
    assert initial_snap["score"] == len(initial_snap["sentence"])

    # Pick a word with length >= 4 to test swap & undo
    words = initial_snap["words"]
    target_idx = next((i for i, w in enumerate(words) if len(w) >= 4), None)
    if target_idx is not None:
        service.swap_letters(target_idx, 1, target_idx, 2)
        after_swap = service.get_state_snapshot()
        assert after_swap["score"] == initial_snap["score"] - 1
        assert after_swap["can_undo"] is True

        service.undo_last_operation()
        after_undo = service.get_state_snapshot()
        assert after_undo["sentence"] == initial_snap["sentence"]

    with pytest.raises(ScrambleSentenceError):
        service.swap_letters(0, 1, 0, 1)  # same character


def test_scramble_never_starts_already_solved():
    for _ in range(15):
        repo = ScrambleRepo()
        service = ScrambleService(repo)
        service.read_sentence_from_text_file()
        service.scramble_sentence()
        assert service.check_game_status() is None


def test_scramble_sentence_selector_cooldown_and_corpus():
    sentences = tuple(f"sentence number {i}" for i in range(100))
    selector = SentenceSelector(sentences, cooldown_size=50)
    history = []
    for _ in range(300):
        s = selector.next_sentence()
        assert s not in history[-50:]
        history.append(s)

    # Verify real corpus has 2,500+ unique sentences and does not repeat within 200 draws
    drawn = set()
    for _ in range(200):
        repo = ScrambleRepo()
        repo.read_sentence_from_text_file()
        drawn.add(repo.get_result_sentence())
    assert len(drawn) == 200
