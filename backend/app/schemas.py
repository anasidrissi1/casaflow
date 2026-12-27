"""Formats des données échangées par l'API.

Ces modèles DOIVENT correspondre à docs/api.md et à frontend/src/api/types.ts.
"""
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class Health(BaseModel):
    status: str
    version: str


# --- Réseau -----------------------------------------------------------------

class Network(BaseModel):
    id: str
    name: str
    city: str
    nb_routes: int
    nb_stops: int


class Stop(BaseModel):
    stop_id: str
    name: str
    lat: float
    lon: float
    routes: list[str]


class Departure(BaseModel):
    route_id: str
    route_short_name: str
    direction_id: int
    headsign: str
    time: str = Field(description="HH:MM")
    in_minutes: int


class StopDepartures(BaseModel):
    stop_id: str
    stop_name: str
    at: str
    departures: list[Departure]


class Route(BaseModel):
    route_id: str
    short_name: str
    long_name: str
    mode: Literal["tram", "bus"]
    color: str


class ScheduleStop(BaseModel):
    stop_id: str
    name: str
    minutes_from_start: int


class Frequency(BaseModel):
    start: str
    end: str
    headway_min: int


class Schedule(BaseModel):
    route_id: str
    direction_id: int
    headsign: str
    day: Literal["weekday", "saturday", "sunday"]
    stops: list[ScheduleStop]
    frequencies: list[Frequency]


class HourlyDepartures(BaseModel):
    route_id: str
    hour: int
    departures: int


class NetworkStats(BaseModel):
    network_id: str
    nb_routes: int
    nb_stops: int
    departures_per_hour: list[HourlyDepartures]


# --- Simulation -------------------------------------------------------------

Perturbation = Literal["fermeture", "retard", "hausse_demande"]
Strategy = Literal["A", "B", "C"]
HEURE = r"^([01]\d|2[0-3]):[0-5]\d$"


class SimulationRequest(BaseModel):
    network_id: str = "casablanca"
    perturbation: Perturbation = "fermeture"
    route_id: str = "T1"
    from_stop_id: str = "62"
    to_stop_id: str = "61"
    start: str = Field("17:00", pattern=HEURE)
    end: str = Field("20:00", pattern=HEURE)
    demand_factor: float = Field(1.0, gt=0)
    strategies: list[Strategy] = Field(["A", "B", "C"], min_length=1)


class StrategyResult(BaseModel):
    strategy: Strategy
    label: str
    extra_minutes_avg: float
    affected_trips: int
    saturated_stops: list[str]
    max_load_ratio: float


class SimulationResult(BaseModel):
    affected_stops: list[str]
    results: list[StrategyResult]
    recommended: Strategy
    # Champs remplis par app/services/simulations.py, pas par le moteur de simulation :
    scenario_id: str = ""
    request: Optional[SimulationRequest] = None
    stop_names: dict[str, str] = {}
    is_example: bool = Field(False, description="True tant que les chiffres sont des exemples")


class PlanCreate(BaseModel):
    scenario_id: str
    strategy: Strategy


# --- Agent IA ---------------------------------------------------------------

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1)


class ChatReply(BaseModel):
    reply: str
    tools_used: list[str]
    proposed_plan: Optional[dict[str, Any]] = None


# --- Voyageurs --------------------------------------------------------------

ReportType = Literal["retard", "incident", "surcharge"]


class ReportCreate(BaseModel):
    network_id: str
    stop_id: str
    route_id: Optional[str] = None
    type: ReportType
    comment: str = ""


class Report(ReportCreate):
    id: str
    status: Literal["a_verifier", "confirme", "rejete"]
    created_at: str


class Alert(BaseModel):
    id: str
    network_id: str
    title: str
    message: str
    routes: list[str]
    stops: list[str]
    alternative: str
    start: str
    end: str
