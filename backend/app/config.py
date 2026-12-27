"""Configuration de l'API, lue depuis les variables d'environnement et backend/.env."""
import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")

VERSION = "0.1.0"

DATA_DIR = Path(os.getenv("CASAFLOW_DATA_DIR", str(ROOT_DIR / "data")))
DB_PATH = Path(os.getenv("CASAFLOW_DB_PATH", str(BACKEND_DIR / "casaflow.db")))
CORS_ORIGINS = os.getenv("CASAFLOW_CORS_ORIGINS", "http://localhost:5173").split(",")

# Agent IA : la clé reste côté serveur, jamais dans le front.
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("CASAFLOW_GROQ_MODEL", "openai/gpt-oss-120b")

# Réseaux connus. Pour ajouter une ville : une entrée ici + son GTFS dans data/raw/<id>/.
NETWORKS = {
    "casablanca": {
        "name": "Casa Tramway & Busway",
        "city": "Casablanca",
        "timezone": "Africa/Casablanca",
        "gtfs_zip": DATA_DIR / "raw" / "casablanca" / "gtfs-tramway.zip",
    },
}
