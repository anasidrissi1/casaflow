"""Signalements et alertes voyageurs. Responsable : Yassine.

État : stockage EN MÉMOIRE (perdu au redémarrage) et alertes d'exemple.
TODO (Yassine) : enregistrer en base SQLite (tables reports et alerts).
"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi import status as http_status

from app import config, mock_data
from app.schemas import Alert, Report, ReportCreate

router = APIRouter(tags=["Voyageurs"])

_signalements: list[dict] = []


@router.post("/reports", response_model=Report, status_code=http_status.HTTP_201_CREATED)
def creer_signalement(signalement: ReportCreate):
    if signalement.network_id not in config.NETWORKS:
        raise HTTPException(status_code=404, detail=f"Réseau inconnu : {signalement.network_id}")
    nouveau = {
        **signalement.model_dump(),
        "id": f"rep-{len(_signalements) + 1:04d}",
        "status": "a_verifier",
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    _signalements.append(nouveau)
    return nouveau


@router.get("/reports", response_model=list[Report])
def lister_signalements(status: Optional[str] = None):
    return [s for s in _signalements if status is None or s["status"] == status]


@router.get("/alerts", response_model=list[Alert])
def lister_alertes(network_id: Optional[str] = None, stop_id: Optional[str] = None):
    alertes = mock_data.ALERTS
    if stop_id:
        alertes = [a for a in alertes if stop_id in a["stops"]]
    return alertes
