"""Tests du parcours opérateur : simuler -> comparer -> valider -> alerter les voyageurs."""
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from agent.outils import OUTILS, executer_outil
from app import config
from app.main import app
from app.schemas import SimulationResult
from app.services import alertes

client = TestClient(app)

DEMO = {"route_id": "T1", "from_stop_id": "62", "to_stop_id": "61", "start": "17:00", "end": "20:00"}
TRONCON = ["62", "50", "52", "44", "31", "61"]


@pytest.fixture(autouse=True)
def sans_alertes():
    alertes.vider()
    yield
    alertes.vider()


def simuler(**champs) -> dict:
    r = client.post("/api/simulations", json={**DEMO, **champs})
    assert r.status_code == 200, r.text
    return r.json()


def test_simulation_troncon_reel_et_relecture():
    s = simuler()
    assert s["affected_stops"] == TRONCON
    assert s["stop_names"]["62"] == "Place Mohammed V"
    assert client.get(f"/api/simulations/{s['scenario_id']}").json() == s
    assert simuler()["scenario_id"] != s["scenario_id"]


def test_troncon_dans_l_autre_sens():
    assert simuler(from_stop_id="61", to_stop_id="62")["affected_stops"] == TRONCON[::-1]


def test_recommandation_limitee_aux_strategies_demandees():
    assert simuler(strategies=["A", "B"])["recommended"] == "B"


@pytest.mark.parametrize("champs, code", [
    ({"to_stop_id": "98"}, 404),  # Anoual n'est pas sur T1
    ({"network_id": "atlantide"}, 404),
    ({"start": "25:00"}, 422),
    ({"strategies": []}, 422),
])
def test_simulation_demandes_invalides(champs, code):
    assert client.post("/api/simulations", json={**DEMO, **champs}).status_code == code


def test_valider_un_plan_cree_l_alerte():
    assert client.get("/api/alerts").json() == []
    s = simuler()
    r = client.post("/api/plans", json={"scenario_id": s["scenario_id"], "strategy": "C"})
    assert r.status_code == 201
    alerte = r.json()
    assert alerte["title"] == "T1 interrompu entre Place Mohammed V et Croisement Abd El Moumen"
    assert "Anoual" in alerte["alternative"] and "T4" in alerte["alternative"]
    assert client.get("/api/alerts", params={"stop_id": "31"}).json() == [alerte]
    assert client.get("/api/alerts", params={"stop_id": "66"}).json() == []
    assert client.get("/api/alerts", params={"network_id": "paris"}).json() == []


def test_plan_refuse():
    assert client.post("/api/plans", json={"scenario_id": "inconnu", "strategy": "C"}).status_code == 404
    s = simuler(strategies=["A", "B"])
    plan = {"scenario_id": s["scenario_id"], "strategy": "C"}
    assert client.post("/api/plans", json=plan).status_code == 422
    plan["strategy"] = "B"
    assert client.post("/api/plans", json=plan).status_code == 201
    assert client.post("/api/plans", json=plan).status_code == 409


def test_le_vrai_moteur_est_utilise_des_qu_il_existe(monkeypatch):
    """Quand Riyadh écrit simuler(), l'API l'utilise sans autre changement."""
    def vrai_moteur(requete):
        return SimulationResult(
            affected_stops=["62", "50"],
            results=[{"strategy": "A", "label": "Aucune intervention", "extra_minutes_avg": 9.5,
                      "affected_trips": 10, "saturated_stops": [], "max_load_ratio": 0.5}],
            recommended="A",
        )

    assert simuler()["is_example"] is True
    monkeypatch.setattr("simulation.scenarios.simuler", vrai_moteur)
    s = simuler()
    assert s["is_example"] is False
    assert s["results"][0]["extra_minutes_avg"] == 9.5
    assert s["affected_stops"] == ["62", "50"]


def test_outils_de_l_agent():
    assert executer_outil("rechercher_station", {"network_id": "casablanca", "nom": "ANOUAL"})["stations"][0]["stop_id"] == "98"
    assert executer_outil("stats_reseau", {"network_id": "casablanca"})["nb_routes"] == 6
    assert "erreur" in executer_outil("stats_reseau", {"network_id": "atlantide"})
    assert "erreur" in executer_outil("simuler_perturbation", {"start": "midi"})
    assert "erreur" in executer_outil("inconnu", {})


def test_l_agent_ne_peut_pas_valider_un_plan():
    assert {o["name"] for o in OUTILS} == {"stats_reseau", "rechercher_station", "simuler_perturbation"}


def test_boucle_de_l_agent_avec_un_faux_client(monkeypatch):
    """Vérifie la boucle d'outils sans appeler (ni payer) l'API Claude."""
    demande = {"network_id": "casablanca", "perturbation": "fermeture", **DEMO}
    reponses = [
        SimpleNamespace(stop_reason="tool_use", content=[
            SimpleNamespace(type="tool_use", id="t1", name="simuler_perturbation", input=demande)]),
        SimpleNamespace(stop_reason="end_turn", content=[SimpleNamespace(type="text", text="Je recommande C.")]),
    ]
    appels = []

    def create(**kwargs):
        appels.append(list(kwargs["messages"]))
        return reponses[len(appels) - 1]

    monkeypatch.setattr(config, "ANTHROPIC_API_KEY", "cle-de-test")
    monkeypatch.setattr("agent.agent.anthropic.Anthropic",
                        lambda **_: SimpleNamespace(messages=SimpleNamespace(create=create)))

    r = client.post("/api/agent/chat", json={"messages": [{"role": "user", "content": "Que faire ?"}]})
    assert r.status_code == 200, r.text
    corps = r.json()
    assert corps["reply"] == "Je recommande C."
    assert corps["tools_used"] == ["simuler_perturbation"]
    resultat = appels[1][-1]["content"][0]
    assert resultat["tool_use_id"] == "t1" and resultat["is_error"] is False
    # Le plan proposé par l'agent est bien validable par l'opérateur.
    assert client.post("/api/plans", json=corps["proposed_plan"]).status_code == 201
