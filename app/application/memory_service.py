"""Conversation memory service.

Provides simple, process-local session storage so the agent can maintain
"Memory" across turns of a conversation. Sessions map a ``session_id`` to
the last OpenAI ``response_id`` (leveraging the Responses API's server-side
state) plus a local transcript used for display/audit purposes.

This is intentionally in-memory (a dict guarded by an asyncio lock) to keep
the project dependency-free and easy to run locally. For a multi-process
production deployment, swap this for a Redis-backed implementation behind
the same interface.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

from app.domain.entities import ConversationSession, MessageRole
from app.domain.exceptions import SessionNotFoundError
from app.logging_config import get_logger

logger = get_logger(__name__)


class MemoryService:
    """Thread-safe (asyncio) in-memory store of conversation sessions."""

    def __init__(self, ttl_minutes: int = 120) -> None:
        self._sessions: dict[str, ConversationSession] = {}
        self._lock = asyncio.Lock()
        self._ttl = timedelta(minutes=ttl_minutes)

    async def create_session(self) -> ConversationSession:
        session = ConversationSession(session_id=str(uuid.uuid4()))
        async with self._lock:
            self._sessions[session.session_id] = session
        logger.info("Created new session %s", session.session_id)
        return session

    async def get_session(self, session_id: str) -> ConversationSession:
        async with self._lock:
            self._purge_expired_locked()
            session = self._sessions.get(session_id)
        if session is None:
            raise SessionNotFoundError(session_id)
        return session

    async def get_or_create(self, session_id: str | None) -> ConversationSession:
        if session_id is None:
            return await self.create_session()
        try:
            return await self.get_session(session_id)
        except SessionNotFoundError:
            logger.info("Session %s not found; creating a new one.", session_id)
            return await self.create_session()

    async def record_turn(
        self,
        session_id: str,
        *,
        user_message: str,
        assistant_reply: str,
        response_id: str,
    ) -> None:
        async with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                raise SessionNotFoundError(session_id)
            session.add_message(MessageRole.USER, user_message)
            session.add_message(MessageRole.ASSISTANT, assistant_reply)
            session.last_response_id = response_id

    async def delete_session(self, session_id: str) -> None:
        async with self._lock:
            self._sessions.pop(session_id, None)
        logger.info("Deleted session %s", session_id)

    async def list_sessions(self) -> list[ConversationSession]:
        async with self._lock:
            self._purge_expired_locked()
            return list(self._sessions.values())

    def _purge_expired_locked(self) -> None:
        """Remove expired sessions. Caller must hold ``self._lock``."""
        now = datetime.now(UTC)
        expired = [
            sid for sid, session in self._sessions.items() if now - session.last_active_at > self._ttl
        ]
        for sid in expired:
            logger.debug("Purging expired session %s", sid)
            del self._sessions[sid]
