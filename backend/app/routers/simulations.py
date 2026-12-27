"""Routes de simulation. Responsable : Riyadh.

Rien à changer ici quand simulation/scenarios.py sera écrit :
app/services/simulations.py appelle déjà simuler(requete).
"""
from fastapi import APIRouter

from app.schemas import SimulationRequest, SimulationResult
from app.services import simulations

router = APIRouter(prefix="/simulations", tags=["Simulation"])


@router.post("", response_model=SimulationResult)
def lancer_simulation(requete: SimulationRequest):
    return simulations.lancer(requete)


@router.get("/{scenario_id}", response_model=SimulationResult)
def lire_simulation(scenario_id: str):
    return simulations.lire(scenario_id)
