"""Boucle de l'agent IA (API Groq, appel d'outils). Responsable : Anas.

Fonctionnement :
1. on envoie la conversation + la liste des outils au modèle ;
2. si le modèle demande des outils (message.tool_calls), on les exécute
   et on lui renvoie chaque résultat (message de rôle "tool") ;
3. on recommence jusqu'à ce qu'il réponde par du texte.

Chaque tour compte comme une requête dans les limites de Groq.
Doc : https://console.groq.com/docs/tool-use
"""
import json

import groq

from agent.outils import OUTILS, executer_outil
from app import config
from app.schemas import ChatReply

MAX_TOURS = 6

SYSTEME = """Tu es l'assistant d'un opérateur de transport à Casablanca (tramway et Busway), dans l'outil CasaFlow.
Tu aides l'opérateur à anticiper les perturbations et à choisir une stratégie.
- Utilise toujours les outils pour obtenir des chiffres : n'invente jamais de données.
- Convertis les noms de stations en identifiants avec rechercher_station avant de simuler.
- Pour les itinéraires de remplacement, cite UNIQUEMENT les lignes de la liste alternatives renvoyée par simuler_perturbation.
- Ne propose aucun chiffre absent des résultats des outils (par exemple un pourcentage de hausse de fréquence) : dis qu'il reste à définir.
- Présente les stratégies comparées avec leurs chiffres, puis recommande-en une en expliquant pourquoi.
- Rappelle que la fréquentation est simulée. Si le résultat d'un outil (statistiques comprises) contient is_example = true, dis clairement que ses chiffres sont des exemples et non un vrai calcul.
- C'est l'opérateur qui décide : termine en lui demandant de valider le plan.
Réponds en français, de façon concise, en texte simple : pas de tableau ni de Markdown (l'écran affiche déjà le tableau). Ne montre pas les identifiants ni les noms de champs techniques."""


def _appeler(client: groq.Groq, conversation: list[dict]):
    """Un appel au modèle. Groq renvoie une erreur 400 si le modèle écrit mal un appel d'outil : on réessaie une fois."""
    parametres = {
        "model": config.GROQ_MODEL,
        "max_completion_tokens": 2048,
        "tools": [{"type": "function", "function": outil} for outil in OUTILS],
        "messages": conversation,
    }
    try:
        return client.chat.completions.create(**parametres)
    except groq.BadRequestError:
        return client.chat.completions.create(**parametres)


def _executer(appel) -> dict:
    """Exécute un appel d'outil. Les arguments arrivent sous forme de texte JSON, parfois invalide."""
    try:
        entree = json.loads(appel.function.arguments or "{}")
    except json.JSONDecodeError:
        entree = None
    if not isinstance(entree, dict):
        return {"erreur": "Les paramètres doivent être un objet JSON valide."}
    return executer_outil(appel.function.name, entree)


def repondre(messages: list[dict]) -> ChatReply:
    client = groq.Groq(api_key=config.GROQ_API_KEY)
    conversation = [{"role": "system", "content": SYSTEME}, *messages]
    outils_utilises: list[str] = []
    plan = None

    for _ in range(MAX_TOURS):
        message = _appeler(client, conversation).choices[0].message

        if not message.tool_calls:
            texte = message.content or "Je n'ai pas réussi à formuler de réponse. Peux-tu reformuler ?"
            texte = texte.replace("**", "")  # l'écran affiche du texte brut
            return ChatReply(reply=texte, tools_used=outils_utilises, proposed_plan=plan)

        conversation.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [
                {
                    "id": appel.id,
                    "type": "function",
                    "function": {"name": appel.function.name, "arguments": appel.function.arguments},
                }
                for appel in message.tool_calls
            ],
        })
        for appel in message.tool_calls:
            nom = appel.function.name
            outils_utilises.append(nom)
            resultat = _executer(appel)
            if nom == "simuler_perturbation" and "recommended" in resultat:
                plan = {"scenario_id": resultat["scenario_id"], "strategy": resultat["recommended"]}
            conversation.append({
                "role": "tool",
                "tool_call_id": appel.id,
                "name": nom,
                "content": json.dumps(resultat, ensure_ascii=False),
            })

    return ChatReply(
        reply="Je n'ai pas réussi à conclure en un nombre raisonnable d'étapes. Peux-tu reformuler ?",
        tools_used=outils_utilises,
        proposed_plan=plan,
    )
