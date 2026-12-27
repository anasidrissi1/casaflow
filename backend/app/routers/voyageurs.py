"""Signalements et alertes voyageurs. Responsable : Yassine.

État : stockage EN MÉMOIRE (perdu au redémarrage).
Une alerte apparaît quand l'opérateur valide un plan (POST /api/plans).
TODO (Yassine) : enregistrer en base SQLite (tables reports et alerts).
"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi import status as http_status

from app import config
from app.schemas import Alert, Report, ReportCreate
from app.services import alertes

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
    return alertes.lister(network_id, stop_id)
