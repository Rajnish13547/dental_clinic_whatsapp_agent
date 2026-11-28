"""Grounded free-form answers, in business mode or campaign mode."""

import json
import logging
from collections.abc import Callable
from datetime import date, datetime

from app.agent.llm import AssistantModel, ModelError
from app.agent.prompts import (
    ANSWER_PROMPT,
    BUSINESS_MODE_RULES,
    CAMPAIGN_MODE_RULES,
    DECLINED_CAMPAIGN_MODE_RULES,
)
from app.agent.sessions import recent
from app.agent.state import AgentState
from app.agent.tools import lookup_campaign
from app.data.repository import ClinicData

logger = logging.getLogger(__name__)


def clinic_context(data: ClinicData, today: date, declined: set[str]) -> str:
    context = {key: value for key, value in data.clinic.items() if key != "source"}
    context["current_offers"] = [
        c["name"]
        for c in data.campaigns
        if c["id"] not in declined and date.fromisoformat(c["valid_until"]) >= today
    ]
    return json.dumps(context, ensure_ascii=False)


def make_answer(model: AssistantModel, data: ClinicData, now: Callable[[], datetime]):
    def answer(state: AgentState) -> dict:
        today = now().date()
        responses = state.get("campaign_responses", {})
        declined = {cid for cid, action in responses.items() if action == "not_interested"}
        campaign = data.campaign(state.get("active_campaign_id", ""))
        intent = state["understanding"]["intent"]

        # A declined campaign comes back only when the patient asks about it.
        campaign_mode = campaign is not None and (
            intent == "campaign_question" or (intent == "booking" and campaign["id"] not in declined)
        )
        history = recent(state["messages"])
        if campaign_mode:
            mode = "campaign"
            rules = DECLINED_CAMPAIGN_MODE_RULES if campaign["id"] in declined else CAMPAIGN_MODE_RULES
            details = lookup_campaign(campaign["id"], data, today)
            block = f"<campaign>{json.dumps(details, ensure_ascii=False)}</campaign>"
            left_out = {c["id"] for c in data.campaigns if c["id"] != campaign["id"]}
        else:
            mode, rules, block = "business", BUSINESS_MODE_RULES, ""
            left_out = declined
        history = [m for m in history if m.additional_kwargs.get("campaign_id") not in left_out]

        system = ANSWER_PROMPT.format(
            mode=mode,
            mode_rules=rules,
            clinic_data=clinic_context(data, today, declined),
            campaign_block=block,
        )
        try:
            draft = model.answer(system, history)
        except ModelError as error:
            logger.warning("answer failed: %s", error)
            return {"fallback": True}
        return {"draft": draft, "answer_campaign_id": campaign["id"] if campaign_mode else ""}

    return answer
