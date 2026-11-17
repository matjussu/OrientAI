"""B445 : les formations neuves d'un catalogue que `session_catalogue` ne classe pas, à relire par famille (lecture seule).

Usage : b445_non_classees.py <annee> <session_catalogue_N.ids.json> <sortie.json>
Rejoue le classement de `src.collect.session_catalogue` sur les bruts verrouillés (catalogue N, sessions 2025) et, pour
chaque `gta` de `ids_non_classes`, écrit sa ligne de catalogue, son motif, et les candidats de son code (filière et
intitulés de groupe des formations de 2025 de même `code_formation`). Vérifie que les ids recalculés sont ceux du
fichier d'ids (sinon : arrêt, le fichier ne vient pas de ces bruts).
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
sys.path.insert(0, str(RACINE))
from src.collect import session_catalogue as sc  # noqa: E402
from src.collect.sources_officielles import chemin_verifie  # noqa: E402

CHAMPS = ("gta", "tf", "nm", "fl", "code_formation", "etab_uai", "etab_nom", "tc", "commune", "departement", "region",
          "fiche")


def main(annee: str, ids_json: Path, sortie: Path) -> dict:
    sessions = {e: chemin_verifie(b) for e, b in sc.BRUTS.items()}
    _, rapport = sc.construire(annee, chemin_verifie(f"cartographie_parcoursup_{annee}"), sessions)
    attendus = json.loads(ids_json.read_text(encoding="utf-8"))["ids_non_classes"]
    if sorted(rapport["ids_non_classes"]) != sorted(attendus):
        raise SystemExit(f"ids recalculés différents du fichier : {len(rapport['ids_non_classes'])} contre {len(attendus)}")

    _, cat_lignes = sc.lire(chemin_verifie(f"cartographie_parcoursup_{annee}"))
    cat = {li["gta"]: li for li in cat_lignes if li.get("gta")}
    communes, code_2025 = [], defaultdict(Counter)
    for e, p in sessions.items():
        for li in sc.lire(p)[1]:
            g = li["cod_aff_form"]
            if g in cat:
                communes.append((cat[g], li))
                code_2025[cat[g]["code_formation"]][tuple(li[k] for k in sc.GROUPE)] += 1
    classeur = sc.Classeur(communes)

    lignes = []
    for g in attendus:
        c = cat[g]
        groupe, motif = classeur.classer(c)
        if groupe is not None:   # classée par le code, écartée ensuite par le lieu (département, commune)
            motif = "lieu : département non établi ou commune absente"
        lignes.append({**{k: c.get(k, "") for k in CHAMPS}, "espace": "app" if c["app"] else "psup",
                       "motif": motif.split(" (")[0], "groupe_si_classee": list(groupe) if groupe else None,
                       "candidats": [{"groupe": list(k), "formations_2025": n}
                                     for k, n in code_2025[c["code_formation"]].most_common()]})
    doc = {"annee": annee, "n": len(lignes), "par_motif": Counter(li["motif"] for li in lignes),
           "par_type": Counter(li["tf"] for li in lignes), "lignes": lignes}
    sortie.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return doc


if __name__ == "__main__":
    d = main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
    print(d["n"], dict(d["par_motif"]))
