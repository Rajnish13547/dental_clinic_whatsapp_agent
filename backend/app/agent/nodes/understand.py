"""Classifies a typed message and extracts booking values."""

import logging
from collections.abc import Callable
from datetime import date, datetime, timedelta

from langchain_core.messages import HumanMessage

from app.agent.llm import AssistantModel, ModelError, Understanding
from app.agent.prompts import UNDERSTAND_PROMPT
from app.agent.state import AgentState
from app.agent.templates import OPENING_MESSAGE
from app.data.repository import ClinicData

logger = logging.getLogger(__name__)

CONTEXT_MESSAGES = 6

# What the unchanged opening message means. No model call is needed to know it.
OPENING_UNDERSTANDING = Understanding(
    intent="booking",
    asks_question=False,
    chosen_option="",
    name="",
    phone="",
    preferred_date="",
    preferred_time="",
    declines_details=False,
).model_dump() | {"opening": True}


def is_opening(state: AgentState) -> bool:
    """True for the unchanged opening message as the first thing said, with no campaign."""
    said = [m for m in state["messages"] if isinstance(m, HumanMessage)]
    return (
        not state.get("active_campaign_id")
        and len(said) == 1
        and said[0].content.strip() == OPENING_MESSAGE
    )


def coming_days(today: date) -> str:
    """The next seven days, so the model does not have to work out dates."""
    days = (today + timedelta(days=offset) for offset in range(1, 8))
    return ", ".join(f"{day.strftime('%A')} {day.isoformat()}" for day in days)


def make_understand(model: AssistantModel, data: ClinicData, now: Callable[[], datetime]):
    def understand(state: AgentState) -> dict:
        if is_opening(state):
            return {"understanding": dict(OPENING_UNDERSTANDING), "awaiting_reason": ""}
        campaign = data.campaign(state.get("active_campaign_id", ""))
        booking = state.get("booking")
        system = UNDERSTAND_PROMPT.format(
            today=now().strftime("%A, %Y-%m-%d"),
            coming_days=coming_days(now().date()),
            campaign_name_or_none=campaign["name"] if campaign else "none",
            stage=booking["stage"] if booking else "none",
            options=", ".join(o["label"] for o in campaign["options"]) if campaign else "none",
            asked_reason="yes" if state.get("awaiting_reason") else "no",
        )
        try:
            result = model.understand(system, state["messages"][-CONTEXT_MESSAGES:])
        except ModelError as error:
            logger.warning("understand failed: %s", error)
            return {"fallback": True, "understanding": None}
        found = result.model_dump()
        if found["intent"] == "decline_reason" and not state.get("awaiting_reason"):
            found["intent"] = "business_question"
        return {"understanding": found, "awaiting_reason": ""}

    return understand
