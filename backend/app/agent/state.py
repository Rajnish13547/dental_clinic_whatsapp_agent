"""Graph state. Session fields follow specs/001-whatsapp-dental-agent/data-model.md."""

from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

CampaignAnswer = Literal["interested", "not_interested"]
BookingStage = Literal["none", "collecting", "summarised", "declined"]


class BookingRequest(TypedDict):
    option: str
    name: str
    phone: str
    preferred_date: str
    preferred_time: str
    stage: BookingStage


def empty_booking(stage: BookingStage = "none") -> BookingRequest:
    return BookingRequest(
        option="", name="", phone="", preferred_date="", preferred_time="", stage=stage
    )


class AgentState(TypedDict, total=False):
    # Kept for the whole session
    messages: Annotated[list[AnyMessage], add_messages]
    active_campaign_id: str
    active_campaign_message_id: str
    campaign_responses: dict[str, CampaignAnswer]
    reason_asked: list[str]
    awaiting_reason: str  # campaign id, while the reason for declining is awaited
    booking: BookingRequest

    # Set again on every turn
    event: dict[str, Any]
    understanding: dict[str, Any] | None
    draft: str
    answer_campaign_id: str  # set when the draft was written in campaign mode
    followup: str  # booking prompt that follows an answer
    reply: str
    fallback: bool
