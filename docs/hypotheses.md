# Hypothèses de simulation

**Responsable : Riyadh.** Chaque chiffre doit avoir **une justification** (source, calcul ou choix assumé). Le jury posera la question.

## 1. Temps de parcours

- Dans le GTFS de Casablanca, **tous les temps entre deux arrêts valent 1 minute**. C'est une approximation du flux.
- Décision à prendre : garder 1 min, ou estimer avec la distance réelle (`shapes.txt`) et une vitesse commerciale moyenne.
- Choix retenu : _à compléter_

## 2. Correspondances à pied

- Calculées dans `data/extra/casablanca/correspondances.csv` : arrêts de lignes différentes à moins de 400 m.
- Temps de marche = distance × 1,3 (détour) / 1,2 m/s.
- Plus la station partagée **Croisement Abd El Moumen (61)**, entre T1 et T2 : temps de correspondance = _à compléter_.

## 3. Capacités

Elles sont à remplir dans `data/extra/casablanca/capacites.csv`.

| Mode | Capacité par véhicule | Source |
|---|---|---|
| Tram | _à compléter_ | |
| Busway | _à compléter_ | |

## 4. Demande (fréquentation simulée)

- Volume total par jour : _à compléter_
- Profil horaire (heures de pointe) : _à compléter_. Les fréquences du GTFS donnent un indice : T1 passe toutes les 5 min de 7h42 à 9h57 et de 16h16 à 18h17.
- Répartition origine-destination : _à compléter_ (par exemple selon la population des quartiers, ou un poids plus fort pour les pôles : Casa Voyageurs, Place Mohammed V, Gare Casa Sud…).

## 5. Affectation des voyageurs

- Chaque voyageur prend le chemin le plus court en temps : parcours + attente + marche.
- Attente moyenne = intervalle / 2.
- Un arc est **saturé** quand charge / capacité > 1.

## 6. Stratégies comparées

| Stratégie | Description | Limite |
|---|---|---|
| A | Aucune intervention | — |
| B | Réorientation vers les lignes alternatives | — |
| C | B + hausse des fréquences sur les lignes alternatives | Nombre de véhicules disponibles |
