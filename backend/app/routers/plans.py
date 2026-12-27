"""Validation d'un plan par l'opérateur. Responsable : Anas.

L'agent IA propose, mais seul l'opérateur appelle cette route (bouton
« Valider le plan ») : elle n'est PAS dans les outils de l'agent.
"""
from fastapi import APIRouter

from app.schemas import Alert, PlanCreate
from app.services import alertes, simulations

router = APIRouter(prefix="/plans", tags=["Plans"])


@router.post("", response_model=Alert, status_code=201)
def valider_plan(plan: PlanCreate):
    """Valide une stratégie et publie l'alerte pour les voyageurs."""
    return alertes.creer_depuis_plan(simulations.lire(plan.scenario_id), plan.strategy)
