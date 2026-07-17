"""Conversation session management endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_memory_service
from app.api.schemas import MessageOut, SessionDetail, SessionSummary
from app.application.memory_service import MemoryService
from app.domain.exceptions import SessionNotFoundError

router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@router.get("", response_model=list[SessionSummary], summary="List active sessions")
async def list_sessions(
    memory_service: MemoryService = Depends(get_memory_service),
) -> list[SessionSummary]:
    sessions = await memory_service.list_sessions()
    return [
        SessionSummary(
            session_id=s.session_id,
            created_at=s.created_at,
            last_active_at=s.last_active_at,
            message_count=len(s.messages),
        )
        for s in sessions
    ]


@router.get("/{session_id}", response_model=SessionDetail, summary="Get a session's transcript")
async def get_session(
    session_id: str,
    memory_service: MemoryService = Depends(get_memory_service),
) -> SessionDetail:
    try:
        session = await memory_service.get_session(session_id)
    except SessionNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    return SessionDetail(
        session_id=session.session_id,
        created_at=session.created_at,
        last_active_at=session.last_active_at,
        message_count=len(session.messages),
        messages=[
            MessageOut(role=m.role.value, content=m.content, created_at=m.created_at)
            for m in session.messages
        ],
    )


@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a session and its memory",
    response_model=None,
)
async def delete_session(
    session_id: str,
    memory_service: MemoryService = Depends(get_memory_service),
) -> None:
    await memory_service.delete_session(session_id)
