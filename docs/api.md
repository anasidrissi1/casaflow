# Contrat d'API CasaFlow (v1)

C'est **le document de référence** entre le backend (Yassine, Riyadh, Anas) et le frontend (Salma).
Toute modification d'une route se fait **d'abord ici**, puis dans le code, dans la même pull request.

- **Base :** `http://localhost:8000/api`. Le front appelle `/api/...` : Vite redirige vers le back, il n'y a pas de problème de CORS.
- **Documentation interactive :** `http://localhost:8000/docs`. On peut y tester chaque route dans le navigateur.
- **Format :** JSON, en UTF-8. Les identifiants (`stop_id`, `route_id`…) sont des **chaînes de caractères**.
- **Heures :** `"HH:MM"`, heure locale de Casablanca (`Africa/Casablanca`).
- **Erreurs :** code HTTP + `{"detail": "message"}`. Par exemple `404 {"detail": "Station inconnue : 999"}`. Toutes les routes `/api/networks/{network_id}/...` renvoient `404` si le réseau est inconnu, et `422` si un paramètre est invalide.

La colonne **État** indique si la route renvoie encore des **données d'exemple** (`exemple`) ou les vraies données (`réel`). « En mémoire » veut dire que les données sont perdues au redémarrage de l'API.

Contrat relu le 27/12/2026 : chaque route ci-dessous a été appelée et comparée au code (`backend/app/schemas.py`, `backend/app/routers/`).

| # | Méthode et route | Responsable | État |
|---|---|---|---|
| 1 | `GET /api/health` | Anas | réel |
| 2 | `GET /api/networks` | Yassine | exemple |
| 3 | `GET /api/networks/{network_id}/stops?q=` | Yassine | exemple |
| 4 | `GET /api/networks/{network_id}/stops/{stop_id}/departures` | Yassine | exemple (`at` est ignoré) |
| 5 | `GET /api/networks/{network_id}/routes` | Yassine | exemple |
| 6 | `GET /api/networks/{network_id}/routes/{route_id}/schedule` | Yassine | exemple |
| 7 | `GET /api/networks/{network_id}/stats` | Yassine | exemple |
| 8 | `GET /api/networks/{network_id}/map` | Yassine | réel (lecture directe du GTFS, provisoire) |
| 9 | `POST /api/simulations` | Riyadh | exemple (tronçon réel, chiffres d'exemple) |
| 10 | `POST /api/agent/chat` | Anas | réel avec une clé Groq, exemple sans clé |
| 11 | `POST /api/reports` | Yassine | réel, en mémoire (base à faire) |
| 12 | `GET /api/reports` | Yassine | réel, en mémoire (base à faire) |
| 13 | `GET /api/alerts` | Yassine | réel, en mémoire (base à faire) |
| 14 | `GET /api/simulations/{scenario_id}` | Anas | réel, en mémoire |
| 15 | `POST /api/plans` | Anas | réel, en mémoire |

---

## 1. `GET /api/health`

Vérifie que l'API tourne.

```json
{ "status": "ok", "version": "0.1.0" }
```

## 2. `GET /api/networks`

Liste des réseaux chargés.

```json
[
  { "id": "casablanca", "name": "Casa Tramway & Busway", "city": "Casablanca", "nb_routes": 6, "nb_stops": 154 }
]
```

## 3. `GET /api/networks/{network_id}/stops`

Recherche de stations.

| Paramètre | Type | Défaut | Description |
|---|---|---|---|
| `q` | texte | (vide) | Partie du nom, sans tenir compte des majuscules ni des accents |
| `limit` | entier, de 1 à 200 | 20 | Nombre maximum de résultats |

`GET /api/networks/casablanca/stops?q=anoual`

```json
[
  { "stop_id": "98", "name": "Anoual", "lat": 33.569419, "lon": -7.625025, "routes": ["T2"] }
]
```

## 4. `GET /api/networks/{network_id}/stops/{stop_id}/departures`

Prochains passages à une station. Ils sont calculés à partir de `frequencies.txt` (voir `data/raw/casablanca/README.md`).

| Paramètre | Type | Défaut | Description |
|---|---|---|---|
| `at` | `"HH:MM"` | heure actuelle | Heure à partir de laquelle chercher |
| `limit` | entier, de 1 à 20 | 5 | Nombre de passages par ligne et par direction |

`GET /api/networks/casablanca/stops/98/departures?at=18:00`

```json
{
  "stop_id": "98",
  "stop_name": "Anoual",
  "at": "18:00",
  "departures": [
    { "route_id": "T2", "route_short_name": "T2", "direction_id": 0, "headsign": "Ain Diab Plage Terminus", "time": "18:03", "in_minutes": 3 },
    { "route_id": "T2", "route_short_name": "T2", "direction_id": 1, "headsign": "Sidi Bernoussi Terminus", "time": "18:05", "in_minutes": 5 }
  ]
}
```

Erreur : `404` si la station est inconnue.

## 5. `GET /api/networks/{network_id}/routes`

Liste des lignes.

```json
[
  { "route_id": "T1", "short_name": "T1", "long_name": "Sidi Moumen-Lissasfa", "mode": "tram", "color": "#EF7C00" },
  { "route_id": "BW1", "short_name": "BW1", "long_name": "Omar AL Khayam-Salmia 2", "mode": "bus", "color": "#05780F" }
]
```

`mode` vaut `"tram"` (`route_type` 0) ou `"bus"` (`route_type` 3).

## 6. `GET /api/networks/{network_id}/routes/{route_id}/schedule`

Horaires d'une ligne : la liste des arrêts avec le temps depuis le terminus, et les intervalles de passage par tranche horaire.

| Paramètre | Type | Défaut | Description |
|---|---|---|---|
| `direction_id` | 0 ou 1 | 0 | Sens de circulation |
| `day` | `weekday`, `saturday`, `sunday` | `weekday` | Type de jour |

```json
{
  "route_id": "T1",
  "direction_id": 0,
  "headsign": "Lissasfa Terminus",
  "day": "weekday",
  "stops": [
    { "stop_id": "66", "name": "Sidi Moumen Terminus", "minutes_from_start": 0 },
    { "stop_id": "62", "name": "Place Mohammed V", "minutes_from_start": 22 }
  ],
  "frequencies": [
    { "start": "07:42", "end": "09:57", "headway_min": 5 },
    { "start": "09:57", "end": "12:24", "headway_min": 7 }
  ]
}
```

Erreur : `404` si la ligne est inconnue.

## 7. `GET /api/networks/{network_id}/stats`

Chiffres pour le tableau de bord.

```json
{
  "network_id": "casablanca",
  "nb_routes": 6,
  "nb_stops": 154,
  "departures_per_hour": [
    { "route_id": "T1", "hour": 8, "departures": 12 },
    { "route_id": "T1", "hour": 9, "departures": 12 }
  ]
}
```

## 8. `GET /api/networks/{network_id}/map`

Le réseau au format **GeoJSON**, à donner directement à la carte (MapLibre).

```json
{
  "type": "FeatureCollection",
  "features": [
    { "type": "Feature", "geometry": { "type": "LineString", "coordinates": [[-7.52, 33.58], [-7.53, 33.58]] },
      "properties": { "kind": "route", "route_id": "T1", "direction_id": 0, "color": "#EF7C00" } },
    { "type": "Feature", "geometry": { "type": "Point", "coordinates": [-7.625025, 33.569419] },
      "properties": { "kind": "stop", "stop_id": "98", "name": "Anoual" } }
  ]
}
```

## 9. `POST /api/simulations`

Lance une simulation de perturbation et compare les stratégies.

Corps de la requête :

```json
{
  "network_id": "casablanca",
  "perturbation": "fermeture",
  "route_id": "T1",
  "from_stop_id": "62",
  "to_stop_id": "61",
  "start": "17:00",
  "end": "20:00",
  "demand_factor": 1.0,
  "strategies": ["A", "B", "C"]
}
```

- `perturbation` : `"fermeture"`, `"retard"` ou `"hausse_demande"`.
- `demand_factor` : multiplicateur de la demande (1.0 = normal, 1.5 = +50 %).
- Stratégies : **A** = aucune intervention, **B** = réorientation des voyageurs, **C** = réorientation + hausse des fréquences.

Réponse :

```json
{
  "scenario_id": "sim-3f9a1c20",
  "request": { "...": "la demande ci-dessus" },
  "is_example": true,
  "stop_names": { "62": "Place Mohammed V", "61": "Croisement Abd El Moumen", "98": "Anoual" },
  "affected_stops": ["62", "50", "52", "44", "31", "61"],
  "results": [
    { "strategy": "A", "label": "Aucune intervention", "extra_minutes_avg": 18.0, "affected_trips": 4200, "saturated_stops": ["61", "98"], "max_load_ratio": 1.35 },
    { "strategy": "B", "label": "Réorientation", "extra_minutes_avg": 13.0, "affected_trips": 4200, "saturated_stops": ["98"], "max_load_ratio": 1.10 },
    { "strategy": "C", "label": "Réorientation + fréquences", "extra_minutes_avg": 6.0, "affected_trips": 4200, "saturated_stops": [], "max_load_ratio": 0.92 }
  ],
  "recommended": "C"
}
```

`is_example` vaut `true` tant que `simulation/scenarios.py` n'est pas écrit : le front doit alors l'afficher. Le moteur remplit seulement `affected_stops`, `results` et `recommended`, l'API ajoute le reste.

Erreurs : `404` si le réseau ou le tronçon n'existe pas sur cette ligne, `422` si une valeur est invalide.

`max_load_ratio` = charge / capacité sur l'arc le plus chargé (au-dessus de 1, c'est saturé).

## 10. `POST /api/agent/chat`

Discussion avec l'agent IA de l'opérateur. Le front renvoie tout l'historique à chaque fois.

```json
{
  "messages": [
    { "role": "user", "content": "Si on ferme T1 entre Place Mohammed V et Croisement Abd El Moumen vendredi de 17h à 20h, que faire ?" }
  ]
}
```

Réponse :

```json
{
  "reply": "J'ai simulé trois stratégies. La stratégie C limite le retard moyen à 6 minutes…",
  "tools_used": ["simuler_perturbation"],
  "proposed_plan": { "scenario_id": "sim-3f9a1c20", "strategy": "C" }
}
```

`proposed_plan` vaut `null` si l'agent ne propose rien à valider. L'opérateur valide le plan dans l'interface : **l'IA ne décide jamais seule**.

L'agent utilise l'API Groq avec la clé `GROQ_API_KEY` de `backend/.env`. Sans clé, il répond en **mode exemple**, toujours sur le scénario de démonstration.

Erreurs : `422` si `messages` est vide, `429` si la limite d'utilisation de Groq est atteinte, `502` si la clé est refusée ou si Groq ne répond pas.

## 11. `POST /api/reports`

Signalement d'un voyageur.

```json
{ "network_id": "casablanca", "stop_id": "98", "route_id": "T2", "type": "surcharge", "comment": "Quai bondé" }
```

`type` : `"retard"`, `"incident"` ou `"surcharge"`. `route_id` et `comment` sont facultatifs. Réponse `201` :

```json
{ "id": "rep-0001", "status": "a_verifier", "created_at": "2026-12-22T18:04:00", "network_id": "casablanca", "stop_id": "98", "route_id": "T2", "type": "surcharge", "comment": "Quai bondé" }
```

Erreur : `404` si le réseau est inconnu.

## 12. `GET /api/reports`

Liste des signalements, pour l'opérateur. Filtre optionnel : `?status=` avec `a_verifier`, `confirme` ou `rejete`.

## 13. `GET /api/alerts`

Alertes en cours pour les voyageurs. La liste est **vide** tant que l'opérateur n'a pas validé de plan (route 15). Filtres optionnels : `?network_id=casablanca&stop_id=98`.

```json
[
  {
    "id": "alt-0001",
    "network_id": "casablanca",
    "title": "T1 interrompu entre Place Mohammed V et Croisement Abd El Moumen",
    "message": "De 17:00 à 20:00. Nous vous conseillons de passer par les lignes alternatives, dont la fréquence est renforcée.",
    "routes": ["T1"],
    "stops": ["62", "50", "52", "44", "31", "61"],
    "alternative": "T2 à Croisement Abd El Moumen ; T2 à Anoual (186 m à pied depuis Abdelmoumen) ; T4 à Parc De La Ligue Arabe Terminus (263 m à pied depuis Place Mohammed V)",
    "start": "17:00",
    "end": "20:00"
  }
]
```

## 14. `GET /api/simulations/{scenario_id}`

Relit une simulation déjà lancée (même format que la route 9). Le front l'utilise pour afficher le tableau comparatif quand l'agent propose un plan. `404` si le scénario est inconnu, par exemple après un redémarrage de l'API.

## 15. `POST /api/plans`

**L'opérateur** valide une stratégie, et l'alerte voyageurs est publiée. L'agent IA n'a pas accès à cette route.

```json
{ "scenario_id": "sim-3f9a1c20", "strategy": "C" }
```

Réponse `201` : l'alerte créée (même format que la route 13).

Erreurs : `404` scénario inconnu, `409` plan déjà validé pour ce scénario, `422` stratégie non simulée.
