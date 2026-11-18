"""Retour de Matteo (15742, point 4) : une fiche dont le titre officiel est un nom de métier (« Directeur de création
mode et industries créatives ») se retrouve-t-elle avec les mots d'un élève ? Test d'accès HORS LIGNE (aucun modèle) sur
la base de travail de la couche 1, avec les outils de la version servie (`acces.outils_servis`).

Trois fiches de la revue : 3 (ESMOD, `univ:e2db8799d00`), 1 (Besign, `univ:e3bd9db5c24`) et 2 (HEC, Master of Science
and Technology, `univ:ebb1200083c`). Cinq formulations d'élève chacune, écrites avant le premier passage, traduites en
appels d'outils comme le ferait Claire. VERT si l'identifiant visé est dans la sortie.

Deux passages :
- `servi` : la base telle que C2 l'écrit ; le moteur servi n'indexe pas encore `alias_recherche_ecole` (il ne lit que
  `alias_recherche_site`, `outils.py` l. 1079) ;
- `alias` : SIMULATION de C3 sur une copie jetable, les alias d'école recopiés en `alias_recherche_site`, que l'index lit
  déjà. Ce passage dit ce que les alias couvrent, pas ce que fera le code de C3.

    .venv/bin/python docs/catalogue/v3b/acces/acces_noms.py <base_de_travail.sqlite> <sortie.json>
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

DEPOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(DEPOT))

CAS = {
    "univ:e2db8799d00": [
        ("ESMOD", "trouver_formation", {"texte": "ESMOD"}),
        ("je veux faire directeur de création dans la mode", "trouver_formation",
         {"texte": "directeur de création mode"}),
        ("une école de stylisme à Paris après une licence", "trouver_formation", {"texte": "stylisme", "commune": "Paris"}),
        ("formation de styliste à Paris", "trouver_formation", {"texte": "styliste", "commune": "Paris"}),
        ("un master dans la mode", "chercher_masters", {"mention_contient": "mode"}),
    ],
    "univ:e3bd9db5c24": [
        ("Besign", "trouver_formation", {"texte": "Besign"}),
        ("The Sustainable Design School", "trouver_formation", {"texte": "Sustainable Design School"}),
        ("école de design à Cagnes-sur-Mer", "trouver_formation", {"texte": "design", "commune": "Cagnes-sur-Mer"}),
        ("devenir designer après le bac, à Nice ou autour", "chercher_formations",
         {"intitule_contient": "designer", "departements": ["06"]}),
        ("une formation de design écoresponsable", "trouver_formation", {"texte": "design durable"}),
    ],
    "univ:ebb1200083c": [
        ("le MSc de HEC et Polytechnique", "trouver_formation", {"texte": "MSc HEC Polytechnique"}),
        ("X-HEC", "trouver_formation", {"texte": "X-HEC"}),
        ("Master of Science and Technology", "trouver_formation", {"texte": "Master of Science and Technology"}),
        ("un master science et technologie à HEC", "chercher_masters", {"mention_contient": "science et technologie"}),
        ("master à HEC à Jouy-en-Josas", "trouver_formation", {"texte": "HEC master", "commune": "Jouy-en-Josas"}),
    ],
}


def jouer(base: str) -> list[dict]:
    from src.eval.couverture.acces import outils_servis
    from src.v2.pipeline import EtatConversation
    o = outils_servis(base)
    out = []
    for vise, cas in CAS.items():
        for formulation, outil, args in cas:
            try:
                t, err = o.executer(outil, json.dumps(args, ensure_ascii=False), EtatConversation()).texte, None
            except Exception as e:  # noqa: BLE001 - une exception est une sortie du test
                t, err = "", f"{type(e).__name__}: {e}"
            out.append({"vise": vise, "formulation": formulation, "outil": outil, "arguments": args, "erreur": err,
                        "verdict": "VERT" if vise in t else "ROUGE", "texte": t[:1500]})
    return out


def main() -> None:
    base, sortie = sys.argv[1], Path(sys.argv[2])
    res = {"servi": jouer(base)}
    with tempfile.TemporaryDirectory() as tmp:
        copie = Path(tmp) / "alias.sqlite"
        shutil.copyfile(base, copie)
        con = sqlite3.connect(copie)
        n = con.execute("INSERT INTO identifiant (noeud_id, systeme, valeur, source_id) SELECT noeud_id, "
                        "'alias_recherche_site', valeur, source_id FROM identifiant WHERE systeme = 'alias_recherche_ecole'"
                        ).rowcount
        con.commit()
        con.close()
        res["alias"] = jouer(str(copie))
        res["alias_recopies"] = n
    sortie.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for passage in ("servi", "alias"):
        print(passage, sum(x["verdict"] == "VERT" for x in res[passage]), "sur", len(res[passage]))
        for x in res[passage]:
            print("  ", x["verdict"], x["vise"], "|", x["formulation"], "|", x["erreur"] or "")


if __name__ == "__main__":
    main()
