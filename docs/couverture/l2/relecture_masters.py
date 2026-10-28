"""Relecture GROUPÉE du lot L2 (masters) pour Matteo, en une séance (ordre 2026-10-27-1310) : lecture seule, 0 appel.

    PYTHONPATH=. python docs/couverture/l2/relecture_masters.py <base_etape_c.sqlite>

Écrit `docs/couverture/l2/RELECTURE-masters.md` et `docs/couverture/l2/relecture/*.csv`. Tout vient des tables et de la
base, aucun libellé ni chiffre tapé. Recos mécaniques, écrites avant la liste :
- insertion (règle paysage_mention_master) : « valider pour tous les domaines neufs » ; échantillon de 30 rattachements
  tirés au hasard (graine 20261027), au moins deux par domaine, pour juger la règle ;
- noeud de mention pris du libellé MonMaster exact (mentions absentes de l'annexe 2026) : « valider » ;
- frontières (MEEF, mentions de santé rangées en sciences de la vie, AEI, théologie, affichages proposés) : « à trancher »,
  avec ce que la base fait aujourd'hui ;
- métiers : règle R1 (11546), un métier dont le niveau d'accès Onisep est inférieur à bac + 2 est « reco : retirer ».
"""
from __future__ import annotations

import csv
import random
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2, tableau  # noqa: E402

ICI = Path(__file__).parent
ANCIENS = ("informatique", "sciences_fondamentales", "eco_gestion")
GRAINE, TAILLE = 20261027, 30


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
    q = b.q
    aff_lib = {r["cle"]: r["libelle"] for r in lire(RACINE / "data/reference/domaines/affichage.csv")}
    neufs = {i: d for i, d in q(f"SELECT id, domaine FROM formation WHERE espace = 'mm' AND domaine NOT IN {ANCIENS}")}
    md = ["# Relecture groupée du lot masters (L2), pour Matteo", "",
          "Une séance, quatre sections. Réponds section par section : « ok » (toutes les recos) ou les lignes à changer. "
          "Rien de ce qui suit n'est montré à un élève avant ta réponse ; elle est recopiée dans les tables avec son numéro. "
          f"Masters neufs : {len(neufs)}. Détail : `relecture/*.csv`.", ""]

    # 1. Insertion : une décision pour tous les domaines neufs.
    lignes = [dict(zip(("fiche", "domaine", "etablissement", "mention", "ligne_insersup", "promotion", "sortants",
                        "taux_emploi_12_mois"), r)) for r in q(f"""
        SELECT l.de, f.domaine, f.etablissement, f.filiere, n.libelle,
               (SELECT max(millesime) FROM fait WHERE portee = l.vers),
               (SELECT valeur_num FROM fait WHERE portee = l.vers AND indicateur = 'effectif_sortants' AND courant = 1),
               (SELECT CASE WHEN non_diffuse = 1 THEN 'non diffusé' ELSE valeur_num END FROM fait WHERE portee = l.vers
                   AND indicateur = 'taux_emploi_salarie_fr' AND horizon_mois = 12 AND courant = 1)
        FROM lien l JOIN formation f ON f.id = l.de JOIN noeud n ON n.noeud_id = l.vers
        WHERE l.regle_id = 'paysage_mention_master' AND l.statut = 'propose' AND f.domaine NOT IN {ANCIENS}
          AND n.libelle NOT LIKE '%promotion 2022' ORDER BY l.de""")]
    par_dom = defaultdict(list)
    for x in lignes:
        par_dom[x["domaine"]].append(x)
    rng = random.Random(GRAINE)
    tires = [y for _, v in sorted(par_dom.items()) for y in rng.sample(v, min(2, len(v)))]
    reste = [x for x in lignes if x not in tires]
    tires += rng.sample(reste, max(0, TAILLE - len(tires)))
    tires.sort(key=lambda x: (x["domaine"], x["mention"], x["fiche"]))
    maths_11360 = q(f"""SELECT count(DISTINCT l.de) FROM lien l JOIN formation f ON f.id = l.de
        WHERE l.regle_id = 'paysage_mention_master' AND l.statut = 'valide' AND l.relu_par = 'Matteo (11360)'
        AND f.domaine NOT IN {ANCIENS}""")[0][0]
    ecrire("1_insertion_echantillon.csv", tires)
    md += [f"## 1. Insertion des masters neufs : une décision pour {len({x['fiche'] for x in lignes})} masters "
           f"({len(lignes)} rattachements, {len(par_dom)} domaines)", "",
           "Même règle que tes validations par domaine (maths 11360, info 11784, éco 13521) : la ligne InserSup du même "
           "établissement et de la même mention. Échantillon de 30, au moins deux par domaine, pour en juger. "
           "Reco : valider pour tous les domaines neufs en une ligne.", "",
           tableau(tires, ["fiche", "domaine", "etablissement", "mention", "ligne_insersup", "sortants",
                           "taux_emploi_12_mois"]), "",
           f"**À confirmer** : {maths_11360} masters neufs rangés « Maths » par leur secteur SISE (pluridisciplinaire "
           "sciences fondamentales) lisent déjà ta validation 11360 du périmètre maths : leur insertion est montrée. "
           "Reco : confirmer (ta décision visait le périmètre).", "",
           "Réponse : ok / non / lignes fausses.", ""]

    # 2. Noeuds de mention pris du libellé MonMaster.
    mm = defaultdict(int)
    for (vers,) in q("SELECT vers FROM lien WHERE regle_id = 'mention_master_monmaster_2025'"):
        mm[vers] += 1
    l2 = [{"mention": b.libelle.get(v, v), "masters": n} for v, n in sorted(mm.items(), key=lambda x: -x[1])]
    ecrire("2_mentions_monmaster.csv", l2)
    md += [f"## 2. Mentions absentes de l'annexe 2026, prises du libellé MonMaster exact : {len(l2)} mentions, "
           f"{sum(x['masters'] for x in l2)} masters", "",
           "L'annexe des compatibilités licence-master 2026 ne les cite pas (MEEF en tête). MonMaster ne publie que des "
           "masters nationaux, sous leur mention : le noeud de mention est pris de ce libellé, sans rapprochement. Sans "
           "cette règle, ces masters n'ont ni métier ni suite par la mention. Reco : valider.", "",
           tableau(l2, ["mention", "masters"]), "", "Réponse : ok / non.", ""]

    # 3. Frontières.
    frontieres = []
    for etiquette, cond in (("MEEF (métiers de l'enseignement)", "f.filiere LIKE 'METIERS DE L''ENSEIGNEMENT%'"),
                            ("mentions de santé rangées par leur discipline", "(f.filiere LIKE '%SANTE%' OR f.filiere LIKE '%MEDIC%')"),
                            ("théologie", "f.filiere LIKE '%THEOLOGIE%'")):
        for dom, n in q(f"SELECT f.domaine, count(*) FROM formation f WHERE f.espace = 'mm' AND f.domaine NOT IN "
                        f"{ANCIENS} AND {cond} GROUP BY 1 ORDER BY 2 DESC"):
            frontieres.append({"frontiere": etiquette, "range_aujourd_hui": aff_lib.get(dom, dom), "masters": n,
                               "reco": "à trancher"})
    exclus = q("SELECT valeur FROM meta WHERE cle = 'comptes_construction'")[0][0]
    import json
    n_aei = json.loads(exclus).get("masters_exclus:ADMINISTRATION ET ECHANGES INTERNATIONAUX", 0)
    frontieres.append({"frontiere": "AEI (administration et échanges internationaux)", "range_aujourd_hui": "exclue (13369)",
                       "masters": n_aei, "reco": "à trancher (droit ou éco-gestion)"})
    # Affichages proposés : la ligne qui affiche chaque master est lue dans mm_perimetre.csv (statut_affichage), écrite
    # par la même règle que la construction ; un master rangé en secteur s'affiche par sa discipline (disc 33, maths).
    proposes = defaultdict(int)
    for x in lire(RACINE / "data/reference/domaines/mm_perimetre.csv"):
        if x["statut_affichage"] == "propose" and x["domaine"] not in ANCIENS:
            proposes[(x["secteur"], x["affichage"])] += 1
    for (secteur, cle), n in sorted(proposes.items(), key=lambda x: -x[1]):
        frontieres.append({"frontiere": f"affichage proposé : secteur SISE « {secteur} »",
                           "range_aujourd_hui": aff_lib.get(cle, cle) + " (proposé, non montré)", "masters": n,
                           "reco": "valider" if cle in ("ingenieur", "maths") else "à trancher"})
    ecrire("3_frontieres.csv", frontieres)
    md += [f"## 3. Frontières : {len(frontieres)} lignes", "",
           "Ce que la base fait aujourd'hui, et la question. Un affichage « proposé » n'est pas montré : ces masters "
           "existent mais ne sortent pas d'un filtre par domaine.", "",
           tableau(frontieres, ["frontiere", "range_aujourd_hui", "masters", "reco"]), "",
           "Réponse : un domaine par ligne, ou ok.", ""]

    # 4. Métiers par mention.
    mentions = defaultdict(set)
    for de, vers in q("SELECT de, vers FROM lien WHERE nature = 'releve_de' AND vers LIKE 'dn:master:%'"):
        if de in neufs:
            mentions[vers].add(de)
    l4, sans, r1_total = [], [], 0
    for n, fids in sorted(mentions.items(), key=lambda x: -len(x[1])):
        ms = [m for m in b.metiers(n) if m["statut"] == "propose"]
        if not b.metiers(n):
            sans.append({"mention": b.libelle.get(n, n), "masters": len(fids)})
            continue
        if not ms:
            continue
        r1 = [m for m in ms if sous_bac2(m["acces"])]
        r1_total += len(r1)
        l4.append({"mention": b.libelle.get(n, n), "masters": len(fids), "metiers": len(ms), "sous_bac2": len(r1),
                   "liste": ", ".join(m["metier"] for m in ms),
                   "reco": f"valider, retirer {len(r1)} (R1)" if r1 else "valider"})
    ecrire("4_metiers_par_mention.csv", l4)
    ecrire("4b_mentions_sans_metier.csv", sans)
    md += [f"## 4. Métiers par mention : {len(l4)} mentions, {sum(x['metiers'] for x in l4)} métiers proposés, "
           f"{r1_total} sous bac + 2 (R1)", "",
           "Source : Onisep, Idéo-Fiches métiers du 15/09/2026 (la fiche métier cite la mention comme formation minimale "
           "requise). Règle R1 de ton 05/10 (licences et masters) appliquée telle quelle. Liste complète des métiers dans le "
           "CSV.", "", tableau(l4, ["mention", "masters", "metiers", "sous_bac2", "reco"]), "",
           f"**Sans métier** : {len(sans)} mentions ({sum(x['masters'] for x in sans)} masters), aucune formation Onisep "
           "trouvée par libellé exact (liste : `relecture/4b_mentions_sans_metier.csv`). Rien à valider ici ; un rapprochement "
           "par alias se proposerait mention par mention.", "", "Réponse : ok (recos, R1 compris) / lignes à changer.", ""]
    (ICI / "RELECTURE-masters.md").write_text("\n".join(md), encoding="utf-8")
    print({"insertion_echantillon": len(tires), "mentions_monmaster": len(l2), "frontieres": len(frontieres),
           "mentions_metiers": len(l4), "r1": r1_total, "sans_metier": len(sans), "maths_11360": maths_11360})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
