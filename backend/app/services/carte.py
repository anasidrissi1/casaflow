"""Construit le GeoJSON du réseau (lignes + arrêts) directement depuis le zip GTFS.

Version PROVISOIRE : elle lit le zip à chaque démarrage. Quand la base SQLite
existera (scripts/import_gtfs.py), Yassine la remplacera par une lecture en base.
"""
import csv
import io
import zipfile
from functools import lru_cache
from pathlib import Path


def _lire(z: zipfile.ZipFile, nom: str) -> list[dict]:
    with z.open(nom) as f:
        return list(csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig")))


@lru_cache(maxsize=8)
def geojson_reseau(gtfs_zip: Path) -> dict:
    with zipfile.ZipFile(gtfs_zip) as z:
        routes = {r["route_id"]: r for r in _lire(z, "routes.txt")}
        trips = _lire(z, "trips.txt")
        shapes: dict[str, list[tuple[int, float, float]]] = {}
        for p in _lire(z, "shapes.txt"):
            shapes.setdefault(p["shape_id"], []).append(
                (int(p["shape_pt_sequence"]), float(p["shape_pt_lon"]), float(p["shape_pt_lat"]))
            )
        stops = _lire(z, "stops.txt")

    features = []
    vus = set()
    for t in trips:
        shape_id = t.get("shape_id")
        if not shape_id or shape_id in vus or shape_id not in shapes:
            continue
        vus.add(shape_id)
        route = routes[t["route_id"]]
        points = [[lon, lat] for _, lon, lat in sorted(shapes[shape_id])]
        features.append({
            "type": "Feature",
            "geometry": {"type": "LineString", "coordinates": points},
            "properties": {
                "kind": "route",
                "route_id": route["route_id"],
                "direction_id": int(t.get("direction_id") or 0),
                "color": "#" + route.get("route_color", "888888").upper(),
            },
        })
    for s in stops:
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [float(s["stop_lon"]), float(s["stop_lat"])]},
            "properties": {"kind": "stop", "stop_id": s["stop_id"], "name": s["stop_name"]},
        })
    return {"type": "FeatureCollection", "features": features}
