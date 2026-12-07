import time
import pytest
from fastapi.testclient import TestClient

from app.core.security import api_rate_limiter
from app.core.session_manager import session_manager
from app.main import app


@pytest.fixture(autouse=True)
def clean_state():
    session_manager.clear_all()
    api_rate_limiter.reset()
    yield
    session_manager.clear_all()
    api_rate_limiter.reset()


client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert len(data["games"]) == 7


def test_all_seven_games_lifecycle():
    # 1. Snake
    r = client.post("/api/games/snake/")
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.get(f"/api/games/snake/{sid}").status_code == 200
    assert client.post(f"/api/games/snake/{sid}/direction", json={"direction": "right"}).status_code == 200
    assert client.post(f"/api/games/snake/{sid}/move", json={"distance": 1}).status_code == 200
    assert client.post(f"/api/games/snake/{sid}/restart").status_code == 200
    assert client.delete(f"/api/games/snake/{sid}").status_code == 200

    # 2. Game of Life
    r = client.post("/api/games/game-of-life/")
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.post(f"/api/games/game-of-life/{sid}/place", json={"x": 3, "y": 3}).status_code == 200
    assert client.post(f"/api/games/game-of-life/{sid}/tick", json={"generations": 2}).status_code == 200
    assert client.post(f"/api/games/game-of-life/{sid}/restart").status_code == 200
    assert client.delete(f"/api/games/game-of-life/{sid}").status_code == 200

    # 3. Order and Chaos
    r = client.post("/api/games/order-and-chaos/")
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.post(f"/api/games/order-and-chaos/{sid}/move", json={"x": 0, "y": 0, "char": "X"}).status_code == 200
    assert client.post(f"/api/games/order-and-chaos/{sid}/restart").status_code == 200
    assert client.delete(f"/api/games/order-and-chaos/{sid}").status_code == 200

    # 4. Connect Four
    r = client.post("/api/games/connect-four/", json={"difficulty": 4})
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.post(f"/api/games/connect-four/{sid}/move", json={"column": 4}).status_code == 200
    assert client.post(f"/api/games/connect-four/{sid}/restart", json={"difficulty": 2}).status_code == 200
    assert client.delete(f"/api/games/connect-four/{sid}").status_code == 200

    # 5. Hangman
    r = client.post("/api/games/hangman/")
    assert r.status_code == 201
    data = r.json()
    assert data["revealed_sentence"] is None  # hidden while playing
    sid = data["session_id"]
    assert client.post(f"/api/games/hangman/{sid}/guess", json={"letter": "e"}).status_code == 200
    assert client.delete(f"/api/games/hangman/{sid}").status_code == 200

    # 6. Scramble
    r = client.post("/api/games/scramble/")
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.get(f"/api/games/scramble/{sid}").status_code == 200
    assert client.post(f"/api/games/scramble/{sid}/restart").status_code == 200
    assert client.delete(f"/api/games/scramble/{sid}").status_code == 200

    # 7. Ships Battlefield
    r = client.post("/api/games/ships-battlefield/")
    assert r.status_code == 201
    sid = r.json()["session_id"]
    assert client.post(f"/api/games/ships-battlefield/{sid}/randomize").status_code == 200
    atk = client.post(f"/api/games/ships-battlefield/{sid}/attack", json={"row": 0, "col": 0})
    assert atk.status_code == 200
    assert client.delete(f"/api/games/ships-battlefield/{sid}").status_code == 200


def test_session_isolation_and_mismatch():
    s1 = client.post("/api/games/connect-four/", json={"difficulty": 1}).json()["session_id"]
    s2 = client.post("/api/games/connect-four/", json={"difficulty": 1}).json()["session_id"]
    assert s1 != s2

    # Player 1 moves in column 1; Player 2's board must remain empty
    client.post(f"/api/games/connect-four/{s1}/move", json={"column": 1})
    b2 = client.get(f"/api/games/connect-four/{s2}").json()["board"]
    assert all(cell == "0" for row in b2 for cell in row)

    # Session/game mismatch must return 400
    mismatch = client.get(f"/api/games/snake/{s1}")
    assert mismatch.status_code == 400

    # Invalid session ID must return 404
    assert client.get("/api/games/snake/nonexistent-id").status_code == 404


def test_session_expiration():
    orig_ttl = session_manager.ttl_seconds
    try:
        session_manager.ttl_seconds = 0
        s1 = client.post("/api/games/snake/").json()["session_id"]
        time.sleep(0.02)
        res = client.get(f"/api/games/snake/{s1}")
        assert res.status_code == 404
    finally:
        session_manager.ttl_seconds = orig_ttl


def test_security_headers_origin_and_rate_limit():
    res = client.get("/health")
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("cache-control") == "no-store"

    # Preflight OPTIONS from local dev port (e.g. Next.js fallback port 3006) must succeed
    preflight = client.options(
        "/api/games/snake/",
        headers={
            "Origin": "http://localhost:3006",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert preflight.status_code == 200

    # Disallowed Origin on POST must return 403
    bad_origin = client.post("/api/games/snake/", headers={"Origin": "https://evil.example.com"})
    assert bad_origin.status_code == 403

    # Rate limit triggers 429 after max_requests
    orig_max = api_rate_limiter.max_requests
    try:
        api_rate_limiter.reset()
        api_rate_limiter.max_requests = 3
        for _ in range(3):
            assert client.get("/api/games/order-and-chaos/saved-boards").status_code == 200
        limited = client.get("/api/games/order-and-chaos/saved-boards")
        assert limited.status_code == 429
    finally:
        api_rate_limiter.max_requests = orig_max
        api_rate_limiter.reset()
