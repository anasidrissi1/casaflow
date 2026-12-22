"""Modèle de demande simulée (fréquentation). Responsable : Riyadh.

On n'a pas de données réelles : on génère une matrice origine-destination
(OD) plausible, et on documente chaque hypothèse dans docs/hypotheses.md.
"""


def generer_demande(network_id: str, heure: int, facteur: float = 1.0) -> dict[tuple[str, str], float]:
    """Renvoie {(origine_stop_id, destination_stop_id): nombre de voyageurs} pour une heure.

    TODO (Riyadh) :
    - volume total selon le profil horaire (heures de pointe) ;
    - répartition entre les paires de stations (poids plus forts pour les pôles) ;
    - multiplier par `facteur` (événement, hausse de demande).
    Astuce : fixer une graine aléatoire (random.seed) pour obtenir des résultats reproductibles.
    """
    raise NotImplementedError("generer_demande : à écrire par Riyadh")
