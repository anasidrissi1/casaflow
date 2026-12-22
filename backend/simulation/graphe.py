"""Jumeau numérique : le réseau sous forme de graphe. Responsable : Riyadh.

Nœuds : les stations (stop_id).
Arcs :
  - « trajet » entre deux arrêts consécutifs d'une ligne :
    temps de parcours, ligne, direction, fréquence par heure, capacité ;
  - « marche » entre deux stations proches (data/extra/<réseau>/correspondances.csv).

Voir docs/hypotheses.md pour les choix de valeurs.
"""
import networkx as nx


def construire_graphe(network_id: str, heure: int) -> nx.MultiDiGraph:
    """Construit le graphe du réseau pour une heure donnée (les fréquences changent selon l'heure).

    TODO (Riyadh) :
    1. lire stops, trips, stop_times et frequencies (base SQLite ou zip GTFS) ;
    2. pour chaque voyage modèle, ajouter un arc entre arrêts consécutifs
       (attributs : route_id, direction_id, temps_min, intervalle_min, capacite_heure) ;
    3. ajouter les arcs de marche depuis correspondances.csv ;
    4. renvoyer le graphe.
    """
    raise NotImplementedError("construire_graphe : à écrire par Riyadh")


def fermer_troncon(graphe: nx.MultiDiGraph, route_id: str, from_stop_id: str, to_stop_id: str) -> nx.MultiDiGraph:
    """Renvoie une COPIE du graphe sans les arcs de la ligne entre les deux stations (dans les deux sens).

    TODO (Riyadh)
    """
    raise NotImplementedError("fermer_troncon : à écrire par Riyadh")
