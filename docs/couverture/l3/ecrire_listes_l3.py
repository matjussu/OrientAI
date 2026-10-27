"""Listes de contrôle du lot L3 (ordre 2026-10-27-1345) : écrites par script, jamais tapées.

- `data/reference/domaines/l3_perimetre.csv` : chaque fiche qui entre par le lot L3, avec son domaine attendu :
  - licence ou BUT entré par sa filière (lignes `fili` de mode « mention » de la table d'inclusion) : clé d'affichage du
    secteur SISE de sa mention, lu dans InserSup (« Licence générale » ou « Bachelor universitaire de technologie »,
    alias relu de `alias_mention.csv` pour une licence), puis `affiche_comme.csv` (secteur, sinon discipline) ;
  - CPGE littéraire (règles L01 à L03 de la table A) : domaine de sa ligne d'inclusion.
  Une licence à intitulé de double diplôme (B182) a le statut d'affichage de sa ligne de `doubles_licences.csv` (proposé
  tant que la ligne n'est pas relue, ou absente) : son rangement en dépend.
  Limite assumée, comme pour les BTS (L1) : la liste relit les mêmes sources que la construction ; elle prouve que chaque
  fiche arrive avec ce domaine, pas que le secteur est juste. C'est la relecture groupée qui le tranche.
- `data/reference/domaines/base_avant_l3.csv` : les fiches de la base d'avant (P1) et leur domaine.
- `data/reference/domaines/l3_changements_domaine.csv` : les changements de domaine décidés depuis P1 (relectures 13645 :
  les masters MEEF passent de sciences humaines à « enseignement »).

    PYTHONPATH=. python docs/couverture/l3/ecrire_listes_l3.py <corpus_b2.json> <base_avant.sqlite>
"""
import csv
import json
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

from src.collect.graphe_domaines import EST_DOUBLE
from src.collect.inclusion import Inclusion
from src.collect.insertion import norme_libelle
from src.collect.mentions_decidees import MentionsDecidees
from src.collect.sources_officielles import chemin_verifie

RACINE = Path(__file__).resolve().parents[3]
DOM = RACINE / "data/reference/domaines"
TYPES = {"Licence générale": "Licence", "Bachelor universitaire de technologie": "BUT"}
REGLES_L3 = ("L01", "L02", "L03")


def lire(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def ecrire(nom: str, colonnes: list[str], lignes: list[dict]) -> None:
    with (DOM / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def main(corpus: str, base_avant: str) -> int:
    inc = Inclusion.charger()
    mentions = {t: defaultdict(set) for t in TYPES.values()}
    parent = {}
    for r in lire(chemin_verifie("insersup")):
        if r["sectdis"] in ("", "all"):
            continue
        parent[r["sectdis"]] = r["discipli"]
        if r["type_diplome_long"] in TYPES:
            mentions[TYPES[r["type_diplome_long"]]][norme_libelle(r["libelle_diplome"])].add(r["sectdis"])
    alias = {x["mention"]: x["libelle_insersup"] for x in lire(DOM / "alias_mention.csv")}
    aff = {(r["niveau"], r["code"]): (r["affichage"], r["statut"]) for r in lire(DOM / "affiche_comme.csv")
           if r["nomenclature"] == "sise"}
    doubles = {x["id"]: x for x in lire(DOM / "doubles_licences.csv")}
    decidees = MentionsDecidees.charger()     # lot L4 : mentions tranchées par Matteo (relecture L3, 13655)
    domaine_regle = {l["valeur"]: l for l in inc.lignes if l["critere"] == "regle" and l["valeur"] in REGLES_L3}
    def secteur(fili: str, mention: str) -> str | None:
        """Secteur SISE unique d'une mention (InserSup, alias relu, puis mention tranchée), ou None."""
        sect = mentions[fili].get(norme_libelle(mention), set())
        if not sect and fili == "Licence" and mention in alias:
            sect = mentions["Licence"].get(norme_libelle(alias[mention]), set())
        if len(sect) != 1 and (d := decidees.ligne(fili, mention)) and d["statut"] == "valide" and d["niveau"] == "sect":
            sect = {d["code"]}
        return next(iter(sect)) if len(sect) == 1 else None

    lignes, exclues, exclues_fil = [], defaultdict(int), defaultdict(int)
    for f in json.loads(Path(corpus).read_text(encoding="utf-8")):
        if f.get("source") not in ("parcoursup", "parcoursup_apprentissage"):
            continue
        fid = f"{'psup' if f['source'] == 'parcoursup' else 'psup_app'}:{f['cod_aff_form']}"
        if f.get("domaine_regle") in domaine_regle and f.get("domaine") == domaine_regle[f["domaine_regle"]]["domaine"]:
            # Lot L4 : statut de la ligne d'inclusion de la voie (validée en 13655), et non plus « propose » écrit ici.
            lignes.append({"id": fid, "domaine": f["domaine"], "affichage": domaine_regle[f["domaine_regle"]]["affichage"],
                           "source": f["domaine_regle"], "statut_affichage": domaine_regle[f["domaine_regle"]]["statut"]})
            continue
        fili = f.get("fili_code")
        if inc.par_domaine_ou_regle(f.get("domaine"), f.get("domaine_regle")) or inc.filis_postbac.get(fili) != "mention":
            continue
        mention = re.sub(r"\s*-\s*en apprentissage\s*$", "", f.get("filiere_detaillee") or "", flags=re.I)
        sect = mentions[fili].get(norme_libelle(mention), set())
        if not sect and fili == "Licence" and mention in alias:
            sect = mentions["Licence"].get(norme_libelle(alias[mention]), set())
        if len(sect) != 1 and (d := decidees.ligne(fili, mention)) and d["statut"] == "valide" and d["niveau"] == "sect":
            sect = {d["code"]}
        if len(sect) != 1:
            exclues[f"{fili}:secteur_{len(sect)}"] += 1
            exclues_fil[(fili, f"secteur_{len(sect)}", mention, ",".join(sorted(sect)))] += 1
            continue
        code = next(iter(sect))
        a = aff.get(("sect", code)) or aff.get(("disc", parent.get(code)))
        if not a:
            exclues[f"{fili}:sans_affichage"] += 1
            continue
        statut, affichage = a[1], a[0]
        if fili == "Licence" and EST_DOUBLE.search(f.get("nom") or ""):
            d = doubles.get(fid)
            statut = d["statut"] if d and d["classe"] in ("double_licence", "licence_plus_autre") else "propose"
            statut = statut if statut != "valide" else a[1]
            if d and d["classe"] == "double_licence":
                # Lot L4 (13655) : une double validée s'affiche sous ses deux mentions ; on attend au moins celle de sa
                # première mention, qui n'est pas toujours celle de la filière (« Chimie, Sciences de la vie », secteur 70
                # affiché Maths, rangée en chimie et en sciences de la vie).
                s1 = secteur(fili, d["mention_1"])
                a1 = (aff.get(("sect", s1)) or aff.get(("disc", parent.get(s1)))) if s1 else None
                if not a1:
                    raise ValueError(f"{fid} : première mention {d['mention_1']!r} sans affichage")
                affichage = a1[0]
        lignes.append({"id": fid, "domaine": a[0], "affichage": affichage, "source": f"MENTION:{code}",
                       "statut_affichage": statut})
    if not lignes:
        raise ValueError("liste vide : la preuve porterait sur zéro fiche")
    lignes.sort(key=lambda x: x["id"])
    with (RACINE / "docs/couverture/l3/mesures/l3_exclues.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(["fili", "cause", "mention", "secteurs", "formations"])
        w.writerows([*k, n] for k, n in sorted(exclues_fil.items()))
    ecrire("l3_perimetre.csv", ["id", "domaine", "affichage", "source", "statut_affichage"], lignes)
    con = sqlite3.connect(f"file:{base_avant}?mode=ro&immutable=1", uri=True)
    avant = [{"id": i, "domaine": d} for i, d in con.execute("SELECT id, domaine FROM formation ORDER BY id")]
    ecrire("base_avant_l3.csv", ["id", "domaine"], avant)
    meef = [{"id": i, "avant": d, "apres": "enseignement", "decision": "Matteo 13645 (MEEF en domaine neuf)"}
            for i, d in con.execute("SELECT id, domaine FROM formation WHERE espace = 'mm' AND filiere LIKE ? ORDER BY id",
                                    ("METIERS DE L'ENSEIGNEMENT, DE L'EDUCATION ET DE LA FORMATION (MEEF)%",))]
    if not meef:
        raise ValueError("aucun master MEEF dans la base d'avant : le changement décidé porterait sur zéro fiche")
    ecrire("l3_changements_domaine.csv", ["id", "avant", "apres", "decision"], meef)
    par = defaultdict(int)
    for x in lignes:
        par[x["source"].split(":")[0]] += 1
    print(json.dumps({"l3_perimetre": len(lignes), "par_source": par, "exclues": exclues, "base_avant": len(avant),
                      "changements": len(meef)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:3]))
