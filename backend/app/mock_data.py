"""Données d'EXEMPLE renvoyées par l'API tant que les vraies fonctions ne sont pas écrites.

Elles utilisent de vrais identifiants du GTFS de Casablanca, pour que le front
puisse travailler dès maintenant. Chaque responsable remplace l'appel à ce
module par son vrai code, puis passe la route à « réel » dans docs/api.md.
"""

NETWORKS = [
    {"id": "casablanca", "name": "Casa Tramway & Busway", "city": "Casablanca", "nb_routes": 6, "nb_stops": 154},
]

STOPS = [
    {"stop_id": "62", "name": "Place Mohammed V", "lat": 33.589746, "lon": -7.619919, "routes": ["T1"]},
    {"stop_id": "31", "name": "Abdelmoumen", "lat": 33.570892, "lon": -7.62597, "routes": ["T1"]},
    {"stop_id": "61", "name": "Croisement Abd El Moumen", "lat": 33.56967, "lon": -7.62602, "routes": ["T1", "T2"]},
    {"stop_id": "98", "name": "Anoual", "lat": 33.569419, "lon": -7.625025, "routes": ["T2"]},
    {"stop_id": "190", "name": "Parc De La Ligue Arabe Terminus", "lat": 33.587935, "lon": -7.621748, "routes": ["T4"]},
]

ROUTES = [
    {"route_id": "T1", "short_name": "T1", "long_name": "Sidi Moumen-Lissasfa", "mode": "tram", "color": "#EF7C00"},
    {"route_id": "T2", "short_name": "T2", "long_name": "Bernoussi-Ain Diab", "mode": "tram", "color": "#FCE100"},
    {"route_id": "T3", "short_name": "T3", "long_name": "Casa Port-Hay Al Wahda", "mode": "tram", "color": "#A8677D"},
    {"route_id": "T4", "short_name": "T4", "long_name": "Parc de la ligue arabe-Mohammed Erradi", "mode": "tram", "color": "#5693C1"},
    {"route_id": "BW1", "short_name": "BW1", "long_name": "Omar AL Khayam-Salmia 2", "mode": "bus", "color": "#05780F"},
    {"route_id": "BW2", "short_name": "BW2", "long_name": "Ouled Azzouz-Oulmes", "mode": "bus", "color": "#50DC64"},
]


def departures(stop_id: str, stop_name: str, at: str) -> dict:
    return {
        "stop_id": stop_id,
        "stop_name": stop_name,
        "at": at,
        "departures": [
            {"route_id": "T2", "route_short_name": "T2", "direction_id": 0, "headsign": "Ain Diab Plage Terminus", "time": "18:03", "in_minutes": 3},
            {"route_id": "T2", "route_short_name": "T2", "direction_id": 1, "headsign": "Sidi Bernoussi Terminus", "time": "18:05", "in_minutes": 5},
        ],
    }


def schedule(route_id: str, direction_id: int, day: str) -> dict:
    return {
        "route_id": route_id,
        "direction_id": direction_id,
        "headsign": "Lissasfa Terminus",
        "day": day,
        "stops": [
            {"stop_id": "66", "name": "Sidi Moumen Terminus", "minutes_from_start": 0},
            {"stop_id": "62", "name": "Place Mohammed V", "minutes_from_start": 22},
            {"stop_id": "61", "name": "Croisement Abd El Moumen", "minutes_from_start": 27},
            {"stop_id": "99", "name": "Lissasfa Terminus", "minutes_from_start": 37},
        ],
        "frequencies": [
            {"start": "07:42", "end": "09:57", "headway_min": 5},
            {"start": "09:57", "end": "12:24", "headway_min": 7},
            {"start": "16:16", "end": "18:17", "headway_min": 5},
        ],
    }


def stats(network_id: str) -> dict:
    return {
        "network_id": network_id,
        "nb_routes": 6,
        "nb_stops": 154,
        "departures_per_hour": [
            {"route_id": "T1", "hour": h, "departures": d}
            for h, d in [(7, 6), (8, 12), (9, 12), (10, 9), (17, 12), (18, 9), (19, 9)]
        ],
    }


def simulation(request: dict) -> dict:
    return {
        "scenario_id": "sim-exemple",
        "affected_stops": ["62", "50", "52", "44", "31", "61"],
        "results": [
            {"strategy": "A", "label": "Aucune intervention", "extra_minutes_avg": 18.0, "affected_trips": 4200, "saturated_stops": ["61", "98"], "max_load_ratio": 1.35},
            {"strategy": "B", "label": "Réorientation", "extra_minutes_avg": 13.0, "affected_trips": 4200, "saturated_stops": ["98"], "max_load_ratio": 1.10},
            {"strategy": "C", "label": "Réorientation + fréquences", "extra_minutes_avg": 6.0, "affected_trips": 4200, "saturated_stops": [], "max_load_ratio": 0.92},
        ],
        "recommended": "C",
    }


ALERTS = [
    {
        "id": "alt-exemple",
        "title": "T1 interrompu entre Place Mohammed V et Croisement Abd El Moumen",
        "message": "De 17h à 20h. Fréquences renforcées sur T2 et T4.",
        "routes": ["T1"],
        "stops": ["62", "50", "52", "44", "31", "61"],
        "alternative": "Marcher jusqu'à Parc de la Ligue Arabe (T4) ou prendre T2 à Anoual.",
        "start": "17:00",
        "end": "20:00",
    }
]
