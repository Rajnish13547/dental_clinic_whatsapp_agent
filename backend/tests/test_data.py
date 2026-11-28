import json
import shutil
from datetime import date

import pytest

from app.data.repository import DATA_DIR, DataError, campaign_figures, load_data


@pytest.fixture
def data_copy(tmp_path):
    shutil.copytree(DATA_DIR, tmp_path / "data")
    return tmp_path / "data"


def edit(folder, name, change):
    path = folder / name
    content = json.loads(path.read_text(encoding="utf-8"))
    change(content)
    path.write_text(json.dumps(content), encoding="utf-8")


def test_shipped_data_loads():
    data = load_data()
    assert [c["id"] for c in data.campaigns] == ["checkup-camp", "whitening-offer", "braces-aligners"]


def test_clinic_facts_match_the_knowledge_base():
    clinic = load_data().clinic
    assert clinic["hours"]["weekly"]["monday"] is None
    assert clinic["hours"]["weekly"]["sunday"] == ["11:00", "17:00"]
    assert clinic["doctor"]["name"] == "Dr. A. Manasa"
    assert clinic["payment_and_insurance"]["insurance"] == "Not published"
    text = json.dumps(clinic)
    for wrong in ("Visakhapatnam", "Vizag", "12+ years", "8+ years", "Shrishti"):
        assert wrong not in text


def test_each_campaign_has_the_required_details():
    camp, whitening, braces = load_data().campaigns
    assert {"event_date", "location", "inclusions", "slots", "eligibility"} <= camp.keys()
    assert {"discount_percent", "options", "valid_until", "terms", "eligibility"} <= whitening.keys()
    assert {"price", "emi", "doctor", "valid_until", "eligibility"} <= braces.keys()


def test_campaigns_are_open_after_today_and_camp_is_not_on_monday():
    for campaign in load_data().campaigns:
        assert date.fromisoformat(campaign["valid_until"]) > date(2026, 11, 28)
    assert date.fromisoformat(load_data().campaigns[0]["event_date"]).weekday() != 0


def test_messages_that_show_a_price_carry_the_consultation_note():
    for campaign in load_data().campaigns:
        if "₹" in campaign["message"]:
            assert "final cost is confirmed after consultation" in campaign["message"]


def test_no_service_prices_are_stored():
    assert not (DATA_DIR / "sample_prices.json").exists()
    clinic = load_data().clinic
    assert "₹" not in json.dumps(clinic, ensure_ascii=False)
    assert "Treatment prices: not published" in clinic["known_gaps"]


def test_data_files_hold_no_test_wording():
    for path in DATA_DIR.glob("*.json"):
        text = path.read_text(encoding="utf-8").lower()
        assert "sample" not in text and "demo" not in text, path.name


def test_figures_belong_to_one_campaign():
    camp, whitening, braces = load_data().campaigns
    assert campaign_figures(None) == (set(), set())
    assert campaign_figures(camp) == (set(), set())
    assert campaign_figures(whitening) == ({9000, 12000, 5250, 7000}, {25})
    assert campaign_figures(braces) == ({30000}, set())


@pytest.mark.parametrize(
    "name, change, message",
    [
        ("campaigns.json", lambda d: d["campaigns"][1]["options"][0].update(service_id="nope"), "unknown service"),
        ("campaigns.json", lambda d: d["campaigns"][0].update(event_date="2027-01-18"), "Monday"),
        ("campaigns.json", lambda d: d["campaigns"][1].update(valid_until="soon"), "date"),
        ("campaigns.json", lambda d: d["campaigns"].pop(), "three"),
        ("clinic.json", lambda d: d.pop("doctor"), "doctor"),
    ],
)
def test_invalid_data_stops_start_up(data_copy, name, change, message):
    edit(data_copy, name, change)
    with pytest.raises(DataError, match=message):
        load_data(data_copy)
