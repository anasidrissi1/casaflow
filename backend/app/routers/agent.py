"""Route de l'agent IA de l'opérateur. Responsable : Anas.

Sans clé API (backend/.env), la route répond en mode EXEMPLE, ce qui permet
de construire l'interface sans payer d'appels.
"""
from fastapi import APIRouter, HTTPException

from app import config
from app.schemas import ChatReply, ChatRequest

router = APIRouter(prefix="/agent", tags=["Agent IA"])


@router.post("/chat", response_model=ChatReply)
def discuter(requete: ChatRequest):
    if not config.ANTHROPIC_API_KEY:
        return ChatReply(
            reply=(
                "[Mode exemple : aucune clé API dans backend/.env] "
                "La stratégie C (réorientation + hausse des fréquences) limite le retard moyen à 6 minutes."
            ),
            tools_used=["simuler_perturbation"],
            proposed_plan={"scenario_id": "sim-exemple", "strategy": "C"},
        )

    from agent.agent import repondre  # import tardif : le SDK n'est chargé que si besoin

    try:
        return repondre([m.model_dump() for m in requete.messages])
    except Exception as erreur:  # erreur réseau, quota, clé invalide…
        raise HTTPException(status_code=502, detail=f"Erreur de l'agent IA : {erreur}") from erreur
