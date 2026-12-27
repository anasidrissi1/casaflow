"""Point d'entrée de l'API CasaFlow.

Lancer depuis le dossier backend/ :
    .venv\\Scripts\\uvicorn app.main:app --reload
Documentation interactive : http://localhost:8000/docs
"""
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import config
from app.routers import agent, plans, reseaux, simulations, voyageurs
from app.schemas import Health

app = FastAPI(
    title="CasaFlow API",
    version=config.VERSION,
    description="Jumeau numérique et aide à la décision pour les réseaux de transport. Contrat : docs/api.md",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

api = APIRouter(prefix="/api")


@api.get("/health", response_model=Health, tags=["Système"])
def health():
    return {"status": "ok", "version": config.VERSION}


api.include_router(reseaux.router)
api.include_router(simulations.router)
api.include_router(plans.router)
api.include_router(agent.router)
api.include_router(voyageurs.router)

app.include_router(api)
