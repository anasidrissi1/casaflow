"""Alertes voyageurs, créées quand l'opérateur valide un plan.

Stockage EN MÉMOIRE (perdu au redémarrage).
TODO (Yassine) : enregistrer dans la table alerts (docs/donnees.md).
"""
from typing import Optional

from fastapi import HTTPException

from app.schemas import Alert, SimulationResult, Strategy
from app.services import troncon

_alertes: dict[str, Alert] = {}  # {scenario_id: alerte}

TITRES = {
    "fermeture": "{ligne} interrompu entre {debut} et {fin}",
    "retard": "Retards sur {ligne} entre {debut} et {fin}",
    "hausse_demande": "Forte affluence sur {ligne} entre {debut} et {fin}",
}

CONSIGNES = {
    "A": "Le service n'est pas adapté : prévoyez du temps en plus.",
    "B": "Nous vous conseillons de passer par les lignes alternatives.",
    "C": "Nous vous conseillons de passer par les lignes alternatives, dont la fréquence est renforcée.",
}


def creer_depuis_plan(scenario: SimulationResult, strategie: Strategy) -> Alert:
    if scenario.scenario_id in _alertes:
        raise HTTPException(status_code=409, detail="Un plan a déjà été validé pour ce scénario")
    if strategie not in {r.strategy for r in scenario.results}:
        raise HTTPException(status_code=422, detail=f"Stratégie non simulée : {strategie}")

    demande = scenario.request
    options = troncon.alternatives(demande.network_id, demande.route_id, scenario.affected_stops)
    alerte = Alert(
        id=f"alt-{len(_alertes) + 1:04d}",
        network_id=demande.network_id,
        title=TITRES[demande.perturbation].format(
            ligne=demande.route_id,
            debut=scenario.stop_names[demande.from_stop_id],
            fin=scenario.stop_names[demande.to_stop_id],
        ),
        message=f"De {demande.start} à {demande.end}. {CONSIGNES[strategie]}",
        routes=[demande.route_id],
        stops=scenario.affected_stops,
        alternative=" ; ".join(options) or "Aucune ligne alternative à proximité.",
        start=demande.start,
        end=demande.end,
    )
    _alertes[scenario.scenario_id] = alerte
    return alerte


def lister(network_id: Optional[str] = None, stop_id: Optional[str] = None) -> list[Alert]:
    return [
        a for a in _alertes.values()
        if (network_id is None or a.network_id == network_id) and (stop_id is None or stop_id in a.stops)
    ]


def vider() -> None:
    """Supprime toutes les alertes (utilisé par les tests)."""
    _alertes.clear()
