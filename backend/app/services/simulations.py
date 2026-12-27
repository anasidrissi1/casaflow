"""Point d'entrée UNIQUE des simulations, utilisé par la route de l'API et par l'agent IA.

Il appelle simulation.scenarios.simuler (Riyadh). Tant que cette fonction lève
NotImplementedError, il renvoie les chiffres d'exemple avec is_example = True.

Les scénarios sont gardés EN MÉMOIRE (perdus au redémarrage).
"""
from uuid import uuid4

from fastapi import HTTPException

from app import config, mock_data
from app.schemas import SimulationRequest, SimulationResult
from app.services import troncon

_scenarios: dict[str, SimulationResult] = {}


def _exemple(requete: SimulationRequest) -> SimulationResult:
    donnees = mock_data.simulation()
    donnees["results"] = [r for r in donnees["results"] if r["strategy"] in requete.strategies]
    donnees["recommended"] = min(donnees["results"], key=lambda r: r["extra_minutes_avg"])["strategy"]
    return SimulationResult(**donnees, is_example=True)


def lancer(requete: SimulationRequest) -> SimulationResult:
    if requete.network_id not in config.NETWORKS:
        raise HTTPException(status_code=404, detail=f"Réseau inconnu : {requete.network_id}")
    stations = troncon.stations_du_troncon(
        requete.network_id, requete.route_id, requete.from_stop_id, requete.to_stop_id
    )
    if not stations:
        raise HTTPException(
            status_code=404,
            detail=f"Tronçon introuvable sur {requete.route_id} : {requete.from_stop_id} - {requete.to_stop_id}",
        )

    from simulation.scenarios import simuler  # import tardif : networkx n'est chargé que si besoin

    try:
        resultat = simuler(requete)
    except NotImplementedError:
        resultat = _exemple(requete)

    touchees = resultat.affected_stops or stations
    noms = troncon.noms_stations(requete.network_id)
    utiles = set(touchees) | {requete.from_stop_id, requete.to_stop_id}
    utiles |= {s for r in resultat.results for s in r.saturated_stops}
    resultat = resultat.model_copy(update={
        "scenario_id": f"sim-{uuid4().hex[:8]}",
        "request": requete,
        "affected_stops": touchees,
        "stop_names": {s: noms.get(s, s) for s in sorted(utiles)},
    })
    _scenarios[resultat.scenario_id] = resultat
    return resultat


def lire(scenario_id: str) -> SimulationResult:
    if scenario_id not in _scenarios:
        raise HTTPException(status_code=404, detail=f"Scénario inconnu : {scenario_id}")
    return _scenarios[scenario_id]
