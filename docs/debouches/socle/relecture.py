"""Fichiers de relecture humaine du socle (ordre 2026-10-02-2125, livrables 5 et D6). Lecture seule, 0 appel.

1. `relecture_liens.md` et `relecture_liens.csv` : les liens d'insertion que la construction met « à relire »
   (statut propose), avec la fiche, la ligne de source, ses chiffres et la cause. Matteo tranche (Q8) ; sa décision
   s'écrit dans `data/reference/debouches/liens_releves.csv` (statut valide ou rejete, relu_par, relu_le, preuve,
   motif), relu à chaque construction.
2. `tirage_exact_code.csv` : 30 liens exact_code par type (tous s'il y en a moins), tirés au hasard avec une graine
   écrite, stratifiés par domaine de la fiche (contrat 7.1) : contrôle non bloquant, à faire relire comme les
   50 masters.

Usage : .venv/bin/python docs/debouches/socle/relecture.py [--base data/processed/base_etape_c.sqlite]
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[2]
GRAINE = 20261002
PAR_TYPE = 30


def chiffres(con, noeud: str) -> dict:
    out = {}
    for ind, h, v, nd, mil in con.execute("SELECT indicateur, horizon_mois, valeur_num, non_diffuse, millesime FROM fait "
                                          "WHERE portee = ? ORDER BY indicateur, horizon_mois", (noeud,)):
        out[f"{ind}{'_' + str(h) + 'm' if h else ''}"] = "non diffusé" if nd else v
        out["millesime"] = mil
    return out


def observation(intitule: str, motif: str) -> str:
    """Constat factuel tiré de l'intitulé et du motif ; ce n'est pas une décision."""
    i = intitule.lower()
    morceaux = []
    double = "double" in motif
    # « DU » en capitales seulement : « du » minuscule est un article (« Sciences du langage », psup:24139).
    if double and ("diplôme d'université" in i or "diplôme universitaire" in i or re.search(r"\bDU\b", intitule)):
        morceaux.append("double diplôme licence + diplôme d'université : la ligne InserSup est celle de la mention de "
                        "licence ; un DU n'est pas une mention nationale et n'a pas de ligne InserSup")
    elif double:
        morceaux.append("deux mentions de licence : la ligne InserSup ne décrit que l'une des deux")
    if "non concordante" in motif:
        morceaux.append("la discipline de la ligne ne recoupe pas le domaine de la fiche dans la base : même relu « valide », "
                        "le lien reste refusé par l'axe domaine (contrat 6.2, S1 ter) ; il faudrait soit une ligne "
                        "dans compatibilite_domaine.csv, soit corriger le domaine de la fiche (table A), soit rejeter")
    return " ; ".join(morceaux)


def relecture(con, ici: Path) -> int:
    lignes = []
    for de, vers, motif, regle in con.execute("SELECT de, vers, motif, regle_id FROM lien WHERE statut = 'propose' "
                                              "ORDER BY de, vers"):
        f = con.execute("SELECT intitule, etablissement, type, domaine, specialite, lien_officiel FROM formation "
                        "WHERE id = ?", (de,)).fetchone()
        n = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (vers,)).fetchone()[0]
        dp = con.execute("SELECT DISTINCT domaine_portee FROM fait WHERE portee = ?", (vers,)).fetchone()[0]
        ch = chiffres(con, vers)
        lignes.append({
            "fiche": de, "intitule": f[0], "etablissement": f[1], "type": f[2], "domaine_base": f[3],
            "mention_de_la_fiche": f[4], "ligne_source": n, "discipline_source": dp.partition(":")[2],
            "emploi_salarie_12m_pct": ch.get("taux_emploi_salarie_fr_12m"), "sortants": ch.get("effectif_sortants_12m"),
            "poursuivants": ch.get("effectif_poursuivants_12m"), "promotion": ch.get("millesime"),
            "pourquoi_douteux": motif, "observation": observation(f[0], motif), "regle": regle,
            "lien_fiche": f[5], "noeud": vers,
            "decision": "", "motif_decision": "", "relu_par": "", "relu_le": "",
        })
    with (ici / "relecture_liens.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    md = ["# Liens d'insertion à relire (socle débouchés, 02/10/2026)", "",
          "Généré par `docs/debouches/socle/relecture.py` depuis la base construite. Ces liens sont en statut "
          "« propose » : leur insertion n'est plus montrée tant qu'ils ne sont pas relus (Q8 validée : relire avant la "
          "migration ; aucune prod avant la relecture). Pour chacun, une décision : **valide** (le chiffre décrit bien "
          "cette formation, avec le libellé de la mention) ou **rejete** (motif). Elle s'écrit dans "
          "`data/reference/debouches/liens_releves.csv`. Les colonnes « décision » du CSV voisin sont là pour ça.", "",
          f"{len(lignes)} liens : {sum('double' in l['pourquoi_douteux'] for l in lignes)} doubles diplômes (règle 10.3 du "
          f"contrat), {sum('non concordante' in l['pourquoi_douteux'] for l in lignes)} avec une discipline non "
          "concordante (axe domaine, D5), certains les deux.", ""]
    for k, l in enumerate(lignes, 1):
        md += [f"## {k}. {l['fiche']} : {l['intitule']}", "",
               f"- Établissement : {l['etablissement']} ; type {l['type']}, domaine dans la base « {l['domaine_base']} » ; "
               f"mention de la fiche : {l['mention_de_la_fiche']}",
               f"- Ligne InserSup reliée : {l['ligne_source']} (discipline « {l['discipline_source']} »), promotion "
               f"{l['promotion']}",
               f"- Chiffres qu'elle portait : emploi salarié en France à 12 mois {l['emploi_salarie_12m_pct']} % ; "
               f"{l['sortants']} sortants, {l['poursuivants']} poursuivants",
               f"- Pourquoi douteux : {l['pourquoi_douteux']}",
               *([f"- Constat : {l['observation']}"] if l["observation"] else []),
               f"- Fiche officielle : {l['lien_fiche']}", ""]
    (ici / "relecture_liens.md").write_text("\n".join(md), encoding="utf-8")
    return len(lignes)


def tirage(con, ici: Path) -> dict:
    rng = random.Random(GRAINE)
    par_type: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for de, vers, regle, typ, dom in con.execute(
            "SELECT l.de, l.vers, l.regle_id, f.type, f.domaine FROM lien l JOIN formation f ON f.id = l.de "
            "WHERE l.statut = 'exact_code' AND (l.vers LIKE 'de:%' OR l.regle_id = 'universite_de_la_fiche') "
            "ORDER BY l.de, l.vers"):
        cle = f"{typ} ({regle})"
        par_type[cle][dom].append((de, vers, regle))
    sortie, comptes = [], {}
    for cle in sorted(par_type):
        strates = par_type[cle]
        total = sum(len(v) for v in strates.values())
        if total <= PAR_TYPE:
            choix = {d: list(v) for d, v in strates.items()}
        else:
            # Répartition proportionnelle au plus fort reste, au moins un lien par domaine présent.
            parts = {d: max(1, PAR_TYPE * len(v) / total) for d, v in strates.items()}
            base = {d: min(len(strates[d]), int(p)) for d, p in parts.items()}
            reste = PAR_TYPE - sum(base.values())
            for d in sorted(parts, key=lambda d: -(parts[d] - int(parts[d]))):
                if reste <= 0:
                    break
                if base[d] < len(strates[d]):
                    base[d] += 1
                    reste -= 1
            choix = {d: rng.sample(sorted(strates[d]), base[d]) for d in sorted(strates)}
        comptes[cle] = {"liens": total, "tires": sum(len(v) for v in choix.values()),
                        "par_domaine": {d: len(v) for d, v in sorted(choix.items())}}
        for dom in sorted(choix):
            for de, vers, regle in sorted(choix[dom]):
                f = con.execute("SELECT intitule, etablissement, uai, lien_officiel FROM formation WHERE id = ?",
                                (de,)).fetchone()
                n = con.execute("SELECT libelle FROM noeud WHERE noeud_id = ?", (vers,)).fetchone()[0]
                origine = con.execute("SELECT origine FROM fait WHERE portee = ? ORDER BY fait_id LIMIT 1", (vers,)).fetchone()
                sortie.append({"strate": cle, "domaine": dom, "fiche": de, "intitule": f[0], "etablissement": f[1],
                               "uai": f[2], "noeud": vers, "ligne_source": n, "origine": origine[0] if origine else "",
                               "chiffres": json.dumps(chiffres(con, vers), ensure_ascii=False), "lien_fiche": f[3],
                               "verdict": "", "commentaire": ""})
    with (ici / "tirage_exact_code.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sortie[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(sortie)
    return comptes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=RACINE / "data/processed/base_etape_c.sqlite")
    args = ap.parse_args(argv)
    con = sqlite3.connect(f"file:{args.base}?mode=ro", uri=True)
    if not con.execute("SELECT 1 FROM lien WHERE statut = 'propose'").fetchone():
        # Plus rien à relire : les fichiers existants sont la trace de la dernière relecture, on ne les écrase pas.
        print("aucun lien à relire : relecture_liens.* conservés tels quels")
        n = 0
    else:
        n = relecture(con, ICI)
    comptes = tirage(con, ICI)
    print(f"relecture : {n} liens")
    print(json.dumps({"graine": GRAINE, "par_strate": comptes}, ensure_ascii=False, indent=1))
    (ICI / "tirage_exact_code.json").write_text(json.dumps({"graine": GRAINE, "par_strate": comptes}, ensure_ascii=False,
                                                           indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
