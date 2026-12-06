
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from voiceguard.safety.conversation_invariant_engine import (
    verify_conversation,
)
from voiceguard.safety.audit_logger import write_audit_record


router = APIRouter(
    prefix="/safety",
    tags=["Conversation Invariant Verification"],
)


class ConversationMessage(BaseModel):
    role: str = Field(
        ...,
        pattern="^(user|assistant|system|tool)$",
    )
    content: str = Field(
        ...,
        min_length=1,
        max_length=10000,
    )


class ConversationVerifyRequest(BaseModel):
    messages: list[ConversationMessage] = Field(
        ...,
        min_length=1,
        max_length=500,
    )
    actions: list[dict[str, Any]] = Field(
        default_factory=list,
        max_length=100,
    )


@router.post("/verify-conversation")
def verify_conversation_route(
    request: ConversationVerifyRequest,
):
    """Verify safety invariants across a complete conversation."""

    messages = [
        message.model_dump()
        for message in request.messages
    ]

    result = verify_conversation(
        messages=messages,
        actions=request.actions,
    )

    write_audit_record(
        result,
        event_type="conversation",
    )

    return result
