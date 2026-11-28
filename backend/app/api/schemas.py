"""Request and response models. They follow specs/api-spec.md."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator
from pydantic_core import PydanticCustomError

MAX_TEXT_LENGTH = 1000

ButtonAction = Literal["interested", "not_interested"]


class Button(BaseModel):
    action: ButtonAction
    label: str


BUTTON_LABELS: dict[str, str] = {
    "interested": "I'm Interested",
    "not_interested": "Not Interested",
}
BUTTONS = [Button(action=action, label=label) for action, label in BUTTON_LABELS.items()]


class CampaignRef(BaseModel):
    id: str
    campaign_message_id: str
    buttons: list[Button] = Field(min_length=2, max_length=2)


class ChatMessage(BaseModel):
    id: str
    sender: Literal["clinic", "patient"]
    type: Literal["text", "campaign"]
    text: str
    campaign: CampaignRef | None = None
    created_at: datetime


class SessionFields(BaseModel):
    session_id: UUID
    expects_history: bool


class ButtonTap(BaseModel):
    campaign_id: str
    campaign_message_id: str
    action: ButtonAction


class ChatRequest(SessionFields):
    type: Literal["text", "button"]
    text: str | None = None
    button: ButtonTap | None = None

    @model_validator(mode="after")
    def check_content(self) -> "ChatRequest":
        if self.type == "button":
            if self.button is None:
                raise ValueError("button is required for a button tap")
            return self
        text = (self.text or "").strip()
        if not text:
            raise ValueError("text is required for a text message")
        if len(text) > MAX_TEXT_LENGTH:
            raise PydanticCustomError(
                "message_too_long", "Messages can be at most 1,000 characters."
            )
        self.text = text
        return self


class ChatResponse(BaseModel):
    session_reset: bool
    active_campaign_id: str | None
    replies: list[ChatMessage]
    fallback: bool


class CampaignSummary(BaseModel):
    id: str
    name: str
    message: str
    buttons: list[Button] = Field(min_length=2, max_length=2)


class CampaignList(BaseModel):
    campaigns: list[CampaignSummary]


class SendCampaignResponse(BaseModel):
    session_reset: bool
    active_campaign_id: str
    message: ChatMessage


class HealthResponse(BaseModel):
    status: Literal["ok"]
    model_configured: bool
