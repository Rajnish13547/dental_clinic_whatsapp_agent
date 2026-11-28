"""HTTP endpoints of specs/api-spec.md."""

from datetime import UTC, datetime
from uuid import uuid4

from fastapi import APIRouter, Request

from app.agent.graph import button_turn, campaign_turn, text_turn
from app.api.errors import ApiError
from app.api.schemas import (
    BUTTON_LABELS,
    BUTTONS,
    CampaignList,
    CampaignRef,
    CampaignSummary,
    ChatMessage,
    ChatRequest,
    ChatResponse,
    HealthResponse,
    SendCampaignResponse,
    SessionFields,
)

router = APIRouter()


def clinic_message(text: str, campaign: CampaignRef | None = None) -> ChatMessage:
    return ChatMessage(
        id=f"msg_{uuid4().hex[:12]}",
        sender="clinic",
        type="campaign" if campaign else "text",
        text=text,
        campaign=campaign,
        created_at=datetime.now(UTC),
    )


def thread(session_id) -> dict:
    return {"configurable": {"thread_id": str(session_id)}}


def require_campaign(request: Request, campaign_id: str) -> dict:
    campaign = request.app.state.data.campaign(campaign_id)
    if campaign is None:
        raise ApiError(404, "unknown_campaign", "This campaign does not exist.")
    return campaign


@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    return HealthResponse(status="ok", model_configured=request.app.state.settings.model_configured)


@router.get("/campaigns", response_model=CampaignList)
def campaigns(request: Request) -> CampaignList:
    return CampaignList(
        campaigns=[
            CampaignSummary(id=c["id"], name=c["name"], message=c["message"], buttons=BUTTONS)
            for c in request.app.state.data.campaigns
        ]
    )


def lost_memory(request: Request, session_id, expects_history: bool) -> bool:
    """True if the client holds a conversation that this service no longer remembers."""
    return expects_history and not request.app.state.graph.get_state(thread(session_id)).values


@router.post("/campaigns/{campaign_id}/send", response_model=SendCampaignResponse)
def send_campaign(campaign_id: str, body: SessionFields, request: Request) -> SendCampaignResponse:
    require_campaign(request, campaign_id)
    message_id = f"cm_{uuid4().hex[:12]}"
    with request.app.state.sessions.use(str(body.session_id)):
        reset = lost_memory(request, body.session_id, body.expects_history)
        result = request.app.state.graph.invoke(
            campaign_turn(campaign_id, message_id), thread(body.session_id)
        )
    reference = CampaignRef(id=campaign_id, campaign_message_id=message_id, buttons=BUTTONS)
    return SendCampaignResponse(
        session_reset=reset,
        active_campaign_id=campaign_id,
        message=clinic_message(result["reply"], reference),
    )


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, request: Request) -> ChatResponse:
    graph = request.app.state.graph
    config = thread(body.session_id)
    if body.type == "button":
        require_campaign(request, body.button.campaign_id)

    with request.app.state.sessions.use(str(body.session_id)):
        reset = lost_memory(request, body.session_id, body.expects_history)
        if body.type == "text":
            turn = text_turn(body.text)
        else:
            tap = body.button
            tapped = (tap.campaign_id, tap.campaign_message_id)
            if not reset:
                state = graph.get_state(config).values
                newest = (state.get("active_campaign_id"), state.get("active_campaign_message_id"))
                if newest != tapped:
                    raise ApiError(409, "stale_button", "This campaign message is no longer active.")
            turn = button_turn(tap.action, BUTTON_LABELS[tap.action], adopt=tapped if reset else None)
        result = graph.invoke(turn, config)

    return ChatResponse(
        session_reset=reset,
        active_campaign_id=result.get("active_campaign_id") or None,
        replies=[clinic_message(result["reply"])],
        fallback=result.get("fallback", False),
    )
