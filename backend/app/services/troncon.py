"""Informations sur un tronçon de ligne, lues dans le GTFS et dans correspondances.csv.

Version PROVISOIRE, comme services/carte.py : à remplacer par la base SQLite (Yassine).
"""
import csv
import zipfile
from functools import lru_cache
from pathlib import Path

from app import config
from app.services.carte import _lire


@lru_cache(maxsize=8)
def _charger(gtfs_zip: Path) -> tuple[dict[str, str], dict[str, list[list[str]]]]:
    """Renvoie ({stop_id: nom}, {route_id: [liste ordonnée des arrêts de chaque voyage]})."""
    with zipfile.ZipFile(gtfs_zip) as z:
        noms = {s["stop_id"]: s["stop_name"] for s in _lire(z, "stops.txt")}
        ligne_du_voyage = {t["trip_id"]: t["route_id"] for t in _lire(z, "trips.txt")}
        horaires = _lire(z, "stop_times.txt")
    voyages: dict[str, list[tuple[int, str]]] = {}
    for h in horaires:
        voyages.setdefault(h["trip_id"], []).append((int(h["stop_sequence"]), h["stop_id"]))
    lignes: dict[str, list[list[str]]] = {}
    for trip_id, arrets in voyages.items():
        lignes.setdefault(ligne_du_voyage[trip_id], []).append([stop_id for _, stop_id in sorted(arrets)])
    return noms, lignes


def noms_stations(network_id: str) -> dict[str, str]:
    return _charger(config.NETWORKS[network_id]["gtfs_zip"])[0]


def stations_du_troncon(network_id: str, route_id: str, from_stop_id: str, to_stop_id: str) -> list[str]:
    """Stations de la ligne entre les deux arrêts inclus. Liste vide si le tronçon n'existe pas."""
    _, lignes = _charger(config.NETWORKS[network_id]["gtfs_zip"])
    for arrets in lignes.get(route_id, []):
        if from_stop_id in arrets and to_stop_id in arrets:
            debut, fin = arrets.index(from_stop_id), arrets.index(to_stop_id)
            if debut <= fin:
                return arrets[debut:fin + 1]
            return arrets[fin:debut + 1][::-1]
    return []


def alternatives(network_id: str, route_id: str, stops: list[str]) -> list[str]:
    """Autres lignes accessibles depuis ces stations : sur place ou à pied (moins de 400 m)."""
    noms, lignes = _charger(config.NETWORKS[network_id]["gtfs_zip"])
    textes = []
    for stop_id in stops:
        for autre, voyages in sorted(lignes.items()):
            if autre != route_id and any(stop_id in arrets for arrets in voyages):
                textes.append(f"{autre} à {noms[stop_id]}")

    fichier = config.DATA_DIR / "extra" / network_id / "correspondances.csv"
    if fichier.exists():
        with fichier.open(encoding="utf-8") as f:
            for c in csv.DictReader(f):
                for ici, la in (("from", "to"), ("to", "from")):
                    if c[f"{ici}_stop_id"] in stops and route_id in c[f"{ici}_lines"].split("+"):
                        textes.append(
                            f"{c[f'{la}_lines']} à {c[f'{la}_stop_name']} "
                            f"({c['distance_m']} m à pied depuis {c[f'{ici}_stop_name']})"
                        )
    return list(dict.fromkeys(textes))
