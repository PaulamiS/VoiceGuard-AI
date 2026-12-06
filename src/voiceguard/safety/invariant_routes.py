
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from voiceguard.safety.invariant_engine import verify_invariants
from voiceguard.safety.audit_logger import write_audit_record
from voiceguard.safety.audit_logger import write_audit_record


router = APIRouter(
    prefix="/safety",
    tags=["Invariant Verification"],
)


class InvariantVerifyRequest(BaseModel):
    assistant_response: str = Field(
        ...,
        min_length=1,
        max_length=10000,
    )

    action: dict[str, Any] | None = None

    user_authorized: bool = False


@router.post("/verify")
def verify(request: InvariantVerifyRequest):
    """Verify safety invariants for an assistant response and action."""

    result = verify_invariants(
        assistant_response=request.assistant_response,
        action=request.action,
        user_authorized=request.user_authorized,
    )

    write_audit_record(
        result,
        event_type="single_message",
    )

    return result
