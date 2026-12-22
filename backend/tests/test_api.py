"""Tests de l'API : chaque route du contrat (docs/api.md) répond au bon format.

Lancer depuis backend/ :  .venv\\Scripts\\python -m pytest
"""
import pytest
from fastapi.testclient import TestClient

from app import config
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_reseaux():
    r = client.get("/api/networks")
    assert r.status_code == 200
    assert r.json()[0]["id"] == "casablanca"


def test_reseau_inconnu():
    assert client.get("/api/networks/atlantide/stops").status_code == 404


def test_recherche_sans_accents_ni_majuscules():
    r = client.get("/api/networks/casablanca/stops", params={"q": "ANOUAL"})
    assert r.status_code == 200
    assert [s["stop_id"] for s in r.json()] == ["98"]


def test_prochains_passages():
    r = client.get("/api/networks/casablanca/stops/98/departures", params={"at": "18:00"})
    assert r.status_code == 200
    assert r.json()["stop_name"] == "Anoual"
    assert client.get("/api/networks/casablanca/stops/999999/departures").status_code == 404


def test_lignes_et_horaires():
    lignes = client.get("/api/networks/casablanca/routes").json()
    assert {l["route_id"] for l in lignes} == {"T1", "T2", "T3", "T4", "BW1", "BW2"}
    r = client.get("/api/networks/casablanca/routes/T1/schedule")
    assert r.status_code == 200
    assert r.json()["frequencies"]


def test_stats():
    r = client.get("/api/networks/casablanca/stats")
    assert r.status_code == 200
    assert r.json()["nb_routes"] == 6


def test_carte_lit_le_vrai_gtfs():
    r = client.get("/api/networks/casablanca/map")
    assert r.status_code == 200
    features = r.json()["features"]
    lignes = {f["properties"]["route_id"] for f in features if f["properties"]["kind"] == "route"}
    arrets = [f for f in features if f["properties"]["kind"] == "stop"]
    assert lignes == {"T1", "T2", "T3", "T4", "BW1", "BW2"}
    assert len(arrets) == 154


def test_simulation():
    r = client.post("/api/simulations", json={"route_id": "T1", "from_stop_id": "62", "to_stop_id": "61"})
    assert r.status_code == 200
    corps = r.json()
    assert [x["strategy"] for x in corps["results"]] == ["A", "B", "C"]
    assert corps["recommended"] in {"A", "B", "C"}


def test_simulation_refuse_une_perturbation_inconnue():
    assert client.post("/api/simulations", json={"perturbation": "tempete"}).status_code == 422


def test_agent_en_mode_exemple(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "")
    r = client.post("/api/agent/chat", json={"messages": [{"role": "user", "content": "Que faire ?"}]})
    assert r.status_code == 200
    assert r.json()["proposed_plan"]["strategy"] == "C"


def test_signalements_et_alertes():
    r = client.post("/api/reports", json={"network_id": "casablanca", "stop_id": "98", "type": "surcharge"})
    assert r.status_code == 201
    assert r.json()["status"] == "a_verifier"
    assert client.get("/api/reports").json()
    assert client.get("/api/alerts", params={"stop_id": "62"}).json()
