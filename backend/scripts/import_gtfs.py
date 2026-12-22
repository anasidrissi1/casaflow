"""Import d'un GTFS dans la base SQLite de CasaFlow. Responsable : Yassine.

Utilisation (depuis le dossier backend/) :
    .venv\\Scripts\\python -m scripts.import_gtfs --network casablanca --zip ..\\data\\raw\\casablanca\\gtfs-tramway.zip

Étapes : lire -> valider -> recaler le calendrier -> écrire en base.
Modèle des tables : docs/donnees.md.
"""
import argparse
from pathlib import Path

from app import config


def lire_gtfs(zip_path: Path) -> dict:
    """Lit les fichiers du zip et renvoie {nom_fichier: DataFrame}.

    TODO (Yassine) : utiliser gtfs_kit.read_feed(zip_path, dist_units="km") ou pandas.
    """
    raise NotImplementedError


def valider(gtfs: dict) -> list[str]:
    """Renvoie la liste des problèmes trouvés (fichiers manquants, identifiants orphelins…).

    TODO (Yassine) : vérifier au minimum que chaque stop_id de stop_times existe dans stops.
    """
    raise NotImplementedError


def recaler_calendrier(gtfs: dict) -> dict:
    """Le calendar.txt de Casablanca a expiré le 30/06/2026 : prolonger start_date/end_date.

    TODO (Yassine) : par exemple start_date = aujourd'hui - 1 an, end_date = aujourd'hui + 1 an.
    """
    raise NotImplementedError


def ecrire_base(network_id: str, gtfs: dict, db_path: Path) -> None:
    """Écrit les tables en ajoutant une colonne network_id (voir docs/donnees.md).

    TODO (Yassine) : sqlite3 + DataFrame.to_sql ; supprimer d'abord les anciennes
    lignes de ce network_id pour pouvoir relancer l'import.
    """
    raise NotImplementedError


def main() -> None:
    parser = argparse.ArgumentParser(description="Importe un GTFS dans la base CasaFlow")
    parser.add_argument("--network", required=True, help="Identifiant du réseau, ex. casablanca")
    parser.add_argument("--zip", required=True, type=Path, help="Chemin du fichier GTFS (.zip)")
    parser.add_argument("--db", type=Path, default=config.DB_PATH, help="Base SQLite de destination")
    args = parser.parse_args()

    gtfs = lire_gtfs(args.zip)
    problemes = valider(gtfs)
    for p in problemes:
        print("Attention :", p)
    gtfs = recaler_calendrier(gtfs)
    ecrire_base(args.network, gtfs, args.db)
    print(f"Réseau {args.network} importé dans {args.db}")


if __name__ == "__main__":
    main()
