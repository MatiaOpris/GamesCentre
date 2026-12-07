import os
from pathlib import Path
from typing import List


BASE_DIR = Path(__file__).resolve().parent.parent.parent
DEFAULT_DATA_DIR = BASE_DIR / "data"


class Settings:
    """Application configuration loaded from environment variables."""

    APP_NAME: str = "Games Centre API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    DATA_DIR: Path = Path(os.getenv("GAMES_DATA_DIR", str(DEFAULT_DATA_DIR)))

    # CORS: explicit origins only (never wildcard '*').
    # In development, allow common local Next.js dev ports (3000-3010).
    CORS_ORIGINS: List[str] = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            ",".join(
                [f"http://localhost:{p}" for p in range(3000, 3011)]
                + [f"http://127.0.0.1:{p}" for p in range(3000, 3011)]
            ),
        ).split(",")
        if origin.strip()
    ]

    # Session management
    SESSION_TTL_SECONDS: int = int(os.getenv("SESSION_TTL_SECONDS", "1800"))
    MAX_SESSIONS: int = int(os.getenv("MAX_SESSIONS", "1000"))

    # Security limits
    MAX_REQUEST_BODY_BYTES: int = int(os.getenv("MAX_REQUEST_BODY_BYTES", "65536"))
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "120"))
    RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
    CREATE_SESSION_RATE_LIMIT: int = int(os.getenv("CREATE_SESSION_RATE_LIMIT", "30"))
    ENFORCE_HTTPS_HEADERS: bool = os.getenv("ENFORCE_HTTPS_HEADERS", "false").lower() == "true"


settings = Settings()
