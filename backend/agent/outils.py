"""Outils que l'agent IA peut appeler. Responsable : Anas.

Chaque outil = une définition (nom, description, schéma JSON des paramètres)
+ une fonction Python qui l'exécute. L'IA ne calcule rien elle-même : elle
choisit l'outil, nos fonctions font le calcul, puis l'IA explique le résultat.

Les descriptions sont détaillées exprès : c'est ce qui aide le plus l'IA à
bien choisir ses outils.
"""
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import ValidationError

from app.routers.reseaux import chercher_stations, statistiques
from app.schemas import SimulationRequest
from app.services import simulations, troncon

OUTILS = [
    {
        "name": "stats_reseau",
        "description": (
            "Donne les chiffres généraux d'un réseau de transport : nombre de lignes, nombre de stations "
            "et nombre de départs par heure pour chaque ligne. À utiliser pour décrire l'offre actuelle "
            "avant de proposer une modification. Ne donne pas la fréquentation."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "network_id": {"type": "string", "description": "Identifiant du réseau, par exemple 'casablanca'."},
            },
            "required": ["network_id"],
        },
    },
    {
        "name": "rechercher_station",
        "description": (
            "Cherche des stations par leur nom et renvoie leur identifiant (stop_id), leurs coordonnées et les "
            "lignes qui les desservent. À utiliser AVANT simuler_perturbation pour convertir les noms de "
            "stations donnés par l'opérateur en identifiants. La recherche ignore majuscules et accents."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "network_id": {"type": "string", "description": "Identifiant du réseau, par exemple 'casablanca'."},
                "nom": {"type": "string", "description": "Tout ou partie du nom de la station, par exemple 'Mohammed V'."},
            },
            "required": ["network_id", "nom"],
        },
    },
    {
        "name": "simuler_perturbation",
        "description": (
            "Simule une perturbation sur un tronçon de ligne pendant une plage horaire, puis compare trois "
            "stratégies : A (aucune intervention), B (réorientation des voyageurs) et C (réorientation + hausse "
            "des fréquences sur les lignes alternatives, dans la limite des véhicules disponibles). Renvoie pour "
            "chaque stratégie le temps perdu moyen, le nombre de trajets touchés, les stations saturées et le "
            "taux de charge maximal, ainsi que la stratégie recommandée. Les résultats reposent sur une "
            "fréquentation SIMULÉE : il faut le rappeler à l'opérateur."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "network_id": {"type": "string", "description": "Identifiant du réseau, par exemple 'casablanca'."},
                "perturbation": {"type": "string", "enum": ["fermeture", "retard", "hausse_demande"]},
                "route_id": {"type": "string", "description": "Ligne touchée, par exemple 'T1'."},
                "from_stop_id": {"type": "string", "description": "stop_id du début du tronçon."},
                "to_stop_id": {"type": "string", "description": "stop_id de la fin du tronçon."},
                "start": {"type": "string", "description": "Heure de début, format HH:MM."},
                "end": {"type": "string", "description": "Heure de fin, format HH:MM."},
                "demand_factor": {"type": "number", "description": "Multiplicateur de demande (1.0 = normal, 1.5 = +50 %)."},
            },
            "required": ["network_id", "perturbation", "route_id", "from_stop_id", "to_stop_id", "start", "end"],
        },
    },
]


def executer_outil(nom: str, entree: dict) -> dict:
    """Exécute un outil et renvoie son résultat (sérialisable en JSON).

    Les outils appellent les mêmes fonctions que l'API : quand Yassine et Riyadh
    remplacent les données d'exemple, l'agent en profite sans rien changer ici.
    Une erreur est renvoyée à l'IA sous forme de texte, pour qu'elle se corrige.
    """
    try:
        if nom == "stats_reseau":
            return jsonable_encoder(statistiques(entree["network_id"]))
        if nom == "rechercher_station":
            return {"stations": jsonable_encoder(chercher_stations(entree["network_id"], q=entree["nom"], limit=20))}
        if nom == "simuler_perturbation":
            resultat = simulations.lancer(SimulationRequest(**entree))
            demande = resultat.request
            # Sans cette liste, l'IA invente des lignes de remplacement.
            options = troncon.alternatives(demande.network_id, demande.route_id, resultat.affected_stops)
            return {**resultat.model_dump(), "alternatives": options}
    except HTTPException as erreur:
        return {"erreur": erreur.detail}
    except (KeyError, ValidationError) as erreur:
        return {"erreur": f"Paramètres invalides : {erreur}"}
    return {"erreur": f"Outil inconnu : {nom}"}
