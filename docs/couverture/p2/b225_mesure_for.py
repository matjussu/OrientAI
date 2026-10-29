"""B225, train P2 (ordre 2026-10-28-0840) : formation Onisep (FOR) de chaque filière des formations spécifiques du lot
L4, pour leurs métiers. Lecture seule : écrit une liste de propositions, rien dans les tables.

Usage : python3 -I docs/couverture/p2/b225_mesure_for.py <base.sqlite> <dossier data/raw> <sortie.csv>

Deux règles, écrites avant la mesure (28/10, après une première passe qui rattachait des BPJEPS à des FOR de DEJEPS :
la table des types Onisep du lot L4 donne le même type aux deux, et le BPJEPS, diplôme de niveau bac, est absent du
fichier Onisep de l'enseignement supérieur) :
- diplôme national (types NATIONAUX) : la filière nomme le diplôme ; FOR du même type Onisep dont le libellé contient
  tous les mots de la filière (4 lettres ou plus ; DN MADE : sa mention ; « D.E » lu « diplôme d'État »), la plus
  courte en mots en plus ; une seule : proposée (« libelle ») ; plusieurs ex aequo : « à trancher » ; aucune : « sans FOR » ;
- diplôme d'école (IEP, écoles d'art) : le rattachement mesuré au lot L4 (`docs/couverture/l4/mesurer_onisep_l4.py`,
  action de même UAI et de même type Onisep, puis mots de la spécialité). Par (type, filière) :
- toutes les fiches rattachées vont à la même FOR : proposée (« unanime »), avec le compte ;
- plusieurs FOR : « à trancher », toutes listées ; aucune fiche rattachée : « sans FOR ».
Les métiers cités sont ceux dont la fiche Onisep nomme cette FOR en formation minimale requise (brut Idéo-Fiches),
jamais un métier lu dans l'intitulé.
"""
from __future__ import annotations

import collections
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture/l4"))
from mesurer_onisep_l4 import FICHIERS, TYPES_ONISEP, cle_type, mots  # noqa: E402


NATIONAUX = {"efts": "EFTS", "dn_made": "DN MADE", "dna": "Diplôme National d'Art", "deust": "DEUST",
             "dejeps": "DEJEPS", "titre_pro": "Formation professionnelle", "fcil": "FCIL",
             "autre": "Certificat de Spécialisation"}
SANS_SOURCE = {"bpjeps": "BPJEPS absent du fichier Onisep de l'enseignement supérieur (diplôme de niveau bac)"}


def mots_filiere(t: str, filiere: str) -> set[str]:
    f = re.sub(r"\bD\.E\b", "diplôme d'État", filiere or "")
    if t == "dn_made":
        m = re.match(r"DN MADE\s*-\s*(.*?)\s*-\s*Spécialité", f)
        f = m.group(1) if m else f
    return mots(f) - {"specialite", "formation", "apprentissage", "made"}


def par_libelle(t: str, fil: str, fors: dict[str, tuple[str, str]]) -> tuple[str, list[str]]:
    m = mots_filiere(t, fil)
    types = TYPES_ONISEP[NATIONAUX[t]]
    cands = [(len(mots(lib) - m), f) for f, (lib, typ) in fors.items() if typ in types and m and m <= mots(lib)]
    if not cands:
        return "sans_for", []
    meilleur = min(c[0] for c in cands)
    gardes = sorted(f for n, f in cands if n == meilleur)
    return ("libelle" if len(gardes) == 1 else "a_trancher"), gardes


def main(base: str, raw: str, sortie: str) -> int:
    from src.collect.graphe_metiers import Sources
    c = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    fiches = {r[0]: (r[1], r[2]) for r in c.execute(
        "SELECT id, type, filiere FROM formation WHERE domaine_regle LIKE 'SPEC:%'")}
    onisep = collections.defaultdict(list)
    fors: dict[str, tuple[str, str]] = {}
    with open(f"{raw}/onisep/ideo_actions_es.csv", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            onisep[r["ENS code UAI"]].append(r)
            fors[re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"]).group(0)] = (r["Formation (FOR) libellé"], r["FOR type"])
    par = collections.defaultdict(lambda: {"fiches": 0, "for": collections.Counter(), "libelle": {}})
    vus = 0
    for fichier, espace in FICHIERS:
        with open(f"{raw}/{fichier}", encoding="utf-8-sig") as fh:
            for x in csv.DictReader(fh, delimiter=";"):
                fid = f"{espace}:{x['cod_aff_form']}"
                if fid not in fiches:
                    continue
                vus += 1
                t = cle_type(x)
                cle = fiches[fid]
                par[cle]["fiches"] += 1
                if t not in TYPES_ONISEP:
                    continue
                cands = [r for r in onisep.get(x["cod_uai"], []) if r["FOR type"] in TYPES_ONISEP[t]]
                m = mots(x["fil_lib_voe_acc"]) - {"specialite", "formation", "ingenieur"}
                if len(cands) > 1 and m:
                    cands = [r for r in cands if m <= mots(r["Formation (FOR) libellé"])] or cands
                    if len({r["Formation (FOR) libellé"] for r in cands}) == 1:
                        cands = cands[:1]
                if len(cands) == 1:
                    f = re.search(r"FOR\.\d+", cands[0]["FOR URL et ID Onisep"]).group(0)
                    par[cle]["for"][f] += 1
                    par[cle]["libelle"][f] = cands[0]["Formation (FOR) libellé"]
    if vus != len(fiches):
        raise ValueError(f"{vus} fiches lues dans les bruts pour {len(fiches)} fiches SPEC de la base")
    par_for = collections.defaultdict(list)
    for x in Sources.charger().fiches:
        for fm in x.get("formations_min_requise") or []:
            par_for[fm["id"]].append(x["identifiant"])
    lignes = []
    for (t, fil), v in sorted(par.items(), key=lambda kv: (kv[0][0], -kv[1]["fiches"], kv[0][1] or "")):
        if t == "dna":
            # La fiche Parcoursup du DNA ne nomme pas son option : toutes les options du diplôme, aucune choisie (comme le
            # mode « options_toutes » des BTS du lot 4).
            gardes = sorted(f for f, (lib, typ) in fors.items() if typ in TYPES_ONISEP["Diplôme National d'Art"])
            verdict, f, regle = "options_toutes", "", "libelle"
            presence = " | ".join(f"{g} {fors[g][0]}" for g in gardes)
        elif t in SANS_SOURCE:
            verdict, f, presence, regle = "sans_for", "", SANS_SOURCE[t], "aucune"
        elif t in NATIONAUX and not (t == "autre" and not (fil or "")):
            verdict, gardes = par_libelle(t, fil, fors)
            f = gardes[0] if verdict == "libelle" else ""
            presence, regle = " | ".join(f"{g} {fors[g][0]}" for g in gardes), "libelle"
        else:
            rat = v["for"]
            verdict = "sans_for" if not rat else "unanime" if len(rat) == 1 else "a_trancher"
            f = next(iter(rat)) if verdict == "unanime" else ""
            presence, regle = " | ".join(f"{k} {v['libelle'][k]} ({n})" for k, n in rat.most_common()), "uai"
        lignes.append({"type": t, "filiere": fil, "fiches": v["fiches"], "regle": regle, "verdict": verdict, "FOR": f,
                       "libelle_for": fors.get(f, ("",))[0] if f else "", "fors_en_presence": presence,
                       "metiers_onisep": ",".join(sorted(par_for.get(f, []))) if f else ""})
    with open(sortie, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    comptes = collections.Counter()
    for x in lignes:
        comptes[(x["type"], x["verdict"])] += int(x["fiches"])
    print(json.dumps({f"{t}|{v}": n for (t, v), n in sorted(comptes.items())}, ensure_ascii=False, indent=0))
    print("proposées avec métiers Onisep :", sum(int(x["fiches"]) for x in lignes
                                              if x["verdict"] in ("libelle", "unanime") and x["metiers_onisep"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:4]))
