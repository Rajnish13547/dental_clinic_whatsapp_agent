"""Plain functions called by graph nodes. The model does not choose them."""

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, time
from typing import Any

from app.agent.state import BookingRequest
from app.data.repository import ClinicData, campaign_figures

_NUMBER = r"\d+(?:,\d+)*(?:\.\d+)?"
_SCALE = r"(?:\s*(lakhs?|lacs?|crores?|thousand|k)(?![A-Za-z]))?"
_CURRENCY = r"(?:₹|(?<![A-Za-z])(?:rs\.?|inr|rupees?))"
_JOIN = r"\s*(?:to|-|–|—)\s*"

# "₹4,000 to ₹8,000", "Rs. 4000-8000"
_PREFIXED = re.compile(
    rf"{_CURRENCY}\s*({_NUMBER}){_SCALE}(?:{_JOIN}{_CURRENCY}?\s*({_NUMBER}){_SCALE})?", re.I
)
# "4,000 to 8,000 rupees", "500/-"
_SUFFIXED = re.compile(
    rf"(?<![\d,.])({_NUMBER}){_SCALE}(?:{_JOIN}({_NUMBER}){_SCALE})?"
    rf"\s*(?:rupees?|rs(?![A-Za-z])|inr|/-)",
    re.I,
)
_PERCENT = re.compile(rf"({_NUMBER})\s*(?:%|per\s?cent(?![A-Za-z]))", re.I)
# A number with thousands separators and no currency, such as "about 3,200"
_GROUPED = re.compile(r"(?<![\d,.])\d{1,3}(?:,\d{2,3})+(?!\d)")

# A long number with no separators or currency, such as "30000"
_BARE = re.compile(r"(?<![\d,.])\d{4,7}(?!\d|[,.]\d)")

_SCALES = {"lakh": 100_000, "lac": 100_000, "crore": 10_000_000, "thousand": 1_000, "k": 1_000}


@dataclass(frozen=True)
class FigureCheck:
    disallowed: list[str]
    quotes_price: bool


def _value(number: str, scale: str | None) -> float:
    factor = _SCALES[scale.lower().rstrip("s")] if scale else 1
    return float(number.replace(",", "")) * factor


def find_figures(
    text: str, data: ClinicData, campaign: dict[str, Any] | None = None
) -> FigureCheck:
    """Checks the money amounts and percentages in a reply.

    Only the given campaign's figures are allowed. With no campaign, none are.
    """
    allowed = campaign_figures(campaign)
    clinic_numbers = {
        _value(n, None) for n in _GROUPED.findall(json.dumps(data.clinic, ensure_ascii=False))
    }
    disallowed: list[tuple[int, str]] = []
    quotes_price = False
    covered: list[tuple[int, int]] = []

    def overlaps(match: re.Match) -> bool:
        return any(match.start() < end and start < match.end() for start, end in covered)

    for pattern in (_PREFIXED, _SUFFIXED):
        for match in pattern.finditer(text):
            if overlaps(match):
                continue
            covered.append(match.span())
            first, first_scale, second, second_scale = match.groups()
            # "1.5 to 2.5 lakh": the scale applies to both ends
            if second and second_scale and not first_scale and _value(first, None) < 1000:
                first_scale = second_scale
            for group, number, scale in ((1, first, first_scale), (3, second, second_scale)):
                if number is None:
                    continue
                if _value(number, scale) in allowed.amounts:
                    quotes_price = True
                else:
                    disallowed.append((match.start(group), number))

    for match in _PERCENT.finditer(text):
        if _value(match.group(1), None) in allowed.percentages:
            quotes_price = True
        else:
            disallowed.append((match.start(), f"{match.group(1)}%"))

    for match in _GROUPED.finditer(text):
        if overlaps(match):
            continue
        value = _value(match.group(0), None)
        if value in clinic_numbers:
            continue
        if value in allowed.amounts:
            quotes_price = True
        else:
            disallowed.append((match.start(), match.group(0)))

    if any(_value(n, None) in allowed.amounts for n in _BARE.findall(text)):
        quotes_price = True

    return FigureCheck([label for _, label in sorted(disallowed)], quotes_price)


def verify_figures(
    text: str, data: ClinicData, campaign: dict[str, Any] | None = None
) -> list[str]:
    """Returns the amounts and percentages that the reply must not state."""
    return find_figures(text, data, campaign).disallowed


def _long_date(value: str) -> str:
    day = date.fromisoformat(value)
    return f"{day.day} {day.strftime('%B %Y')}"


def _rupees(amount: int) -> str:
    return f"₹{amount:,}"


def lookup_campaign(campaign_id: str, data: ClinicData, today: date) -> dict[str, Any] | None:
    """A campaign's details and options as a patient should read them, and whether it ended."""
    campaign = data.campaign(campaign_id)
    if campaign is None:
        return None
    details = {k: v for k, v in campaign.items() if k not in ("id", "message", "options")}
    details["options"] = [
        {"label": option["label"]}
        | {key: _rupees(option[key]) for key in ("price", "regular_price") if key in option}
        for option in campaign["options"]
    ]
    details["has_ended"] = date.fromisoformat(campaign["valid_until"]) < today
    details["valid_until"] = _long_date(campaign["valid_until"])
    if "event_date" in campaign:
        weekday = date.fromisoformat(campaign["event_date"]).strftime("%A")
        details["event_date"] = f"{weekday}, {_long_date(campaign['event_date'])}"
    if "emi" in campaign:
        details["emi"] = campaign["emi"] | {"minimum_plan": _rupees(campaign["emi"]["minimum_plan"])}
    if "discount_percent" in details:
        details["discount"] = f"{details.pop('discount_percent')}%"
    return details


def _words(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def resolve_option(choice: str, campaign: dict[str, Any] | None, data: ClinicData) -> str:
    """Matches a patient's choice to a campaign option, then to a clinic service.

    Returns an empty string when nothing, or more than one thing, matches.
    """
    wanted = _words(choice)
    options = [option["label"] for option in campaign["options"]] if campaign else []

    number = re.fullmatch(r"(?:option )?(\d{1,2})", wanted)
    if number:
        index = int(number.group(1)) - 1
        return options[index] if 0 <= index < len(options) else ""
    if len(wanted) < 3:
        return ""

    levels = (
        lambda name: name == wanted,
        lambda name: name.startswith(f"{wanted} "),
        lambda name: f" {wanted} " in f" {name} " or f" {name} " in f" {wanted} ",
        lambda name: set(wanted.split()) <= set(name.split()),
    )
    for names in (options, [service["name"] for service in data.clinic["services"]]):
        for matches in levels:
            found = [name for name in names if matches(_words(name))]
            if found:
                return found[0] if len(found) == 1 else ""
    return ""


def normalize_phone(text: str) -> str:
    """A 10-digit Indian mobile number, or an empty string."""
    match = re.fullmatch(r"(?:\+?91)?([6-9]\d{9})", re.sub(r"[\s\-()]", "", text))
    return match.group(1) if match else ""


def parse_date(text: str) -> date | None:
    try:
        return date.fromisoformat(text.strip())
    except ValueError:
        return None


def parse_time(text: str) -> time | None:
    match = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", text.strip())
    return time(int(match.group(1)), int(match.group(2))) if match else None


def _clock(value: time) -> str:
    return f"{value.hour % 12 or 12}:{value.minute:02d} {'AM' if value.hour < 12 else 'PM'}"


def check_clinic_hours(day: str, at: str, now: datetime, data: ClinicData) -> str | None:
    """None if the clinic can be visited then, otherwise the reason it cannot."""
    visit = date.fromisoformat(day)
    hours = data.clinic["hours"]["weekly"][visit.strftime("%A").lower()]
    if hours is None:
        return f"we are closed on {visit.strftime('%A')}s"
    if visit < now.date():
        return "that date has passed"
    if not at:
        return None
    opens, closes = (parse_time(value) for value in hours)
    wanted = parse_time(at)
    if not opens <= wanted < closes:
        return f"we are open {_clock(opens)} to {_clock(closes)} that day"
    if visit == now.date() and wanted <= now.time():
        return "that time has passed"
    return None


def camp_window(option: str, data: ClinicData) -> tuple[dict, dict] | None:
    """The (campaign, option) pair if the option is a time window on a fixed event day."""
    for campaign in data.campaigns:
        for candidate in campaign["options"]:
            if "event_date" in campaign and candidate["label"] == option:
                return campaign, candidate
    return None


def build_booking_summary(booking: BookingRequest, data: ClinicData) -> str:
    window = camp_window(booking["option"], data)
    visit = date.fromisoformat(booking["preferred_date"])
    day = f"{visit.strftime('%A')}, {visit.day} {visit.strftime('%B %Y')}"
    if window:
        service = f"{window[0]['name']}, {booking['option']}"
        when = f"{day}, {booking['option']}"
    else:
        service = booking["option"]
        when = f"{day}, {_clock(parse_time(booking['preferred_time']))}"
    return (
        f"• Service: {service}\n• Name: {booking['name']}\n"
        f"• Phone: {booking['phone']}\n• When: {when}"
    )
