"""Chat API: send a message to the AI assistant and load conversation history."""

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app import db
from app.llm.client import LLMError
from app.llm.service import handle_chat

router = APIRouter(prefix="/api")


class ChatRequest(BaseModel):
    """Body for POST /api/chat."""

    message: str


@router.get("/chat")
async def get_chat(request: Request) -> list[dict]:
    """Last 50 chat messages, oldest first."""
    return db.get_chat_messages(request.app.state.finally_state.db, limit=50)


@router.post("/chat")
async def post_chat(body: ChatRequest, request: Request) -> dict:
    """Send a message; returns the assistant reply and per-action results. LLM failure -> 502."""
    try:
        return await handle_chat(request.app.state.finally_state, body.message)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e)) from e
