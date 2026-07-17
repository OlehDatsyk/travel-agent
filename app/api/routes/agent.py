"""Agent chat endpoint - the primary interface to the travel agent."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_agent_service
from app.api.schemas import ChatRequest, ChatResponse, ToolInvocationResponse
from app.application.agent_service import AgentService
from app.domain.exceptions import AgentExecutionError, ConfigurationError, TravelAgentError
from app.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/agent", tags=["agent"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    summary="Send a message to the travel agent",
    responses={
        400: {"description": "Invalid request"},
        503: {"description": "Agent misconfigured (e.g. missing OpenAI API key)"},
    },
)
async def chat(
    payload: ChatRequest,
    agent_service: AgentService = Depends(get_agent_service),
) -> ChatResponse:
    """Send a message to the travel agent and receive a reply.

    Pass the ``session_id`` returned from a previous call to continue the
    same conversation with full memory of prior turns. Omit it to start a
    new conversation.
    """
    try:
        result = await agent_service.handle_user_message(payload.session_id, payload.message)
    except ConfigurationError as exc:
        logger.error("Agent misconfigured: %s", exc)
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except AgentExecutionError as exc:
        logger.error("Agent execution failed: %s", exc)
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    except TravelAgentError as exc:
        logger.error("Travel agent error: %s", exc)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return ChatResponse(
        session_id=result.session_id,
        reply=result.reply,
        tool_calls=[
            ToolInvocationResponse(
                tool_name=inv.tool_name, arguments=inv.arguments, result=inv.result
            )
            for inv in result.tool_invocations
        ],
    )
