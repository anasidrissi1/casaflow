# GTFS Casablanca : tramway + Busway

- **Fichier :** `gtfs-tramway.zip` (56 Ko), téléchargé le 21/12/2026
- **Source :** https://raw.githubusercontent.com/SpaghettDev/CasaTransport-GTFS/master/gtfs-tramway/gtfs-tramway.zip
- **Fiche :** https://mobilitydatabase.org/feeds/gtfs/mdb-3462 (flux communautaire, outil sous licence Apache 2.0)
- **Ne pas modifier ce fichier.** Les corrections (dates, capacités) se font dans le script d'import.

## Contenu

| Fichier | Lignes | Remarque |
|---|---|---|
| agency.txt | 2 | Casatramway (id 3), Casabusway (id 1) |
| routes.txt | 6 | T1, T2, T3, T4 (tram, `route_type` 0), BW1, BW2 (bus, `route_type` 3), avec leurs couleurs |
| stops.txt | 154 | UTF-8, pas de `parent_station` |
| trips.txt | 36 | **1 voyage modèle** par ligne × direction × type de jour |
| stop_times.txt | 906 | Horaires du voyage modèle |
| frequencies.txt | 231 | **Intervalle de passage par tranche horaire** (ex. T1 en semaine : 5 min de 7h42 à 9h57 et de 16h16 à 18h17) |
| shapes.txt | 4 333 | Tracés des lignes pour la carte |
| calendar.txt | 3 | SVC_WEEKDAY, SVC_SATURDAY, SVC_SUNDAY_HOLIDAY, **du 31/05/2026 au 30/06/2026** |
| calendar_dates.txt | 204 | Jours fériés du 01/01/2026 au 27/12/2026 |

## À savoir pour le code

1. **Les horaires sont basés sur les fréquences**, pas sur une liste de départs. Pour les « prochains passages », il faut générer les départs à partir de `frequencies.txt` + des temps du voyage modèle dans `stop_times.txt`. C'est aussi parfait pour la simulation : changer une fréquence = changer `headway_secs`.
2. **Le calendrier est déjà expiré** (`calendar.txt` s'arrête au 30/06/2026). Le script d'import doit recaler `start_date` / `end_date` sur nos dates.
3. **Pas de `transfers.txt`.** Une seule station est partagée par deux lignes : **Croisement Abd El Moumen (stop_id 61, T1 + T2)**. Les autres correspondances sont des arrêts proches à pied, à créer nous-mêmes (voir ci-dessous).
4. **Pas de capacités** : à ajouter dans `data/extra/casablanca/capacites.csv` (hypothèses de Riyadh).
5. **Temps entre arrêts = 1 minute partout** dans `stop_times.txt` (T1 : 37 min de Sidi Moumen à Lissasfa). C'est une approximation : voir `docs/hypotheses.md`.
6. **Certains arrêts ont un `stop_id` par direction** (par exemple Omar El Khayam Terminus : 111 et 112).

## Correspondances à pied probables (moins de 400 m)

| Ligne A | Ligne B | Distance |
|---|---|---|
| Ibn Tachfine (T1) | Mdakra (T2) | 71 m |
| Abdelmoumen (T1) | Anoual (T2) | 186 m |
| Place Mohammed V (T1) | Parc de la Ligue Arabe Terminus (T4) | 263 m |
| Mohamed Diouri (T1) | Mohammed Smiha (T3) | 157 m |
| Okba Ibn Nafii (T1) | Moulay Rachid (T4) | 224 m |
| Laymoune (T1) | Omar El Khayam Terminus (BW1) | 53 m |
| Derb Milan (T2) | Hay Tissir (T4) | 44 m |
| Derb Sultan (T2) | Derb Tolba (T3) | 141 m |
| Abdellah Ben Cherif (T2) | Aéropostale (BW2) | 86 m |
| Place de la Victoire (T3) | Jaber Ibn Hayane (T4) | 116 m |
| Bd Mohammed VI (T3) | Al Qods (BW1) | 50 m |
| Idriss El Allam (T3) | Idriss El Harti (T4) | 195 m |

Distances à vol d'oiseau calculées depuis `stops.txt`. La liste complète, avec les `stop_id` et le temps de marche, est dans `data/extra/casablanca/correspondances.csv` (18 paires, en comptant les arrêts doublés par direction et quelques paires de plus à moins de 400 m).

## Secteur du scénario « Mohammed V – Anoual »

Sur T1 : **Place Mohammed V (62)** → Avenue Hassan II → Les Hôpitaux → Faculté de Médecine → **Abdelmoumen (31)** → **Croisement Abd El Moumen (61, correspondance T2)**.
Sur T2 : **Anoual (98)** → Croisement Abd El Moumen (61).

Fermer ce tronçon de T1 coupe la liaison centre-ville ↔ sud et touche la correspondance T1/T2, ainsi que T4 (à pied depuis Place Mohammed V).
