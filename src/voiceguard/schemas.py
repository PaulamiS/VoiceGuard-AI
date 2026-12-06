
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class Message(BaseModel):
    role: Literal["user", "assistant"]

    content: str = Field(
        min_length=1,
        max_length=10000
    )

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Message content cannot be blank")

        return value


class ConversationCreate(BaseModel):
    call_id: str = Field(
        min_length=1,
        max_length=100
    )

    messages: list[Message] = Field(
        min_length=1,
        max_length=1000
    )

    @field_validator("call_id")
    @classmethod
    def call_id_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("call_id cannot be blank")

        return value

class ConversationCreated(BaseModel):
    status: Literal["created"]
    call_id: str
    message_count: int


class MessageResponse(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ConversationResponse(BaseModel):
    call_id: str
    created_at: str
    messages: list[MessageResponse]
