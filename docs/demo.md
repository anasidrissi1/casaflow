# Script de la démo : fermeture Mohammed V – Anoual

Durée visée : 5 minutes. **Responsable : Anas.**

## Avant de commencer

1. Lancer l'API et le site (voir le README), puis ouvrir http://localhost:5173.
2. **Redémarrer l'API juste avant de passer** : les alertes sont en mémoire, on repart donc de zéro.
3. Vérifier que l'espace voyageur affiche « Aucune alerte en cours ».
4. Vérifier la connexion internet : le fond de carte (et l'agent, avec une clé) en a besoin.
5. Ne pas épuiser la limite Groq en répétant : une question consomme plusieurs requêtes (voir https://console.groq.com/settings/limits).

## Déroulé

| # | Écran | Ce qu'on fait | Ce qu'on dit |
|---|---|---|---|
| 1 | Carte | Montrer les 6 lignes et le secteur Place Mohammed V | « Voici le réseau réel de Casablanca, lu dans un GTFS. » |
| 2 | Recherche | Taper « anoual », ouvrir la station | « C'est le socle : consulter le réseau. » |
| 3 | Espace voyageur | Montrer qu'il n'y a aucune alerte | « Pour l'instant, tout va bien. » |
| 4 | Espace opérateur | Envoyer la question déjà écrite | « Et si on ferme T1 vendredi de 17h à 20h ? » |
| 5 | Espace opérateur | Commenter le tableau A / B / C, puis choisir A et C pour voir la saturation changer sur la carte | « L'IA ne calcule rien : elle lance notre simulation et explique le résultat. » |
| 6 | Espace opérateur | Cliquer sur « Valider le plan » | « L'IA propose, l'opérateur décide. » |
| 7 | Espace voyageur | Montrer l'alerte et les alternatives | « Le voyageur est prévenu, avec un autre itinéraire. » |

## À ne pas dire tant que ce n'est pas vrai

- Les chiffres 18, 13 et 6 minutes sont des **exemples**. Tant que le bandeau « Chiffres d'exemple » est affiché, ne pas les présenter comme un résultat de simulation.
- Sans clé API, l'agent répond **toujours** sur ce scénario. Ne pas dire qu'il a compris la question.
- La fréquentation restera **simulée**, même avec le vrai moteur (voir `hypotheses.md`).

## Questions probables du jury

- **D'où viennent les données ?** D'un GTFS communautaire du tramway et du Busway, pas d'une source officielle de l'opérateur.
- **L'IA peut-elle fermer une ligne toute seule ?** Non. Elle n'a aucun outil pour valider un plan : seul le bouton de l'opérateur le fait. Un test automatique le vérifie.
- **Et pour une autre ville ?** Même modèle de données, avec un `network_id` par réseau.

## Si quelque chose tombe en panne

- **L'agent ne répond pas** (réseau, quota) : vider `GROQ_API_KEY` dans `backend/.env` et relancer l'API. Le mode exemple prend le relais.
- **Le fond de carte ne s'affiche pas** : passer directement à l'étape 4.
- Garder une **capture vidéo** de la démo complète sur l'ordinateur.
