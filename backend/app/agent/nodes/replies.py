"""Fixed replies for refusals, emergencies and a reason for declining."""

from langchain_core.messages import AIMessage

from app.agent.state import AgentState
from app.agent.templates import TEMPLATES

# intent -> template key
TEMPLATE_FOR_INTENT = {
    "emergency": "emergency",
    "medical_advice": "medical_advice",
    "non_english": "non_english",
    "off_topic": "off_topic",
    "decline_reason": "reason_thanks",
}


def template_reply(state: AgentState) -> dict:
    reply = TEMPLATES[TEMPLATE_FOR_INTENT[state["understanding"]["intent"]]]
    return {"reply": reply, "messages": [AIMessage(reply)]}
