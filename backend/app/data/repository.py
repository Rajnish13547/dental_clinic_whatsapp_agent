"""Loads and validates the read-only clinic and campaign data files."""

import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, NamedTuple

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

CAMPAIGN_IDS = ("checkup-camp", "whitening-offer", "braces-aligners")
CLINIC_KEYS = (
    "business",
    "contact",
    "hours",
    "doctor",
    "service_categories",
    "services",
    "appointment_process",
    "payment_and_insurance",
    "faqs",
    "known_gaps",
)
CAMPAIGN_KEYS = ("id", "name", "message", "valid_until", "eligibility", "options")


class Figures(NamedTuple):
    """Rupee amounts and percentages."""

    amounts: set[float]
    percentages: set[float]


class DataError(Exception):
    """A data file is missing or breaks a rule, so the service must not start."""


@dataclass(frozen=True)
class ClinicData:
    clinic: dict[str, Any]
    campaigns: list[dict[str, Any]]

    def campaign(self, campaign_id: str) -> dict[str, Any] | None:
        return next((c for c in self.campaigns if c["id"] == campaign_id), None)


def campaign_figures(campaign: dict[str, Any] | None) -> Figures:
    """The only figures the assistant may state: those stored for this campaign."""
    if campaign is None:
        return Figures(set(), set())
    amounts = {
        option[key]
        for option in campaign["options"]
        for key in ("price", "regular_price")
        if key in option
    }
    if "emi" in campaign:
        amounts.add(campaign["emi"]["minimum_plan"])
    discount = campaign.get("discount_percent")
    return Figures(amounts, set() if discount is None else {discount})


def _read(folder: Path, name: str) -> dict[str, Any]:
    try:
        return json.loads((folder / name).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DataError(f"Cannot read {name}: {error}") from error


def _require(content: dict[str, Any], keys: tuple[str, ...], where: str) -> None:
    missing = [key for key in keys if key not in content]
    if missing:
        raise DataError(f"{where} is missing: {', '.join(missing)}")


def _parse_date(value: str, where: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise DataError(f"{where} has an invalid date: {value!r}") from error


def load_data(folder: Path = DATA_DIR) -> ClinicData:
    clinic = _read(folder, "clinic.json")
    campaign_file = _read(folder, "campaigns.json")

    _require(clinic, CLINIC_KEYS, "clinic.json")
    _require(campaign_file, ("campaigns",), "campaigns.json")
    services = {service["id"] for service in clinic["services"]}

    campaigns = campaign_file["campaigns"]
    for campaign in campaigns:
        _require(campaign, CAMPAIGN_KEYS, "campaign")
    if tuple(campaign["id"] for campaign in campaigns) != CAMPAIGN_IDS:
        raise DataError(f"campaigns.json must hold the three campaigns {CAMPAIGN_IDS}")
    for campaign in campaigns:
        where = f"campaign {campaign['id']}"
        _parse_date(campaign["valid_until"], where)
        if "event_date" in campaign and _parse_date(campaign["event_date"], where).weekday() == 0:
            raise DataError(f"{where} is on a Monday, when the clinic is closed")
        for option in campaign["options"]:
            if option.get("service_id") not in services:
                raise DataError(f"{where} option refers to unknown service {option.get('service_id')!r}")

    return ClinicData(clinic=clinic, campaigns=campaigns)
