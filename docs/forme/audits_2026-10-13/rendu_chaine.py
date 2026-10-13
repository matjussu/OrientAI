"""Audit 4 (ordre 2026-10-13-1018) : ce que la chaîne de rendu fait des 79 réponses v2i du banc de recette, étage par
étage. Lecture seule, aucun modèle. Rejouable :

    PYTHONPATH=. python docs/forme/audits_2026-10-13/rendu_chaine.py ~/sauvegardes/clairiere-v1-2026-10-13/base_etape_c.sqlite

Méthode, écrite avant la mesure :
- étage modèle : le texte écrit par le modèle, marqueurs compris (`trace.reponse_designee`, sinon le dernier brouillon) ;
  on y compte les titres markdown, les puces, les tableaux GFM, le gras, les marqueurs `[[...]]` ;
- étage back : la trame `formations` est RECALCULÉE par `src.api.forme.formations(trace, con)` (fonction pure, la même
  que la route, `src/api/v2.py:442`) sur la base gelée v1 (9b47dad5f5e5, celle de la prod), lecture seule ; on compte
  les tours avec blocs, les formes (fiche, liste, tableau), les tableaux du modèle remplacés ; le texte servi est
  `answer` (marqueurs retirés, citations rendues) ;
- étage front : non exécuté ici ; ce que le front fait de chaque trame est lu dans son code (section de l'audit 4).
- redite : pour chaque chiffre numérique d'un bloc, est-il aussi écrit dans le texte servi (même nombre, bornes de
  chiffres) ? Compté pour tous les chiffres, et pour ceux d'au moins 10 (un petit nombre peut coïncider par hasard).
Témoin : un tour dont la trace porte des désignations doit produire au moins un bloc ; sinon le rejeu est aveugle.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
from src.api import forme  # noqa: E402

ARCHIVE = RACINE / "results/multiversion/2026-10-12_recette_v2i/v2i__vertical.jsonl"


def compter(t: str) -> dict:
    lignes = t.splitlines()
    tableaux = 0
    for k, l in enumerate(lignes):            # un tableau GFM = une ligne d'en-tête suivie d'une ligne de séparation
        if k + 1 < len(lignes) and l.strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{3,}", lignes[k + 1]):
            tableaux += 1
    return {"titres": sum(bool(re.match(r"^\s*#{1,6}\s", l)) for l in lignes),
            "puces": sum(bool(re.match(r"^\s*(?:[-*•]|\d+[.)])\s+", l)) for l in lignes),
            "tableaux": tableaux, "gras": len(re.findall(r"\*\*[^*]+\*\*", t)),
            "marqueurs": len(re.findall(r"\[\[[^\]]+\]\]", t))}


def main() -> int:
    con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
    tours = [json.loads(l) for l in ARCHIVE.read_text(encoding="utf-8").splitlines() if l.strip()]
    formes, plateformes, par_tour = Counter(), Counter(), []
    modele, servi = Counter(), Counter()
    temoin_rouge = []
    redite = Counter()
    for r in tours:
        tr = r.get("trace") or {}
        ecrit = tr.get("reponse_designee") or ((tr.get("brouillons") or [""])[-1])
        m, s = compter(ecrit), compter(r["answer"])
        for k, v in m.items():
            modele[k] += v
        for k, v in s.items():
            servi[k] += v
        b = forme.formations(tr, con)
        blocs = (b or {}).get("blocs") or []
        for x in blocs:
            formes[x["forme"]] += 1
            plateformes[x["plateforme"]] += 1
        txt = r["answer"].replace("\u202f", " ").replace("\xa0", " ")
        for x in blocs:
            for f in x["formations"]:
                for c in f["chiffres"]:
                    v = c.get("valeur")
                    if not isinstance(v, (int, float)):
                        continue
                    e = str(int(v)) if float(v).is_integer() else str(v).replace(".", ",")
                    vu = bool(re.search(r"(?<![\d,])" + re.escape(e) + r"(?![\d,])", txt))
                    redite["tous"] += 1
                    redite["tous_dans_texte"] += vu
                    if v >= 10:
                        redite["au_moins_10"] += 1
                        redite["au_moins_10_dans_texte"] += vu
        if (tr.get("designees") or []) and not blocs:
            temoin_rouge.append(f"{r['id']}.{r['turn']}")
        par_tour.append({"tour": f"{r['id']}.{r['turn']}", "court_circuit": bool(tr.get("court_circuit")),
                         "designees": len(tr.get("designees") or []), "blocs": [(x["forme"], len(x["formations"])) for x in blocs],
                         "tableaux_remplaces": (b or {}).get("tableaux_remplaces") or [], "modele": m, "servi": s})
    res = {"tours": len(tours), "tours_avec_blocs": sum(bool(t["blocs"]) for t in par_tour),
           "tours_sans_bloc": sum(not t["blocs"] for t in par_tour), "formes_de_bloc": dict(formes),
           "plateformes": dict(plateformes),
           "tours_avec_tableau_remplace": sum(bool(t["tableaux_remplaces"]) for t in par_tour),
           "formations_par_bloc": Counter(n for t in par_tour for _, n in t["blocs"]).most_common(),
           "ecrit_par_le_modele": dict(modele), "texte_servi": dict(servi),
           "tours_modele_avec_titres": sum(t["modele"]["titres"] > 0 for t in par_tour),
           "tours_modele_avec_tableau": sum(t["modele"]["tableaux"] > 0 for t in par_tour),
           "tours_servis_avec_tableau": sum(t["servi"]["tableaux"] > 0 for t in par_tour),
           "redite_chiffres_bloc_et_texte": dict(redite),
           "tours_avec_designations": sum(t["designees"] > 0 for t in par_tour),
           "temoin_designees_sans_bloc": temoin_rouge, "par_tour": par_tour}
    (Path(__file__).with_name("rendu_chaine.json")).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "par_tour"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
