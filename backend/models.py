from pydantic import BaseModel, Field, model_validator
from datetime import datetime
from typing import Literal, Optional


class ChatMessage(BaseModel):
    username: str
    message: str
    timestamp: datetime


class User(BaseModel):
    username: str
    online: bool = True
    last_seen: datetime | None = None


class TypingStatus(BaseModel):
    username: str
    typing: bool


class WSMessage(BaseModel):
    """
    Validation schema for all incoming client-to-server WebSocket events.
    Enforces strict fields and sanitization rules.
    """
    type: Literal["message", "typing", "stop_typing", "request_history"]
    channel: str = Field("general", max_length=50)
    message: Optional[str] = Field(None, max_length=2000)

    @model_validator(mode="after")
    def validate_payload(self) -> "WSMessage":
        if self.type == "message":
            if not self.message or not self.message.strip():
                raise ValueError("Message body cannot be empty or whitespace.")
            # Strip whitespace
            self.message = self.message.strip()
        return self
