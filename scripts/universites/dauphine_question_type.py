"""Étape 4 : une question type, « que faire après la L1 MIDO ? », avec la base seule puis avec la base et le site.

Ordre 2026-10-22-1435, précision 3 de Jarvis (22/10). Aucun modèle : on pose côte à côte les champs que chaque source
permet d'atteindre depuis la L1 Mathématiques-Informatique de Dauphine (psup:25821 dans la base).
Usage :
    python scripts/universites/dauphine_question_type.py --base <base_etape_c.sqlite>
"""

from __future__ import annotations

import argparse
import json
import sqlite3
from pathlib import Path

DOSSIER = Path("docs/universites/dauphine")
DEPART_SITE = "https://dauphine.psl.eu/formations/licences/l1-mathematiques-informatique"
DEPART_BASE = "psup:25821"
PROFONDEUR = 4


# Natures qui portent une poursuite depuis un diplôme national. compatible_reglementaire (licence -> mention de master,
# annexe de l'arrêté du 29/06/2026) est arrivé avec la v2s : mesuré le 30/10 sur a54f69f9a042, 3 465 liens contre 49
# poursuite_possible. Ne compter que poursuite_possible rendait le témoin aveugle (0 sur psup:10001, qui en a 59).
NATURES_POURSUITE = ("poursuite_possible", "compatible_reglementaire")


def cote_base(base: Path, depart: str = DEPART_BASE) -> dict:
    c = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    liens = c.execute("select nature, vers from lien where de=?", (depart,)).fetchall()
    dn = [v for n, v in liens if n == "releve_de" and v.startswith("dn:")]
    poursuites, metiers = [], []
    for d in dn:
        poursuites += [v for (v,) in c.execute(
            f"select vers from lien where de=? and nature in ({','.join('?' * len(NATURES_POURSUITE))})",
            (d, *NATURES_POURSUITE))]
        metiers += [v for (v,) in c.execute(
            "select vers from lien where de=? and nature in ('accessible_avec','rncp_vise')", (d,))]
    champs = sorted({ch for (ch,) in c.execute("select champ from valeur where id=? and statut='disponible'",
                                               (depart,))})
    return {"formation": depart, "liens_sortants": liens, "diplome_national": dn,
            "poursuites": poursuites, "metiers": metiers, "champs_disponibles": champs,
            "lecture": "la base porte l'admission (places, taux d'accès, profil des admis) mais aucun lien de "
                       "poursuite ni de métier : la formation n'est rattachée à aucun diplôme national "
                       "(« formation valant grade de licence », type autre)."}


def cote_site() -> dict:
    inv = json.loads((DOSSIER / "inventaire_pages.json").read_text(encoding="utf-8"))
    fiches = {f["url"]: f for f in inv["fiches"]}
    niveaux = [[DEPART_SITE]]
    vus = {DEPART_SITE}
    aretes = []
    for _ in range(PROFONDEUR):
        suivant = []
        for u in niveaux[-1]:
            f = fiches.get(u)
            if not f:
                continue
            cibles = [x["vers"] for x in f["champs"].get("poursuite_liens_internes", {}).get("valeur", [])]
            # une page de mention mène à ses parcours
            cibles += [x["url"] for x in f["champs"].get("parcours_enfants", {}).get("valeur", [])]
            for v in cibles:
                aretes.append((u, v))
                if v not in fiches:  # page de procédure ou de domaine : notée, pas une formation
                    continue
                if v not in vus:
                    vus.add(v)
                    suivant.append(v)
        if not suivant:
            break
        niveaux.append(sorted(suivant))
    atteintes = [fiches[u] for u in vus if u in fiches and u != DEPART_SITE]
    masters = [f for f in atteintes if f["rubrique"] == "masters"]
    metiers = sorted({m for f in masters for m in f["champs"].get("debouches_metiers", {}).get("valeur", [])})
    return {
        "depart": DEPART_SITE,
        "niveaux": [{"profondeur": i, "pages": n} for i, n in enumerate(niveaux)],
        "aretes": aretes,
        "formations_atteintes": len(atteintes),
        "licences_atteintes": sum(1 for f in atteintes if f["rubrique"] == "licences"),
        "masters_atteints": len(masters),
        "masters_avec_capacite": sum(1 for f in masters if "capacite" in f["champs"]),
        "masters_avec_insertion_selon_universite": sum(1 for f in masters if "insertion_chiffres" in f["champs"]),
        "masters_avec_prerequis": sum(1 for f in masters if "admission_prerequis" in f["champs"]),
        "metiers_cites_selon_universite": metiers,
        "non_collectees": sorted(v for _, v in aretes if v not in fiches),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, type=Path)
    args = ap.parse_args()
    sortie = {"question": "que faire après la L1 MIDO (Mathématiques-Informatique) de Dauphine ?",
              "base_seule": cote_base(args.base), "base_et_site": cote_site()}
    (DOSSIER / "question_type_l1_mido.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=1),
                                                        encoding="utf-8")
    s = sortie["base_et_site"]
    b = sortie["base_seule"]
    print(json.dumps({"base_poursuites": len(b["poursuites"]), "base_metiers": len(b["metiers"]),
                      "site_niveaux": [len(n["pages"]) for n in s["niveaux"]],
                      "site_licences": s["licences_atteintes"], "site_masters": s["masters_atteints"],
                      "site_metiers": len(s["metiers_cites_selon_universite"]),
                      "non_collectees": len(s["non_collectees"])}, ensure_ascii=False))


if __name__ == "__main__":
    main()
