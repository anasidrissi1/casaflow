# Règles de travail de l'équipe

## Qui est responsable de quoi

| Dossier | Responsable | Contenu |
|---|---|---|
| `docs/api.md` | Anas + Yassine | Contrat d'API (à mettre à jour avant de changer une route) |
| `data/` | Yassine | GTFS bruts (ne jamais modifier) et fichiers complémentaires |
| `backend/app/` | Yassine | API FastAPI : routes, schémas, accès aux données |
| `backend/scripts/` | Yassine | Import GTFS |
| `backend/simulation/` | Riyadh | Graphe, demande, scénarios |
| `backend/agent/` | Anas | Agent IA et ses outils |
| `frontend/` | Salma | Application React (Anas pour la page Opérateur) |
| `docs/hypotheses.md` | Riyadh | Hypothèses de simulation |

On peut toucher au dossier d'un autre, mais **en le prévenant** et via une pull request qu'il relit.

## Git : le cycle d'une tâche

1. Mettre `main` à jour :
   ```
   git switch main
   git pull
   ```
2. Créer une branche pour la tâche :
   ```
   git switch -c feature/recherche-stations
   ```
   Préfixes : `feature/` (nouveauté), `fix/` (correction), `docs/` (documentation).
3. Faire des commits petits et clairs :
   ```
   git add .
   git commit -m "Ajoute la recherche de stations par nom"
   ```
4. Pousser la branche :
   ```
   git push -u origin feature/recherche-stations
   ```
5. Sur GitHub, ouvrir une **pull request** vers `main`. Le modèle de description s'affiche tout seul.
6. **Un autre membre relit et approuve**, puis on fusionne. On ne pousse jamais directement sur `main`.

## Messages de commit

- En français, à l'impératif présent : « Ajoute… », « Corrige… », « Met à jour… ».
- Une seule idée par commit.

## Code

- **Python :** fonctions et variables en `snake_case`, une docstring courte par fonction publique.
- **TypeScript :** composants en `PascalCase` (`CarteReseau.tsx`), fonctions en `camelCase`.
- Les types partagés du front sont dans `frontend/src/api/types.ts`. Ils **doivent correspondre** à `backend/app/schemas.py`.
- **Jamais de clé API ni de mot de passe dans le code.** Les secrets vont dans `backend/.env`, qui n'est pas versionné.

## Réunions

- Point de 15 minutes deux fois par semaine : ce que j'ai fait, ce que je fais, ce qui me bloque.
- Le tableau GitHub Projects est la référence de qui fait quoi.
