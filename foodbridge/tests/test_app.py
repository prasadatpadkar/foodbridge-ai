import os
import sys
from datetime import datetime, timedelta

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402
from core import matcher, parser, safety  # noqa: E402
from core.chatbot import Assistant  # noqa: E402
from core.predictor import SurplusPredictor  # noqa: E402


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    return create_app(str(tmp_path_factory.mktemp("db") / "t.db")).test_client()


def donation(**kw):
    data = dict(donor="T", food="pulao", quantity="40", unit="meals", diet="veg", category="cooked",
                storage="room", hours_ago="0.5", area="Koramangala")
    data.update(kw)
    return data


def test_parser():
    r = parser.parse("40 plates of veg pulao cooked 30 minutes ago in Koramangala")
    assert (r["quantity"], r["unit"], r["food"], r["hours_ago"], r["area"]) == (40, "meals", "veg pulao", 0.5, "Koramangala")
    assert parser.parse("5 kg chicken curry in fridge")["diet"] == "non-veg"
    assert parser.parse("20 plates of eggless cake")["diet"] == "veg"


def test_model_beats_baseline():
    m = SurplusPredictor().metrics
    assert m["model_mae"] < m["baseline_mae"]


def test_safety_and_matching():
    now = datetime.now()
    d = {"quantity": 40, "unit": "meals", "diet": "non-veg", "area": "Koramangala"}
    found = matcher.rank(d, now, safety.safe_until("cooked", "room", now))
    assert found and all("non-veg" in n["accepts"] for n in found)
    assert matcher.rank(d, now, now + timedelta(minutes=10)) == []


def test_chatbot():
    bot = Assistant()
    assert bot.reply("how long can cooked food stay outside?")["intent"] == "safety"
    assert bot.reply("zzz qqq")["intent"] == "unknown"


def test_full_flow(client):
    r = client.post("/donate", data=donation())
    assert r.status_code == 302
    page = client.get(r.headers["Location"]).get_data(as_text=True)
    assert "Annapoorna" in page
    client.post("/claim/1", data={"ngo": "Annapoorna Shelter (sample)"})
    client.post("/collect/1")
    assert "Collected" in client.get("/listings").get_data(as_text=True)
    assert "16.0" in client.get("/impact").get_data(as_text=True)


def test_unsafe_and_invalid_rejected(client):
    assert b"past its safe" in client.post("/donate", data=donation(hours_ago="5")).data
    assert b"check the fields" in client.post("/donate", data=donation(area="Nowhere")).data
    assert client.get("/match/999").status_code == 404


def test_pages(client):
    for path in ("/", "/predict", "/donate", "/listings", "/assistant", "/impact"):
        assert client.get(path).status_code == 200
