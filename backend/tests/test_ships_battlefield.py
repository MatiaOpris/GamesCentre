import pytest

from app.games.ships_battlefield.engine import (
    BOARD_SIZE,
    FLEET_CONFIG,
    BattleshipError,
    ShipsBattlefieldGame,
)


def test_ship_placement_validation():
    game = ShipsBattlefieldGame()
    assert game.phase == "placement"

    # Out of bounds horizontal
    with pytest.raises(BattleshipError):
        game.place_player_ship("carrier", 0, 7, "H")

    # Out of bounds vertical
    with pytest.raises(BattleshipError):
        game.place_player_ship("battleship", 8, 0, "V")

    # Valid placement
    game.place_player_ship("carrier", 0, 0, "H")

    # Overlapping placement
    with pytest.raises(BattleshipError):
        game.place_player_ship("battleship", 0, 2, "V")

    # Duplicate ship placement
    with pytest.raises(BattleshipError):
        game.place_player_ship("carrier", 5, 0, "H")

    # Cannot attack before all ships are placed
    with pytest.raises(BattleshipError):
        game.attack_enemy(0, 0)

    # Clear placement after placing a ship, then randomize
    game.clear_player_placement()
    assert len(game.player_board.ships) == 0
    assert game.phase == "placement"
    game.place_player_ship("destroyer", 2, 2, "V")
    assert len(game.player_board.ships) == 1
    game.randomize_player_fleet()
    assert game.phase == "battle"
    assert len(game.player_board.ships) == 5


def test_random_placement_and_hidden_enemy_info():
    game = ShipsBattlefieldGame()
    game.randomize_player_fleet()
    assert game.phase == "battle"

    snap = game.get_state_snapshot()
    # Enemy waters must be 100% 'unknown' before any attacks — no leaked ship positions!
    for row in snap["enemy_waters"]:
        assert all(cell == "unknown" for cell in row)

    # My fleet must show all 17 ship cells
    ship_cells = sum(1 for row in snap["my_fleet"] for cell in row if cell == "ship")
    assert ship_cells == sum(FLEET_CONFIG.values())


def test_attack_hit_miss_sunk_and_victory():
    game = ShipsBattlefieldGame()
    game.randomize_player_fleet()

    # Attack every enemy cell until victory (or defeat)
    attacked = set()
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            if game.phase == "finished":
                break
            outcome, _ = game.attack_enemy(r, c)
            assert outcome in ("hit", "miss")
            attacked.add((r, c))
        if game.phase == "finished":
            break

    assert game.phase == "finished"
    assert game.winner in ("human", "computer")

    # Cannot attack after game over
    with pytest.raises(BattleshipError):
        game.attack_enemy(0, 0)


def test_repeated_attack_rejected():
    game = ShipsBattlefieldGame()
    game.randomize_player_fleet()
    game.attack_enemy(0, 0)
    if game.phase == "battle":
        with pytest.raises(BattleshipError):
            game.attack_enemy(0, 0)


def test_all_difficulties_play_to_completion():
    for diff in (1, 2, 3, 4):
        game = ShipsBattlefieldGame(difficulty=diff)
        assert game.difficulty == diff
        game.randomize_player_fleet()
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if game.phase == "finished":
                    break
                game.attack_enemy(r, c)
            if game.phase == "finished":
                break
        assert game.phase == "finished"
        assert game.winner in ("human", "computer")
