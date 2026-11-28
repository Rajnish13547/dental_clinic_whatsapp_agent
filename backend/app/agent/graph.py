"""The agent graph of specs/agent-spec.md."""

from collections.abc import Callable
from datetime import datetime
from zoneinfo import ZoneInfo

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from app.agent.guard import make_guard
from app.agent.llm import AssistantModel
from app.agent.nodes.answer import make_answer
from app.agent.nodes.booking import make_booking
from app.agent.nodes.campaign import make_campaign_response, make_send_campaign
from app.agent.nodes.replies import template_reply
from app.agent.nodes.understand import make_understand
from app.agent.state import AgentState
from app.data.repository import ClinicData

URGENT_INTENTS = ("emergency", "medical_advice", "non_english")
DETAIL_FIELDS = ("name", "phone", "preferred_date", "preferred_time", "declines_details")


def india_now() -> datetime:
    return datetime.now(ZoneInfo("Asia/Kolkata"))


def route_event(state: AgentState) -> str:
    routes = {"campaign_send": "send_campaign", "button": "campaign_response"}
    return routes.get(state["event"]["type"], "understand")


def route_after_understand(state: AgentState) -> str:
    if state.get("fallback"):
        return "guard"
    found = state["understanding"]
    intent = found["intent"]
    if intent in URGENT_INTENTS:
        return "template_reply"
    collecting = (state.get("booking") or {}).get("stage") == "collecting"
    gave_details = any(found[field] for field in DETAIL_FIELDS)
    if intent == "booking" or (collecting and gave_details and intent != "not_interested"):
        return "booking"
    if intent in ("interested", "not_interested"):
        return "campaign_response" if state.get("active_campaign_id") else "answer"
    if intent in ("off_topic", "decline_reason"):
        return "template_reply"
    return "answer"


def route_after_booking(state: AgentState) -> str:
    return "answer" if state["understanding"]["asks_question"] else END


def build_graph(
    model: AssistantModel,
    data: ClinicData,
    checkpointer: BaseCheckpointSaver | None = None,
    now: Callable[[], datetime] = india_now,
):
    builder = StateGraph(AgentState)
    builder.add_node("send_campaign", make_send_campaign(data))
    builder.add_node("campaign_response", make_campaign_response(data, now))
    builder.add_node("understand", make_understand(model, data, now))
    builder.add_node("booking", make_booking(data, now))
    builder.add_node("answer", make_answer(model, data, now))
    builder.add_node("template_reply", template_reply)
    builder.add_node("guard", make_guard(data))

    builder.add_conditional_edges(
        START, route_event, ["send_campaign", "campaign_response", "understand"]
    )
    builder.add_conditional_edges(
        "understand",
        route_after_understand,
        ["booking", "campaign_response", "answer", "template_reply", "guard"],
    )
    builder.add_conditional_edges("booking", route_after_booking, ["answer", END])
    builder.add_edge("answer", "guard")
    for last in ("send_campaign", "campaign_response", "template_reply", "guard"):
        builder.add_edge(last, END)

    # In-process memory only: it is lost on restart and never written to disk.
    return builder.compile(checkpointer=checkpointer or InMemorySaver())


def _turn(event: dict, messages: list) -> dict:
    """Input for one turn. Per-turn values are cleared."""
    return {
        "messages": messages,
        "event": event,
        "understanding": None,
        "draft": "",
        "answer_campaign_id": "",
        "followup": "",
        "reply": "",
        "fallback": False,
    }


def text_turn(text: str) -> dict:
    return _turn({"type": "text"}, [HumanMessage(text)])


def button_turn(action: str, label: str, adopt: tuple[str, str] | None = None) -> dict:
    """A button tap. `adopt` makes the tapped campaign active in a session that lost its memory."""
    turn = _turn({"type": "button", "action": action}, [HumanMessage(label)])
    if adopt:
        turn["active_campaign_id"], turn["active_campaign_message_id"] = adopt
    return turn


def campaign_turn(campaign_id: str, campaign_message_id: str) -> dict:
    event = {
        "type": "campaign_send",
        "campaign_id": campaign_id,
        "campaign_message_id": campaign_message_id,
    }
    return _turn(event, [])
