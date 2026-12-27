"""Boucle de l'agent IA (API Claude, appel d'outils). Responsable : Anas.

Fonctionnement :
1. on envoie la conversation + la liste des outils à Claude ;
2. si Claude demande un outil (stop_reason == "tool_use"), on l'exécute
   et on lui renvoie le résultat (bloc "tool_result") ;
3. on recommence jusqu'à ce qu'il réponde par du texte.

Doc : https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview
"""
import json

import anthropic

from agent.outils import OUTILS, executer_outil
from app import config
from app.schemas import ChatReply

MAX_TOURS = 6

SYSTEME = """Tu es l'assistant d'un opérateur de transport à Casablanca (tramway et Busway), dans l'outil CasaFlow.
Tu aides l'opérateur à anticiper les perturbations et à choisir une stratégie.
- Utilise toujours les outils pour obtenir des chiffres : n'invente jamais de données.
- Convertis les noms de stations en identifiants avec rechercher_station avant de simuler.
- Présente les stratégies comparées avec leurs chiffres, puis recommande-en une en expliquant pourquoi.
- Rappelle que la fréquentation est simulée. Si le résultat contient is_example = true, dis clairement que les chiffres sont des exemples et non un vrai calcul.
- C'est l'opérateur qui décide : termine en lui demandant de valider le plan.
Réponds en français, de façon concise."""


def repondre(messages: list[dict]) -> ChatReply:
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    conversation = list(messages)
    outils_utilises: list[str] = []
    plan = None

    for _ in range(MAX_TOURS):
        reponse = client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=2048,
            system=SYSTEME,
            tools=OUTILS,
            messages=conversation,
        )

        if reponse.stop_reason != "tool_use":
            texte = "".join(bloc.text for bloc in reponse.content if bloc.type == "text")
            return ChatReply(reply=texte, tools_used=outils_utilises, proposed_plan=plan)

        conversation.append({"role": "assistant", "content": reponse.content})
        resultats = []
        for bloc in reponse.content:
            if bloc.type != "tool_use":
                continue
            outils_utilises.append(bloc.name)
            resultat = executer_outil(bloc.name, bloc.input)
            if bloc.name == "simuler_perturbation" and "recommended" in resultat:
                plan = {"scenario_id": resultat["scenario_id"], "strategy": resultat["recommended"]}
            resultats.append({
                "type": "tool_result",
                "tool_use_id": bloc.id,
                "content": json.dumps(resultat, ensure_ascii=False),
                "is_error": "erreur" in resultat,
            })
        conversation.append({"role": "user", "content": resultats})

    return ChatReply(
        reply="Je n'ai pas réussi à conclure en un nombre raisonnable d'étapes. Peux-tu reformuler ?",
        tools_used=outils_utilises,
        proposed_plan=plan,
    )
