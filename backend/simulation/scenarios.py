"""Simulation des perturbations et comparaison des stratégies. Responsable : Riyadh.

Entrée et sortie : mêmes formats que POST /api/simulations (app/schemas.py,
SimulationRequest et SimulationResult).
"""
from app.schemas import SimulationRequest, SimulationResult


def affecter(graphe, demande) -> dict:
    """Affecte chaque voyageur à son plus court chemin.

    Coût d'un chemin = temps de parcours + attente (intervalle / 2) + marche.
    Renvoie la charge de chaque arc et le temps de trajet de chaque paire OD.

    TODO (Riyadh) : networkx.shortest_path avec un poids qui combine ces trois temps.
    """
    raise NotImplementedError("affecter : à écrire par Riyadh")


def simuler(requete: SimulationRequest) -> SimulationResult:
    """Simule la perturbation pour chaque stratégie demandée et recommande la meilleure.

    TODO (Riyadh) :
    1. situation de référence : graphe normal + demande -> temps de référence ;
    2. A : graphe sans le tronçon, aucune adaptation ;
    3. B : graphe sans le tronçon + réorientation (correspondances à pied, lignes alternatives) ;
    4. C : B + intervalles réduits sur les lignes alternatives (limité par vehicles_available) ;
    5. pour chacune : temps perdu moyen, trajets touchés, stations saturées (charge/capacité > 1) ;
    6. recommended = la stratégie avec le plus petit temps perdu moyen.
    Remplir affected_stops, results et recommended : l'API ajoute le reste.
    Rien à brancher : app/services/simulations.py appelle déjà cette fonction.
    """
    raise NotImplementedError("simuler : à écrire par Riyadh")
