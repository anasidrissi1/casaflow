"""Routes de consultation du réseau (socle du projet). Responsable : Yassine.

État : données d'EXEMPLE (app/mock_data.py), sauf /map qui lit le GTFS.
TODO (Yassine) : remplacer chaque appel à mock_data par une lecture en base SQLite.
"""
import unicodedata
from datetime import datetime
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query

from app import config, mock_data
from app.schemas import Network, NetworkStats, Route, Schedule, Stop, StopDepartures
from app.services.carte import geojson_reseau

router = APIRouter(prefix="/networks", tags=["Réseau"])


def _verifier_reseau(network_id: str) -> dict:
    if network_id not in config.NETWORKS:
        raise HTTPException(status_code=404, detail=f"Réseau inconnu : {network_id}")
    return config.NETWORKS[network_id]


def _normaliser(texte: str) -> str:
    """Minuscules sans accents, pour une recherche tolérante."""
    sans_accents = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return sans_accents.lower()


@router.get("", response_model=list[Network])
def lister_reseaux():
    return mock_data.NETWORKS


@router.get("/{network_id}/stops", response_model=list[Stop])
def chercher_stations(network_id: str, q: str = "", limit: int = Query(20, ge=1, le=200)):
    _verifier_reseau(network_id)
    recherche = _normaliser(q)
    resultats = [s for s in mock_data.STOPS if recherche in _normaliser(s["name"])]
    return resultats[:limit]


@router.get("/{network_id}/stops/{stop_id}/departures", response_model=StopDepartures)
def prochains_passages(
    network_id: str,
    stop_id: str,
    at: Optional[str] = Query(None, pattern=r"^\d{2}:\d{2}$", description="HH:MM"),
    limit: int = Query(5, ge=1, le=20),
):
    _verifier_reseau(network_id)
    station = next((s for s in mock_data.STOPS if s["stop_id"] == stop_id), None)
    if station is None:
        raise HTTPException(status_code=404, detail=f"Station inconnue : {stop_id}")
    heure = at or datetime.now().strftime("%H:%M")
    return mock_data.departures(stop_id, station["name"], heure)


@router.get("/{network_id}/routes", response_model=list[Route])
def lister_lignes(network_id: str):
    _verifier_reseau(network_id)
    return mock_data.ROUTES


@router.get("/{network_id}/routes/{route_id}/schedule", response_model=Schedule)
def horaires_ligne(
    network_id: str,
    route_id: str,
    direction_id: int = Query(0, ge=0, le=1),
    day: Literal["weekday", "saturday", "sunday"] = "weekday",
):
    _verifier_reseau(network_id)
    if route_id not in {r["route_id"] for r in mock_data.ROUTES}:
        raise HTTPException(status_code=404, detail=f"Ligne inconnue : {route_id}")
    return mock_data.schedule(route_id, direction_id, day)


@router.get("/{network_id}/stats", response_model=NetworkStats)
def statistiques(network_id: str):
    _verifier_reseau(network_id)
    return mock_data.stats(network_id)


@router.get("/{network_id}/map")
def carte(network_id: str):
    """GeoJSON du réseau : lignes (LineString) et arrêts (Point)."""
    reseau = _verifier_reseau(network_id)
    return geojson_reseau(reseau["gtfs_zip"])
