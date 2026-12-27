# CasaFlow

**Jumeau numérique et aide à la décision pour les réseaux de transport.** Premier cas d'usage : le tramway et le Busway de Casablanca.

Projet universitaire d'ingénierie informatique. Équipe : **Anas** (coordination, agent IA), **Yassine** (données GTFS, API), **Riyadh** (jumeau numérique, simulation), **Salma** (application React).

> Le document de cadrage complet est dans [`docs/CasaFlow_Cadrage_Projet.pdf`](docs/CasaFlow_Cadrage_Projet.pdf).

## Structure du dépôt

```
casaflow/
├── docs/                    Documentation de l'équipe
│   ├── api.md               ★ Contrat d'API : la référence entre back et front
│   ├── donnees.md           Modèle de données (tables, network_id)
│   ├── hypotheses.md        Hypothèses de simulation (capacités, demande…)
│   ├── conventions.md       Règles Git, revue de code, qui fait quoi
│   └── demo.md              Script de la démonstration
│
├── data/
│   ├── raw/casablanca/      GTFS officiel téléchargé (ne jamais modifier) + README
│   └── extra/casablanca/    Fichiers ajoutés par nous : correspondances, capacités
│
├── backend/                 API Python (FastAPI)
│   ├── app/
│   │   ├── main.py          Démarrage de l'API
│   │   ├── config.py        Configuration (réseaux, chemins, clé API)
│   │   ├── schemas.py       Formats des données (= docs/api.md)
│   │   ├── mock_data.py     Données d'exemple, à remplacer peu à peu
│   │   ├── routers/         Routes : reseaux, simulations, plans, agent, voyageurs
│   │   └── services/        Logique partagée (ex. carte GeoJSON)
│   ├── scripts/             Import GTFS → base SQLite            (Yassine)
│   ├── simulation/          Graphe, demande, scénarios            (Riyadh)
│   ├── agent/               Agent IA et ses outils                (Anas)
│   └── tests/               Tests automatiques de l'API
│
└── frontend/                Application React (TypeScript, Vite)
    └── src/
        ├── api/             client.ts (appels) + types.ts (= schemas.py)
        ├── components/      Layout, CarteReseau, ComparaisonStrategies…
        ├── pages/           Accueil, Recherche, Station, Lignes, Favoris,
        │                    TableauDeBord, Voyageur, Operateur
        ├── hooks/           useApi (chargement + erreurs)
        └── lib/             Configuration de MapLibre
```

## Ce qui marche déjà

- **Carte réelle** du réseau (6 lignes, 154 arrêts), lue directement dans le GTFS.
- **Toutes les routes du contrat d'API répondent**, avec des **données d'exemple** au bon format. Le front peut donc avancer sans attendre le back.
- Pages Recherche, Station, Lignes, Tableau de bord, Voyageur et Opérateur branchées sur l'API.
- Agent IA : en **mode exemple** sans clé, et avec une vraie boucle d'appel d'outils dès qu'une clé est configurée.
- **Parcours opérateur complet** : question à l'agent, tableau comparatif A/B/C, carte de saturation, validation du plan, puis alerte dans l'espace voyageur.
- **30 tests** automatiques de l'API.

Chaque page ou fonction pas encore terminée indique son responsable et ses tâches (encadré « En construction » ou `TODO`).

## Installation (une seule fois)

Prérequis : **Git**, **Python 3.12+**, **Node.js 20.19+ ou 22.12+**.

> ⚠️ Clonez le dépôt **hors de OneDrive**, par exemple dans `C:\dev`. OneDrive synchronise mal les dossiers `node_modules` et `.venv`.

```powershell
git clone https://github.com/anasidrissi1/casaflow.git
cd casaflow
```

**Backend :**

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
copy .env.example .env
cd ..
```

Sur Mac ou Linux, remplacez `.venv\Scripts\python` par `.venv/bin/python` et `copy` par `cp`.

**Frontend :**

```powershell
cd frontend
npm install
cd ..
```

## Lancer l'application

Il faut **deux terminaux**.

**Terminal 1 : l'API**

```powershell
cd backend
.venv\Scripts\uvicorn app.main:app --reload
```

→ Documentation interactive : http://localhost:8000/docs

**Terminal 2 : le site**

```powershell
cd frontend
npm run dev
```

→ Application : http://localhost:5173

## Commandes utiles

| Action | Commande (depuis le dossier indiqué) |
|---|---|
| Lancer les tests de l'API | `backend` → `.venv\Scripts\python -m pytest` |
| Vérifier les types du front | `frontend` → `npm run typecheck` |
| Construire le front pour la production | `frontend` → `npm run build` |
| Importer un GTFS (quand le script sera prêt) | `backend` → `.venv\Scripts\python -m scripts.import_gtfs --network casablanca --zip ..\data\raw\casablanca\gtfs-tramway.zip` |

## Agent IA (API Groq)

1. Créez une clé sur https://console.groq.com/keys (offre gratuite, avec un nombre de requêtes limité : voir https://console.groq.com/settings/limits).
2. Copiez `backend/.env.example` en `backend/.env` et collez-y la clé : `GROQ_API_KEY=...`
3. Relancez l'API. Sans clé, l'agent répond en mode exemple.

**Ne commitez jamais `backend/.env`** : il est déjà dans le `.gitignore`.

## Travailler ensemble

Lisez [`docs/conventions.md`](docs/conventions.md). En bref : une branche par tâche, une pull request relue par un autre membre, jamais de push direct sur `main`, et `docs/api.md` mis à jour avant toute modification d'une route.

## Données

GTFS tramway + Busway de Casablanca, issu du projet communautaire [CasaTransport-GTFS](https://github.com/SpaghettDev/CasaTransport-GTFS) (licence Apache 2.0) et référencé sur la [Mobility Database](https://mobilitydatabase.org/feeds/gtfs/mdb-3462). Ses particularités (horaires par fréquences, calendrier expiré, pas de correspondances) sont détaillées dans [`data/raw/casablanca/README.md`](data/raw/casablanca/README.md). La fréquentation utilisée par la simulation est **simulée** : voir [`docs/hypotheses.md`](docs/hypotheses.md).
