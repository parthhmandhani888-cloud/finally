"""Request dependencies."""

from typing import Annotated

from fastapi import Depends, Request

from app.state import AppState


def get_state(request: Request) -> AppState:
    """The AppState created in the lifespan."""
    return request.app.state.finally_state


State = Annotated[AppState, Depends(get_state)]
