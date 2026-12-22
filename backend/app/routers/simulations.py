"""Route de simulation. Responsable : Riyadh.

État : renvoie un résultat d'EXEMPLE.
TODO (Riyadh) : appeler simulation.scenarios.simuler(requete) quand il sera prêt.
"""
from fastapi import APIRouter, HTTPException

from app import config, mock_data
from app.schemas import SimulationRequest, SimulationResult

router = APIRouter(prefix="/simulations", tags=["Simulation"])


@router.post("", response_model=SimulationResult)
def lancer_simulation(requete: SimulationRequest):
    if requete.network_id not in config.NETWORKS:
        raise HTTPException(status_code=404, detail=f"Réseau inconnu : {requete.network_id}")
    resultat = mock_data.simulation(requete.model_dump())
    resultat["results"] = [r for r in resultat["results"] if r["strategy"] in requete.strategies]
    return resultat
