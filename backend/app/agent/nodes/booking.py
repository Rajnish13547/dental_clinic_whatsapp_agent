"""Collects a booking request. Nothing is confirmed, stored or sent to the clinic."""

from collections.abc import Callable
from datetime import datetime

from langchain_core.messages import AIMessage

from app.agent.nodes.campaign import numbered
from app.agent.state import AgentState, BookingRequest, empty_booking
from app.agent.templates import TEMPLATES
from app.agent.tools import (
    build_booking_summary,
    camp_window,
    check_clinic_hours,
    lookup_campaign,
    normalize_phone,
    parse_date,
    parse_time,
    resolve_option,
)
from app.data.repository import ClinicData

MAX_NAME_LENGTH = 60


def _missing(booking: BookingRequest) -> str:
    parts = []
    if not booking["name"]:
        parts.append("your name")
    if not booking["phone"]:
        parts.append("your phone number")
    day, at = not booking["preferred_date"], not booking["preferred_time"]
    if day and at:
        parts.append("your preferred day and time")
    elif day or at:
        parts.append("your preferred day" if day else "your preferred time")
    if len(parts) < 2:
        return "".join(parts)
    return f"{', '.join(parts[:-1])} and {parts[-1]}"


def make_booking(data: ClinicData, now: Callable[[], datetime]):
    def collect(state: AgentState, found: dict) -> tuple[BookingRequest, str]:
        """Merges what the patient said into the request and chooses the next reply."""
        if found["declines_details"]:
            return empty_booking("declined"), TEMPLATES["declined_details"]

        campaign = data.campaign(state.get("active_campaign_id", ""))
        booking = BookingRequest(**(state.get("booking") or empty_booking()))
        if found.get("opening"):
            return booking, TEMPLATES["welcome_booking"]

        chosen = resolve_option(found["chosen_option"], campaign, data) if found["chosen_option"] else ""
        is_new_option = bool(chosen) and chosen != booking["option"]
        if is_new_option:
            # A camp window fixes the day and time, so they do not carry across such a change.
            if camp_window(chosen, data) or camp_window(booking["option"], data):
                booking["preferred_date"] = booking["preferred_time"] = ""
            booking["option"] = chosen

        name = found["name"].strip()
        if name and len(name) <= MAX_NAME_LENGTH:
            booking["name"] = name
        bad_phone = False
        if found["phone"].strip():
            phone = normalize_phone(found["phone"])
            bad_phone = not phone
            booking["phone"] = phone or booking["phone"]
        if day := parse_date(found["preferred_date"]):
            booking["preferred_date"] = day.isoformat()
        if at := parse_time(found["preferred_time"]):
            booking["preferred_time"] = at.strftime("%H:%M")

        # Details are asked for only once the patient has chosen something to book.
        asked_but_unmatched = bool(found["chosen_option"]) and not chosen
        if not booking["option"] or (asked_but_unmatched and booking["stage"] == "none"):
            if campaign and state.get("campaign_responses", {}).get(campaign["id"]) != "not_interested":
                labels = [option["label"] for option in campaign["options"]]
                return booking, TEMPLATES["ask_option"].format(options=numbered(labels))
            return booking, TEMPLATES["ask_service"]
        booking["stage"] = "collecting"

        if window := camp_window(booking["option"], data):
            event, option = window
            if lookup_campaign(event["id"], data, now().date())["has_ended"]:
                return empty_booking(), TEMPLATES["campaign_ended"].format(campaign=event["name"])
            booking["preferred_date"] = event["event_date"]
            booking["preferred_time"] = option["start"]
        elif booking["preferred_date"]:
            day_problem = check_clinic_hours(booking["preferred_date"], "", now(), data)
            problem = day_problem or check_clinic_hours(
                booking["preferred_date"], booking["preferred_time"], now(), data
            )
            if problem:
                booking["preferred_date" if day_problem else "preferred_time"] = ""
                return booking, TEMPLATES["closed_time"].format(reason=problem)

        if bad_phone:
            booking["phone"] = ""
            return booking, TEMPLATES["invalid_phone"]
        if missing := _missing(booking):
            if is_new_option:
                return booking, TEMPLATES["ask_details"].format(
                    option=booking["option"], missing=missing
                )
            return booking, TEMPLATES["ask_missing"].format(missing=missing)

        booking["stage"] = "summarised"
        summary = build_booking_summary(booking, data)
        return booking, TEMPLATES["summary"].format(summary=summary)

    def booking_node(state: AgentState) -> dict:
        found = state["understanding"]
        booking, reply = collect(state, found)
        if found["asks_question"]:
            # The question is answered first; this prompt follows it.
            return {"booking": booking, "followup": reply}
        return {"booking": booking, "reply": reply, "messages": [AIMessage(reply)]}

    return booking_node
