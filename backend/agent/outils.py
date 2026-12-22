"""Outils que l'agent IA peut appeler. Responsable : Anas.

Chaque outil = une définition (nom, description, schéma JSON des paramètres)
+ une fonction Python qui l'exécute. L'IA ne calcule rien elle-même : elle
choisit l'outil, nos fonctions font le calcul, puis l'IA explique le résultat.

Les descriptions sont détaillées exprès : c'est ce qui aide le plus l'IA à
bien choisir ses outils.
"""
from app import mock_data

OUTILS = [
    {
        "name": "stats_reseau",
        "description": (
            "Donne les chiffres généraux d'un réseau de transport : nombre de lignes, nombre de stations "
            "et nombre de départs par heure pour chaque ligne. À utiliser pour décrire l'offre actuelle "
            "avant de proposer une modification. Ne donne pas la fréquentation."
        ),
        "input_schema": {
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
        "input_schema": {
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
        "input_schema": {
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

    TODO (Anas) : brancher sur les vraies fonctions quand elles existeront
    (base de données de Yassine, simulation.scenarios.simuler de Riyadh).
    """
    if nom == "stats_reseau":
        return mock_data.stats(entree["network_id"])
    if nom == "rechercher_station":
        cherche = entree["nom"].lower()
        return {"stations": [s for s in mock_data.STOPS if cherche in s["name"].lower()]}
    if nom == "simuler_perturbation":
        return mock_data.simulation(entree)
    return {"erreur": f"Outil inconnu : {nom}"}
