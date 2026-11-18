"""V3b couche 1 : domaine proposé des fiches neuves que `ecoles_v3b._domaine` laisse en `non_precise` (demande de
Jarvis du 18/11 : tableau avant toute application ; un cas ambigu reste en non_precise).

Règle proposée, celle de la base pour les mentions neuves (`base_etape_c`, « MENTION:nsf:grp:<code> ») : le groupe NSF
(trois premiers caractères du code NSF) de la fiche RNCP du diplôme (export du 17/11, `Nsf.csv`) donne la clé
d'affichage par `nsf_bts.GroupesBTS.cle_affichage`. Ambigu : plusieurs groupes qui donnent des domaines différents,
aucun code NSF, ou un groupe sans clé d'affichage. Lecture seule. Sortie : tableau Markdown sur la sortie standard ;
avec `--ecrire`, la table décidée `data/reference/v3b_domaines_neuves.csv` (arbitrage de Jarvis du 18/11 : les
propositions appliquées sauf EXCLUSIONS, qui restent en non_precise).
"""
from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[3]))
sys.path.insert(0, str(ICI.parent / "mesures"))
from communs import lire_csv  # noqa: E402
from src.collect import controles_v3b as C  # noqa: E402
from src.collect.nsf_bts import GroupesBTS  # noqa: E402

T = C.tables()
# Arbitrage de Jarvis (18/11) : conformes à la règle, faux pour un élève ; restent en non_precise.
EXCLUSIONS = {
    "AF.43242|0783054W": "« maths » serait faux pour un élève (Master of Science and Technology de Polytechnique à HEC)",
    "AF.74074|0754566F": "« ingenieur » serait faux pour une formation de mode (groupe NSF 242, B526)",
    "AF.79545|0754107G": "« ingenieur » serait faux pour une formation de mode (groupe NSF 242, B526)",
}
DECIDE = []
nsf = defaultdict(list)
for r in lire_csv("rncp_nsf") if "rncp_nsf" in __import__("communs").FICHIERS else []:
    nsf[r["Numero_Fiche"]].append((r["Nsf_Code"], r["Nsf_Intitule"]))
if not nsf:
    import csv
    with open(__import__("communs").BRUTS / "rncp/Nsf.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            nsf[r["Numero_Fiche"]].append((r["Nsf_Code"], r["Nsf_Intitule"]))
g = GroupesBTS.charger([], [])
# Domaine que la règle actuelle du module donne (domaine unique des fiches Parcoursup du même UAI), sur la base servie.
import sqlite3
BASE = Path.home() / "projets/_orientai-ref/train1-2026-11-17-d/base_etape_c.sqlite"
con = sqlite3.connect(f"file:{BASE}?immutable=1", uri=True)
par_uai = defaultdict(set)
for uai, dom in con.execute("SELECT uai, domaine FROM formation WHERE espace = 'psup'"):
    par_uai[uai].add(dom)
print("| # | Clé | Lieu | Diplôme (RNCP) | Codes NSF de la fiche RNCP | Domaine par l'UAI (règle actuelle) | Domaine proposé (NSF) | Statut |")
print("|---|---|---|---|---|---|---|---|")
n = 0
for cle, a in sorted(T["actions"].items()):
    if a["rattachement"] not in ("entree_en_cours_d_etudes", "aucune_fiche") or a["famille_onisep"] == "école de commerce":
        continue
    codes = nsf.get(a["rncp"], [])
    doms = {}
    for code, lib in codes:
        cle_aff = g.cle_affichage(code[:3])
        doms[code] = cle_aff[0] if cle_aff else None
    valeurs = {d for d in doms.values()}
    if not codes:
        prop, statut = "non_precise", "ambigu : aucun code NSF"
    elif None in valeurs and len(valeurs - {None}) == 0:
        prop, statut = "non_precise", "ambigu : groupe NSF sans clé d'affichage"
    elif len(valeurs - {None}) == 1:
        prop, statut = next(iter(valeurs - {None})), "proposé" + (" (un code sans clé ignoré)" if None in valeurs else "")
    else:
        prop, statut = "non_precise", f"ambigu : {len(valeurs - {None})} domaines"
    n += 1
    nsf_txt = " ; ".join(f"{c} {l.split(' : ', 1)[-1][:40]} -> {doms[c]}" for c, l in codes) or "-"
    actuel = next(iter(par_uai[a["uai"]])) if len(par_uai[a["uai"]]) == 1 else "non_precise"
    if actuel == "non_precise":
        dom, motif = (("non_precise", "exclu par arbitrage de Jarvis (18/11) : " + EXCLUSIONS[cle]) if cle in EXCLUSIONS
                      else (prop, f"groupe NSF de la fiche RNCP ({nsf_txt[:120]})") if prop != "non_precise"
                      else ("non_precise", statut))
        DECIDE.append({"cle": cle, "domaine": dom, "motif": motif})
    print(f"| {n} | {cle} | {a['lieu'][:30]} | {a['rncp_intitule'][:45]} ({a['rncp']}) | {nsf_txt} | {actuel} | {prop} | "
          f"{statut} |")

if "--ecrire" in sys.argv:
    import csv
    sortie = ICI.parents[3] / "data/reference/v3b_domaines_neuves.csv"
    with open(sortie, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cle", "domaine", "motif"], delimiter=";")
        w.writeheader()
        w.writerows(DECIDE)
    from collections import Counter
    print(len(DECIDE), dict(Counter(d["domaine"] for d in DECIDE)))
