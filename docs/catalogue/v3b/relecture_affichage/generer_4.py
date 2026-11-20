"""V3b couche 1 : six sorties de contrôle des retouches A1 à A3 (19/11 après-midi), relues par Jarvis lui-même.

    unshare -rn .venv/bin/python docs/catalogue/v3b/relecture_affichage/generer_4.py <base.sqlite> <TIRAGE.json du -3>

Appels repris du dossier 3 (N-07, P-01, P-03, B-01, T-07, T-09) ; chaque sortie en entier ; échec sur sortie vide, marque
manquante ou marque interdite. Le prix des fiches d'un an (A4) est dans la base : non corrigé ici, voir le ping.
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))
import os  # noqa: E402
SORTIE = Path(os.environ.get("V3B_SORTIE") or Path.home() / "projets/_orientai-ref/v3b-relecture-affichage-4")
# V3B_FICHES : sous-ensemble (dossier 5, A4 du 19/11 : P-01 et P-03, prix d'un an).
MARQUES = {
    "N-07": (["Ce programme a aussi d'autres entrées, plus tôt"], ["ces places ne sont pas pour cette entrée"]),
    "P-01": (["aucune place pour cette entrée", "pour 1 an"], ["en moyenne"]),
    "P-03": (["pour 1 an"], ["ces places ne sont pas pour cette entrée", "en moyenne"]),
    "B-01": (["(une seule case du document pour ces trois voies)"], []),
    "T-07": (["Ligne de la page 38", "Ligne de la page 51"], []),
    "T-09": (["Ligne de la page 13", "Ligne de la page 18"], []),
}


def main() -> None:
    base, tirage_3 = sys.argv[1], Path(sys.argv[2])
    if SORTIE.exists() and any(SORTIE.iterdir()):
        raise SystemExit(f"{SORTIE} existe déjà et n'est pas vide : rien n'est écrasé")
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    o = outils_servis(base)
    du_3 = {a["fichier"]: a for a in json.loads(tirage_3.read_text(encoding="utf-8"))["appels"]}
    SORTIE.mkdir(parents=True)
    choix = (os.environ.get("V3B_FICHES") or ",".join(MARQUES)).split(",")
    for f, (attendues, interdites) in ((f, MARQUES[f]) for f in choix):
        nom, args = du_3[f]["outil"], du_3[f]["arguments"]
        r = o.executer(nom, json.dumps(args, ensure_ascii=False), EtatConversation())
        manque, paru = [m for m in attendues if m not in r.texte], [m for m in interdites if m in r.texte]
        if r.erreur or not r.texte.strip() or manque or paru:
            raise SystemExit(f"{f} ({nom} {args}) : erreur {r.erreur}, manquantes {manque}, interdites {paru}")
        (SORTIE / f"{f}.md").write_text(f"# {f}\n\nOutil : `{nom}`\n\nArguments : `{json.dumps(args, ensure_ascii=False)}`"
                                        f"\n\n## Sortie (en entier)\n\n```\n{r.texte}\n```\n", encoding="utf-8")
    print(json.dumps({"sorties": len(choix), "dossier": str(SORTIE)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
