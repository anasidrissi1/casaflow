# Modèle de données

**Responsable : Yassine.** À compléter au fur et à mesure.

## Principe

Chaque réseau GTFS (Casablanca, Paris…) est importé dans **les mêmes tables**. Chaque ligne de chaque table porte un `network_id`. C'est ce qui permet d'ajouter une ville sans changer le code.

```
GTFS (zip)  ──►  scripts/import_gtfs.py  ──►  SQLite (backend/casaflow.db)  ──►  API
                 (validation, recalage
                  des dates, nettoyage)
```

## Tables

Les clés primaires sont composées, par exemple `(network_id, stop_id)`, parce que deux réseaux peuvent avoir le même `stop_id`.

| Table | Colonnes principales | Source |
|---|---|---|
| `networks` | `network_id`, `name`, `city`, `timezone`, `imported_at` | saisi à l'import |
| `stops` | `network_id`, `stop_id`, `name`, `lat`, `lon` | `stops.txt` |
| `routes` | `network_id`, `route_id`, `short_name`, `long_name`, `mode` (`tram`/`bus`), `color` | `routes.txt` |
| `trips` | `network_id`, `trip_id`, `route_id`, `service_id`, `direction_id`, `headsign`, `shape_id` | `trips.txt` |
| `stop_times` | `network_id`, `trip_id`, `stop_sequence`, `stop_id`, `arrival_time`, `departure_time` | `stop_times.txt` |
| `frequencies` | `network_id`, `trip_id`, `start_time`, `end_time`, `headway_secs` | `frequencies.txt` |
| `calendar` | `network_id`, `service_id`, `monday`…`sunday`, `start_date`, `end_date` | `calendar.txt` (dates recalées) |
| `shapes` | `network_id`, `shape_id`, `seq`, `lat`, `lon` | `shapes.txt` |

## Tables ajoutées par CasaFlow (hors GTFS)

| Table | Colonnes | Source |
|---|---|---|
| `transfers_walk` | `network_id`, `from_stop_id`, `to_stop_id`, `distance_m`, `walk_s` | `data/extra/<réseau>/correspondances.csv` |
| `capacities` | `network_id`, `route_id`, `vehicle_type`, `capacity`, `vehicles_available` | `data/extra/<réseau>/capacites.csv` |
| `reports` | `id`, `network_id`, `stop_id`, `route_id`, `type`, `comment`, `status`, `created_at` | API voyageurs |
| `alerts` | `id`, `network_id`, `title`, `message`, `routes`, `stops`, `alternative`, `start`, `end` | décision de l'opérateur |

## Particularités du GTFS de Casablanca

Voir `data/raw/casablanca/README.md`. En résumé :

- les horaires sont **à fréquences** : un voyage modèle par ligne, direction et type de jour, et `frequencies.txt` donne l'intervalle ;
- le calendrier est expiré : il faut le **recaler** à l'import ;
- il n'y a pas de `transfers.txt` : les correspondances à pied sont dans `data/extra/casablanca/correspondances.csv`.
