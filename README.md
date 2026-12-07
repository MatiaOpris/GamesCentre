# Games Centre — Modular Monolith Web Gaming Platform

Games Centre is a full-stack web gaming platform built with **Next.js (App Router, TypeScript, Tailwind CSS)** on the frontend and a **Python FastAPI Modular Monolith** on the backend.

It preserves the original university Python game implementations and algorithms while exposing them through isolated anonymous game sessions, plus a brand-new **Ships Battlefield (Battleship)** module.

---

## Architecture

- **Frontend (`frontend/`)**: Next.js 16 App Router, React 19, TypeScript, Tailwind CSS. Renders game state and dispatches user actions via JSON REST calls. Contains **zero** game algorithms or database logic.
- **Backend (`backend/`)**: Single FastAPI + Uvicorn application structured as a Modular Monolith:
  - `app/core/`: configuration (`config.py`), anonymous session isolation (`session_manager.py`), security middleware (`security.py`), HTTP exceptions (`exceptions.py`).
  - `app/games/`: seven independent game modules (`snake`, `game_of_life`, `order_and_chaos`, `connect_four`, `hangman`, `scramble`, `ships_battlefield`). Games do not depend on one another.
  - `data/`: isolated per-game persistence files (`settings.properties`, `saved_board.txt`, `loaded_boards.txt`, `boards.txt`, `sentences.txt`, `input.txt`).

---

## Available Games

| Game | Route | Backend Prefix | Notes |
| --- | --- | --- | --- |
| Snake | `/games/snake` | `/api/games/snake` | Original 10×10 grid, 25 apples, tail tracking |
| Game of Life | `/games/game-of-life` | `/api/games/game-of-life` | Original 8×8 Conway rules, save/load |
| Order & Chaos | `/games/order-and-chaos` | `/api/games/order-and-chaos` | Original 6×6 board, 4-in-a-row AI blocker, save/load |
| Connect Four | `/games/connect-four` | `/api/games/connect-four` | Easy, Medium, Hard, Godlike (Minimax + Alpha-Beta) |
| Hangman | `/games/hangman` | `/api/games/hangman` | Sentence masking, `'hangman'` 7-mistake limit, hidden answer |
| Scramble | `/games/scramble` | `/api/games/scramble` | Interior letter scrambling, swap, undo, score |
| Ships Battlefield | `/games/ships-battlefield` | `/api/games/ships-battlefield` | New 10×10 Battleship with My Fleet & Enemy Waters |

---

## Preservation of Original Algorithms

All six existing games were ported by preserving their original classes, methods, data structures, and algorithms. Only minimal, surgical fixes were applied for genuine bugs, configurable data paths, and session isolation:

1. **Snake (`backend/app/games/snake/`)**:
   - **Unchanged**: `place_apples`, `place_snake`, `get_last_position`, `change_direction`, `check_game_status`, `Repository`.
   - **Minimal fix**: `move_distance` now checks board bounds (`0 <= next_x < board_size and 0 <= next_y < board_size`) before indexing `board[next_x][next_y]` so hitting a wall ends the game instead of wrapping around or raising `IndexError`.
2. **Game of Life (`backend/app/games/game_of_life/`)**:
   - **Unchanged**: `place_blinker`, `save_filename`, `load_filename`, neighbor counting and Conway rules.
   - **Minimal fix**: `tick_generations` now copies `back_up_board` back to `board` at the end of each generation in the outer loop so multi-generation ticks advance properly.
3. **Order and Chaos (`backend/app/games/order_and_chaos/`)**:
   - **Unchanged**: `start_game`, `save_game`, `load_board`, `human_and_ai_moves`, `check_and_block_four` structure.
   - **Minimal fix**: Guarded `human_and_ai_moves` when the board is full, fixed diagonal `first_i`/`first_j` offsets in `check_and_block_four`, and added `check_game_status` for 5-in-a-row / full-board detection.
4. **Connect Four (`backend/app/games/connect_four/`)**:
   - **Unchanged**: `Board`, `add_move_on_board`, `check_winner`, `is_game_over`, `easy_difficulty_move`, `hard_difficulty_move`, `block_player_win`, `try_to_win`, `godlike_difficulty_move`, `evaluate_window`.
   - **Minimal fix**: Fixed `verify_move` upper bound (`move > 7`), added `range(...)` + bounds checks in `medium_difficulty_move`, and updated `minimax`, `get_next_open_row`, and `score_position` to evaluate the simulated 1-indexed `board` parameter rather than `self._board`.
5. **Hangman (`backend/app/games/hangman/`)**:
   - **Unchanged**: `choose_sentence`, `evaluate_letter`, `check_game_status`.
   - **Minimal fix**: Fixed duplicate check in `add_sentence` (`s == resulted_s` instead of comparing string `s` to list `words`) and preserved `sentences.txt` on startup.
6. **Scramble (`backend/app/games/scramble/`)**:
   - **Unchanged**: `read_sentence_from_text_file`, `scramble_sentence`, `swap_letters`, `undo_last_operation`, `check_game_status`.
   - **Minimal adaptation**: Added `input.txt` path configuration and same-character swap guard in `swap_letters`.

---

## Session Management & Security

- **Anonymous Sessions**: Each `POST /api/games/<game>/` creates an isolated `GameSession` with a `secrets.token_urlsafe(32)` ID and its own `threading.RLock()`.
- **Limitations of In-Memory Sessions**: Active game sessions are stored in-memory (`SessionManager`). Restarting the backend or running multiple non-sticky worker processes will clear or split active sessions.
- **Security Controls**:
  - **XSS**: React escaping, no `dangerouslySetInnerHTML`, strict `Content-Security-Policy` in `frontend/next.config.ts`.
  - **CSRF**: JSON-only API, explicit `CORS_ORIGINS` (no `*`), `Origin` header validation on state-changing requests (`POST`, `PATCH`, `PUT`, `DELETE`), no cookies/auth tokens.
  - **Abuse & Information Hiding**: Sliding-window rate limiting (`RATE_LIMIT_REQUESTS`), request body size limit (`MAX_REQUEST_BODY_BYTES`), session TTL (`SESSION_TTL_SECONDS`) & cap (`MAX_SESSIONS`), hidden Battleship enemy ships, hidden Hangman sentences until game over.

---

## Running Locally

### 1. Backend (FastAPI)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Swagger / OpenAPI docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (Next.js)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

---

## Testing

- **Backend (`pytest`)**: `cd backend && pytest -v`
- **Frontend (`vitest` + `eslint` + `next build`)**: `cd frontend && npm test && npm run lint && npm run build`
- **Security**: `bandit -r backend/app -ll` and `cd frontend && npm audit --omit=dev`

---

## Deployment

- **Backend**: Deploy `backend/` to Render, Railway, or any Python ASGI host with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Set `ENVIRONMENT=production`, `ENFORCE_HTTPS_HEADERS=true`, and `CORS_ORIGINS=https://your-frontend-domain.com` (run with 1 worker process while using in-memory sessions).
- **Frontend**: Deploy `frontend/` to Vercel with `NEXT_PUBLIC_API_BASE_URL=https://your-backend-domain.com`.
