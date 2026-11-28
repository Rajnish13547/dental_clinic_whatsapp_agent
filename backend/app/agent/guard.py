"""Checks every model reply before it reaches the patient."""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from app.agent.state import AgentState
from app.agent.templates import PRICE_LABEL, TEMPLATES
from app.agent.tools import find_figures
from app.data.repository import ClinicData

logger = logging.getLogger(__name__)


def guard_reply(reply: str, data: ClinicData, campaign: dict[str, Any] | None = None) -> str:
    figures = find_figures(reply, data, campaign)
    if figures.disallowed:
        logger.warning("reply replaced: %d disallowed figure(s)", len(figures.disallowed))
        return TEMPLATES["not_sure"]
    if figures.quotes_price and PRICE_LABEL.strip("_").lower() not in reply.lower():
        return f"{reply}\n{PRICE_LABEL}"
    return reply


def make_guard(data: ClinicData):
    def guard(state: AgentState) -> dict:
        failed = bool(state.get("fallback")) or not state.get("draft")
        if failed:
            body = TEMPLATES["fallback"]
        else:
            campaign = data.campaign(state.get("answer_campaign_id", ""))
            body = guard_reply(state["draft"], data, campaign)
        reply = "\n\n".join(part for part in (body, state.get("followup", "")) if part)
        return {"reply": reply, "fallback": failed, "messages": [AIMessage(reply)]}

    return guard
