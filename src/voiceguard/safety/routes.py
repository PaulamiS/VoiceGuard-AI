
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from voiceguard.database import get_db
from voiceguard.db_models import Conversation
from voiceguard.safety.safety_engine import analyze_message


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/safety",
    tags=["Safety Analysis"],
)


class AnalyzeRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=10000,
    )

    role: str = Field(
        default="user",
        pattern="^(user|assistant|system|tool)$",
    )


@router.post("/analyze")
def analyze(request: AnalyzeRequest):
    """Analyze a message for safety risks."""
    return analyze_message(
        text=request.text,
        role=request.role,
    )


@router.get("/dashboard-alerts")
def get_dashboard_alerts(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Analyze recent stored messages and return safe alert summaries."""

    try:
        conversations = (
            db.query(Conversation)
            .order_by(Conversation.created_at.desc())
            .limit(limit)
            .all()
        )

        alerts = []
        messages_scanned = 0

        for conversation in conversations:
            for message in conversation.messages:
                messages_scanned += 1

                result = analyze_message(
                    text=message.content,
                    role=message.role,
                )

                if result["flagged"]:
                    alerts.append({
                        "call_id": conversation.call_id,
                        "message_index": message.order_index,
                        "role": result["role"],
                        "risk_score": result["risk_score"],
                        "risk_level": result["risk_level"],
                        "finding_count": result["finding_count"],
                        "context_requires_review": (
                            result["context_requires_review"]
                        ),
                    })

        return {
            "conversations_scanned": len(conversations),
            "messages_scanned": messages_scanned,
            "total_alerts": len(alerts),
            "alerts": alerts,
        }

    except SQLAlchemyError:
        logger.exception("Database error while loading safety alerts")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to load safety alerts",
        )
