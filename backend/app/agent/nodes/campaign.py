"""Sending a campaign and replying to "I'm Interested" or "Not Interested"."""

from collections.abc import Callable
from datetime import datetime

from langchain_core.messages import AIMessage

from app.agent.state import AgentState, empty_booking
from app.agent.templates import TEMPLATES
from app.agent.tools import lookup_campaign
from app.data.repository import ClinicData


def numbered(labels: list[str]) -> str:
    return "\n".join(f"{number}. {label}" for number, label in enumerate(labels, start=1))


def campaign_reply(text: str, campaign_id: str) -> AIMessage:
    # Tagged so that a declined campaign can be left out of later context.
    return AIMessage(text, additional_kwargs={"campaign_id": campaign_id})


def make_send_campaign(data: ClinicData):
    def send_campaign(state: AgentState) -> dict:
        event = state["event"]
        campaign = data.campaign(event["campaign_id"])
        responses = dict(state.get("campaign_responses", {}))
        responses.pop(campaign["id"], None)
        return {
            "active_campaign_id": campaign["id"],
            "active_campaign_message_id": event["campaign_message_id"],
            "campaign_responses": responses,
            "awaiting_reason": "",
            "booking": empty_booking(),
            "reply": campaign["message"],
            "messages": [campaign_reply(campaign["message"], campaign["id"])],
        }

    return send_campaign


def make_campaign_response(data: ClinicData, now: Callable[[], datetime]):
    def campaign_response(state: AgentState) -> dict:
        # A tap carries the action; a typed answer was classified by the model.
        action = state["event"].get("action") or state["understanding"]["intent"]
        campaign_id = state["active_campaign_id"]
        details = lookup_campaign(campaign_id, data, now().date())
        update: dict = {
            "campaign_responses": {**state.get("campaign_responses", {}), campaign_id: action},
            "awaiting_reason": "",
        }

        if action == "interested":
            if details["has_ended"]:
                reply = TEMPLATES["campaign_ended"].format(campaign=details["name"])
            else:
                reply = TEMPLATES["interested"].format(
                    campaign=details["name"],
                    options=numbered([option["label"] for option in details["options"]]),
                )
            message = campaign_reply(reply, campaign_id)
        else:
            asked = state.get("reason_asked", [])
            if campaign_id in asked:
                reply = TEMPLATES["not_interested_again"]
            else:
                reply = TEMPLATES["not_interested"]
                update["reason_asked"] = [*asked, campaign_id]
                update["awaiting_reason"] = campaign_id
            update["booking"] = empty_booking()
            message = AIMessage(reply)

        return {**update, "reply": reply, "messages": [message]}

    return campaign_response
