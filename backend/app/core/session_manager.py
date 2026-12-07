import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from app.core.config import settings
from app.core.exceptions import (
    SessionGameMismatchError,
    SessionNotFoundError,
    TooManySessionsError,
)


@dataclass
class GameSession:
    """
    Isolated anonymous game session.

    NOTE: Sessions are stored in-memory; active games are lost when the backend
    restarts or across multiple non-sticky worker processes.
    """

    session_id: str
    game_type: str
    state: Any
    lock: threading.RLock = field(default_factory=threading.RLock)
    created_at: float = field(default_factory=time.time)
    last_accessed_at: float = field(default_factory=time.time)

    def touch(self) -> None:
        self.last_accessed_at = time.time()


class SessionManager:
    """Thread-safe in-memory manager for anonymous game sessions."""

    def __init__(
        self,
        ttl_seconds: Optional[int] = None,
        max_sessions: Optional[int] = None,
    ) -> None:
        self._sessions: Dict[str, GameSession] = {}
        self._registry_lock = threading.Lock()
        self.ttl_seconds = ttl_seconds if ttl_seconds is not None else settings.SESSION_TTL_SECONDS
        self.max_sessions = max_sessions if max_sessions is not None else settings.MAX_SESSIONS

    def _cleanup_expired_locked(self, now: float) -> int:
        expired_ids = [
            sid
            for sid, session in self._sessions.items()
            if (now - session.last_accessed_at) > self.ttl_seconds
        ]
        for sid in expired_ids:
            del self._sessions[sid]
        return len(expired_ids)

    def cleanup_expired(self) -> int:
        now = time.time()
        with self._registry_lock:
            return self._cleanup_expired_locked(now)

    def create_session(self, game_type: str, state: Any) -> GameSession:
        now = time.time()
        session_id = secrets.token_urlsafe(32)
        session = GameSession(
            session_id=session_id,
            game_type=game_type,
            state=state,
            created_at=now,
            last_accessed_at=now,
        )
        with self._registry_lock:
            self._cleanup_expired_locked(now)
            if len(self._sessions) >= self.max_sessions:
                raise TooManySessionsError()
            self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str, expected_game_type: str) -> GameSession:
        if not session_id or len(session_id) > 128:
            raise SessionNotFoundError()
        now = time.time()
        with self._registry_lock:
            session = self._sessions.get(session_id)
            if session is None:
                raise SessionNotFoundError()
            if (now - session.last_accessed_at) > self.ttl_seconds:
                del self._sessions[session_id]
                raise SessionNotFoundError("Game session has expired")
            if session.game_type != expected_game_type:
                raise SessionGameMismatchError()
            session.touch()
            return session

    def delete_session(self, session_id: str, expected_game_type: str) -> None:
        with self._registry_lock:
            session = self._sessions.get(session_id)
            if session is None:
                raise SessionNotFoundError()
            if session.game_type != expected_game_type:
                raise SessionGameMismatchError()
            del self._sessions[session_id]

    def active_count(self) -> int:
        with self._registry_lock:
            self._cleanup_expired_locked(time.time())
            return len(self._sessions)

    def clear_all(self) -> None:
        with self._registry_lock:
            self._sessions.clear()


session_manager = SessionManager()
