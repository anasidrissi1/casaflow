"""Route de l'agent IA de l'opérateur. Responsable : Anas.

Sans clé API (backend/.env), la route répond en mode EXEMPLE, ce qui permet
de construire l'interface sans payer d'appels.
"""
from fastapi import APIRouter, HTTPException

from app import config
from app.schemas import ChatReply, ChatRequest, SimulationRequest
from app.services import simulations

router = APIRouter(prefix="/agent", tags=["Agent IA"])


def _reponse_exemple() -> ChatReply:
    """Réponse sans IA : toujours le scénario de démo (valeurs par défaut de SimulationRequest)."""
    resultat = simulations.lancer(SimulationRequest())
    meilleure = next(r for r in resultat.results if r.strategy == resultat.recommended)
    demande = resultat.request
    noms = resultat.stop_names
    precision = " (chiffre d'exemple)" if resultat.is_example else ""
    return ChatReply(
        reply=(
            "[Mode exemple : aucune clé API dans backend/.env. Je réponds toujours sur le scénario de démonstration.]\n\n"
            f"Fermeture de {demande.route_id} entre {noms[demande.from_stop_id]} et {noms[demande.to_stop_id]}, "
            f"de {demande.start} à {demande.end}. Je recommande la stratégie {meilleure.strategy} "
            f"({meilleure.label.lower()}) : {meilleure.extra_minutes_avg:g} min perdues en moyenne{precision}. "
            "Comparez les stratégies ci-dessous, puis validez celle que vous retenez."
        ),
        tools_used=["simuler_perturbation"],
        proposed_plan={"scenario_id": resultat.scenario_id, "strategy": resultat.recommended},
    )


@router.post("/chat", response_model=ChatReply)
def discuter(requete: ChatRequest):
    if not config.GROQ_API_KEY:
        return _reponse_exemple()

    import groq  # imports tardifs : le SDK n'est chargé que si besoin

    from agent.agent import repondre

    try:
        return repondre([m.model_dump() for m in requete.messages])
    except groq.RateLimitError as erreur:
        raise HTTPException(
            status_code=429, detail="Limite d'utilisation de Groq atteinte. Réessayez dans une minute."
        ) from erreur
    except groq.AuthenticationError as erreur:
        raise HTTPException(
            status_code=502, detail="Clé Groq refusée : vérifiez GROQ_API_KEY dans backend/.env."
        ) from erreur
    except Exception as erreur:  # erreur réseau, modèle indisponible…
        raise HTTPException(status_code=502, detail=f"Erreur de l'agent IA : {erreur}") from erreur
