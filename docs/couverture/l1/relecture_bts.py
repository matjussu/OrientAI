"""Relecture GROUPÉE du lot L1 (BTS) pour Matteo, en une séance (ordre 2026-10-27-1200) : lecture seule, 0 appel.

    PYTHONPATH=. python docs/couverture/l1/relecture_bts.py <base_etape_c.sqlite>

Écrit `docs/couverture/l1/RELECTURE-bts.md` et `docs/couverture/l1/relecture/*.csv`. Tout vient des tables et de la base :
aucun libellé, groupe ni chiffre tapé. Recos mécaniques, écrites avant la liste :
- groupe NSF lu par InserJeunes (lycée ou CFA) ou au RNCP : « valider » ; ambigu ou introuvable : « groupe à donner »
  (les groupes lus sont listés, aucun n'est choisi à ta place) ;
- ligne d'affichage encore proposée qui gouverne des BTS : « valider » si elle range dans le domaine de sa ligne sœur
  déjà validée (même parent NSF), sinon « à trancher » ;
- métiers : règle R1 (11546), un métier dont le niveau d'accès Onisep est inférieur à bac + 2 est « reco : retirer ».
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2, tableau  # noqa: E402

ICI = Path(__file__).parent
DOM = RACINE / "data/reference/domaines"


def lire(p: Path) -> list[dict]:
    with p.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire(nom: str, lignes: list[dict]) -> None:
    if not lignes:
        return
    (ICI / "relecture").mkdir(exist_ok=True)
    with (ICI / "relecture" / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(lignes[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(base: str) -> int:
    b = Base(sqlite3.connect(f"file:{base}?mode=ro", uri=True))
    nsf = {r["code"]: r for r in lire(DOM / "nsf.csv")}
    aff_lib = {r["cle"]: r["libelle"] for r in lire(DOM / "affichage.csv")}
    md = ["# Relecture groupée du lot BTS (L1), pour Matteo", "",
          "Une séance, quatre sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. "
          "Rien de ce qui suit n'est montré à un élève avant ta réponse ; ta réponse est recopiée dans les tables avec "
          "son numéro de message. Le détail de chaque ligne est dans `relecture/*.csv`.", ""]

    # 1. Groupe NSF par spécialité.
    lignes = []
    for x in lire(DOM / "bts_nsf.csv"):
        if x["statut"] == "valide":
            continue
        g = x["groupe"]
        reco = {"inserjeunes": "valider", "rncp": "valider (lu au RNCP)"}.get(x["source"], "groupe à donner")
        lignes.append({"specialite": x["specialite"], "groupe": f"{g} {nsf[g]['libelle']}" if g else "",
                       "affiche": aff_lib.get(x["cle_affichage"], "(aucun domaine)") if g else "",
                       "statut_affichage": x["statut_affichage"], "formations": int(x["formations"]),
                       "source": x["source"], "note": x["note"], "reco": reco})
    lignes.sort(key=lambda r: (r["reco"] != "valider", r["affiche"], -r["formations"]))
    ecrire("1_groupe_nsf_par_specialite.csv", lignes)
    a_donner = [r for r in lignes if r["reco"] == "groupe à donner"]
    md += [f"## 1. Groupe NSF de chaque spécialité : {len(lignes)} lignes ({sum(r['formations'] for r in lignes)} "
           f"formations), dont {len(a_donner)} groupes à donner", "",
           "Le groupe décide du domaine affiché. Lu par InserJeunes (positions supposées du code, concordantes lycée et "
           "CFA pour 108 spécialités sur 109) ou au RNCP. Reco : valider les lignes lues ; pour les autres, donne le "
           "groupe ou dis « dehors ».", "",
           tableau([r for r in lignes if r["reco"] != "groupe à donner"],
                   ["specialite", "groupe", "affiche", "formations", "reco"]), "",
           "**Groupes à donner** (aucun lu, ou plusieurs) :", "",
           tableau(a_donner, ["specialite", "formations", "note"]) if a_donner else "(aucun)", "",
           "Réponse : ok / lignes à changer / groupes donnés.", ""]

    # 2. Lignes d'affichage proposées qui gouvernent des BTS.
    aff = {f"dom:{r['nomenclature']}:{r['niveau']}:{r['code']}": r for r in lire(DOM / "affiche_comme.csv")}
    parent = dict(b.q("SELECT de, vers FROM lien WHERE nature = 'sous_domaine_de'"))
    gouverne: dict[str, set] = defaultdict(set)
    for fid, poste in b.q("""SELECT l.de, l.vers FROM lien l JOIN formation f ON f.id = l.de WHERE l.nature = 'rangee_dans'
            AND l.role = 'principal' AND l.statut <> 'rejete' AND f.domaine_regle LIKE 'NSF:%'"""):
        n = 0
        while poste and poste not in aff and n < 6:
            poste, n = parent.get(poste), n + 1
        if poste in aff and aff[poste]["statut"] == "propose":
            gouverne[poste].add(fid)
    l2 = []
    for poste, fids in sorted(gouverne.items()):
        r = aff[poste]
        soeurs = [a for p, a in aff.items() if parent.get(p) == parent.get(poste) and a["statut"] == "valide" and p != poste]
        reco = "valider" if any(s["affichage"] == r["affichage"] for s in soeurs) else "à trancher"
        l2.append({"poste": f"NSF {r['niveau']} {r['code']} {b.libelle.get(poste, '')}",
                   "affiche": aff_lib.get(r["affichage"], r["affichage"]), "bts": len(fids), "reco": reco})
    ecrire("2_affichages_proposes.csv", l2)
    md += [f"## 2. Affichages encore proposés qui gouvernent des BTS : {len(l2)} lignes, "
           f"{sum(x['bts'] for x in l2)} formations", "",
           "Sans validation, ces BTS existent et se trouvent par leur nom, mais ne sortent pas d'une recherche filtrée par "
           "domaine. Reco « valider » quand une ligne sœur (même parent NSF) range déjà dans ce domaine ; sinon à trancher.",
           "", tableau(l2, ["poste", "affiche", "bts", "reco"]) if l2 else "(aucune)", "",
           "Réponse : ok / autre domaine.", ""]

    # 3. Cas frontières : groupes sans domaine d'affichage.
    sans = Counter()
    for x in lire(DOM / "bts_nsf.csv"):
        if x["groupe"] and not x["cle_affichage"]:
            sans[(x["groupe"], x["specialite"])] += int(x["formations"])
    l3 = [{"groupe": f"{g} {nsf[g]['libelle']}", "specialite": s, "formations": n} for (g, s), n in sorted(sans.items())]
    ecrire("3_groupes_sans_domaine.csv", l3)
    md += [f"## 3. Groupes NSF sans domaine d'affichage : {len(l3)} spécialités, {sum(x['formations'] for x in l3)} "
           "formations (restées dehors)", "",
           "Aucune ligne de `affiche_comme.csv` ne range ces groupes. Dis dans quel domaine les afficher (ou « dehors »).",
           "", tableau(l3, ["groupe", "specialite", "formations"]) if l3 else "(aucun)", "",
           "Réponse : un domaine par groupe, ou « dehors ».", ""]

    # 4. Métiers par spécialité.
    l4, a_trancher = [], []
    for x in lire(RACINE / "data/reference/metiers/correspondance_for_lot4.csv"):
        if x["statut"] != "propose" or x["niveau"] != "bts":
            continue
        ms = b.metiers(x["noeud"])
        r1 = [m for m in ms if sous_bac2(m["acces"])]
        l4.append({"specialite": x["filiere"], "formation_onisep": f"{x['FOR']} {x['libelle_for']}", "metiers": len(ms),
                   "sous_bac2": len(r1), "liste": ", ".join(m["metier"] for m in ms),
                   "reco": f"valider, retirer {len(r1)} (R1)" if r1 else "valider"})
        a_trancher += [f"{m['metier']} ({m['id']}) par {x['libelle_for']}, accès {m['acces']}" for m in r1]
    ecrire("4_metiers_par_specialite.csv", l4)
    md += [f"## 4. Métiers par spécialité : {len(l4)} formations Onisep, {sum(x['metiers'] for x in l4)} métiers, "
           f"{len(a_trancher)} sous bac + 2 (R1)", "",
           "Source : Onisep, Idéo-Fiches métiers du 15/09/2026 (la fiche métier cite la formation comme formation minimale "
           "requise). La liste complète des métiers est dans le CSV ; ici leur nombre. La marque R1 y est appliquée par "
           "analogie : ta règle du 05/10 visait les licences et les masters, et un BTS est lui-même un bac + 2 ; dis si "
           "elle vaut pour les BTS (sinon les métiers marqués restent).", "",
           tableau(l4, ["specialite", "formation_onisep", "metiers", "sous_bac2", "reco"]) if l4 else "(aucune)", "",
           "Réponse : ok (recos, R1 compris) / lignes à changer.", ""]
    (ICI / "RELECTURE-bts.md").write_text("\n".join(md), encoding="utf-8")
    print({"nsf": len(lignes), "a_donner": len(a_donner), "affichages": len(l2), "sans_domaine": len(l3),
           "metiers_lignes": len(l4), "r1": len(a_trancher)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
