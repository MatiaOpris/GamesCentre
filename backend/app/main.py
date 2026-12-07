from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.security import SecurityMiddleware
from app.games.connect_four.router import router as connect_four_router
from app.games.game_of_life.router import router as game_of_life_router
from app.games.hangman.router import router as hangman_router
from app.games.order_and_chaos.router import router as order_and_chaos_router
from app.games.scramble.router import router as scramble_router
from app.games.ships_battlefield.router import router as ships_battlefield_router
from app.games.snake.router import router as snake_router
from app.shared.schemas import HealthResponse

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Modular Monolith backend for Games Centre — 7 classic games with isolated anonymous sessions.",
)

app.add_middleware(SecurityMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
)

app.include_router(snake_router)
app.include_router(game_of_life_router)
app.include_router(order_and_chaos_router)
app.include_router(connect_four_router)
app.include_router(hangman_router)
app.include_router(scramble_router)
app.include_router(ships_battlefield_router)


@app.get("/health", response_model=HealthResponse, tags=["System"])
def health_check():
    return HealthResponse(
        status="ok",
        games=[
            "snake",
            "game-of-life",
            "order-and-chaos",
            "connect-four",
            "hangman",
            "scramble",
            "ships-battlefield",
        ],
    )
