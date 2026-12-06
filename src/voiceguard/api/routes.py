
import logging

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from voiceguard.database import get_db
from voiceguard.db_models import Conversation, ConversationMessage
from voiceguard.schemas import (
    ConversationCreate,
    ConversationCreated,
    ConversationResponse,
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "VoiceGuard AI"
    }


@router.post(
    "/conversations",
    response_model=ConversationCreated,
    status_code=status.HTTP_201_CREATED
)
def ingest_conversation(
    conversation_data: ConversationCreate,
    db: Session = Depends(get_db)
):
    existing_conversation = (
        db.query(Conversation)
        .filter(
            Conversation.call_id == conversation_data.call_id
        )
        .first()
    )

    if existing_conversation:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Conversation with this call_id already exists"
        )

    conversation = Conversation(
        call_id=conversation_data.call_id
    )

    for index, message in enumerate(
        conversation_data.messages
    ):
        conversation.messages.append(
            ConversationMessage(
                role=message.role,
                content=message.content,
                order_index=index
            )
        )

    try:
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Conversation with this call_id already exists"
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while saving conversation")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save conversation"
        )

    return ConversationCreated(
        status="created",
        call_id=conversation.call_id,
        message_count=len(conversation.messages)
    )


@router.get(
    "/conversations/{call_id}",
    response_model=ConversationResponse
)
def get_conversation(
    call_id: str,
    db: Session = Depends(get_db)
):
    try:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.call_id == call_id.strip())
            .first()
        )

    except SQLAlchemyError:
        logger.exception("Database error while retrieving conversation")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve conversation"
        )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return ConversationResponse(
        call_id=conversation.call_id,
        created_at=conversation.created_at.isoformat(),
        messages=[
            {
                "role": message.role,
                "content": message.content
            }
            for message in conversation.messages
        ]
    )



@router.get("/conversations")
def list_conversations(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        conversations = (
            db.query(Conversation)
            .order_by(Conversation.created_at.desc())
            .limit(limit)
            .all()
        )

        results = []

        for conversation in conversations:
            results.append({
                "call_id": conversation.call_id,
                "created_at": conversation.created_at.isoformat(),
                "message_count": len(conversation.messages)
            })

        return {
            "total": len(results),
            "conversations": results
        }

    except SQLAlchemyError:
        logger.exception("Database error while listing conversations")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to list conversations"
        )
