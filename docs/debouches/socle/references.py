"""Écrit les tables de référence du socle extraites d'une source (règle 13 iii : une liste d'identifiants s'extrait,
elle ne se tape pas). Lecture seule, 0 appel.

Sources :
- base de prod du 02/10 (fichier 338a2e7c6482) : champs de santé de portée nationale ou université, leur unité, leur
  définition (table `champ`) ;
- base d'avant le correctif des bachelors (`*.avant-fix-bachelors-2026-10-02`, hors git) : les 19 lignes InserSup que
  portaient les bachelors, pour poser leurs liens `rejete` (décision de Matteo, option a, 11253 ; go prod 11261) ;
- InserSup brut (verrouillé par sha) : la ligne exacte de chacune de ces 19, pour la clé de son noeud.

Écrit dans `data/reference/debouches/` : `indicateurs.csv`, `projection_lecture.csv`, `compatibilite.csv`, et
`liens_releves.csv` seulement s'il n'existe pas (ce fichier porte ensuite des décisions humaines : on ne l'écrase
jamais).

Usage : .venv/bin/python docs/debouches/socle/references.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))

from src.collect.corpus_etape_b import lire_csv  # noqa: E402
from src.collect.sources_officielles import chemin_verifie  # noqa: E402

BASE = RACINE / "data/processed/base_etape_c.sqlite"
BASE_SHA = "338a2e7c6482"
AVANT = RACINE / "data/processed/base_etape_c.sqlite.avant-fix-bachelors-2026-10-02"
SORTIE = RACINE / "data/reference/debouches"

# Indicateurs d'insertion : un nom générique, l'horizon en qualificatif (contrat 2.4). Colonnes d'origine :
# src/collect/insertion.py (_ligne_insersup, _inserjeunes). Définitions tirées des colonnes de la source.
INSERTION = [
    # indicateur, famille, unité, définition, ce qu'il ne dit pas
    ("taux_emploi", "insertion", "%",
     "InserJeunes : part des sortants de la formation en emploi salarié en France, n mois après la sortie.",
     "Ne compte pas les élèves qui poursuivent leurs études ; ne dit rien de la nature ni de la durée du contrat."),
    ("taux_poursuite_etudes", "poursuite", "%",
     "InserJeunes : part des inscrits en dernière année qui poursuivent des études l'année suivante.",
     "Ne dit pas dans quelle formation."),
    ("taux_emploi_salarie_fr", "insertion", "%",
     "InserSup : part des sortants diplômés en emploi salarié en France, n mois après le diplôme.",
     "Ne compte ni les poursuivants ni l'emploi non salarié ou à l'étranger."),
    ("taux_emploi_stable", "insertion", "%",
     "InserSup : part des sortants diplômés en emploi stable (CDI, fonctionnaire, non salarié), n mois après le diplôme.",
     "Ne compte pas les poursuivants."),
    ("salaire_median_net", "insertion", "eur_net_mensuel",
     "InserSup : salaire net mensuel médian des sortants en emploi salarié, n mois après le diplôme (salaire_q2).",
     "Médiane des salariés seulement ; ne décrit pas les non-salariés."),
    ("effectif_sortants", "insertion", "effectif",
     "InserSup : nombre de diplômés qui n'ont pas poursuivi d'études (nb_sortants).",
     "Dénombrement, pas un taux."),
    ("effectif_poursuivants", "poursuite", "effectif",
     "InserSup : nombre de diplômés qui ont poursuivi des études (nb_poursuivants).",
     "Ne dit pas dans quelle formation."),
]
# (indicateur, horizon) -> colonne d'insertion_ligne ; l'ordre est celui des listes non_diffuse des lignes d'origine
# (InserJeunes puis InserSup, insertion.py).
PROJECTION_INSERTION = [
    ("taux_emploi", 6, "taux_emploi_6m"), ("taux_emploi", 12, "taux_emploi_12m"),
    ("taux_poursuite_etudes", None, "taux_poursuite_etudes"),
    ("taux_emploi_salarie_fr", 6, "taux_emploi_salarie_fr_6m"), ("taux_emploi_salarie_fr", 12, "taux_emploi_salarie_fr_12m"),
    ("taux_emploi_salarie_fr", 18, "taux_emploi_salarie_fr_18m"), ("taux_emploi_stable", 12, "taux_emploi_stable_12m"),
    ("salaire_median_net", 12, "salaire_median_net_12m_eur"),
    ("effectif_sortants", 12, "effectif_sortants"), ("effectif_poursuivants", 12, "effectif_poursuivants"),
]
# Axe niveau (contrat 6.1) pour les seules sources présentes ; type_source = type que la source donne au noeud.
MATRICE_INSERTION = [
    (("taux_emploi", "taux_poursuite_etudes"), "BTS", "bts", "psup"),
    (("taux_emploi_salarie_fr", "taux_emploi_stable", "salaire_median_net", "effectif_sortants", "effectif_poursuivants"),
     "but", "but", "psup"),
    (("taux_emploi_salarie_fr", "taux_emploi_stable", "salaire_median_net", "effectif_sortants", "effectif_poursuivants"),
     "Licence générale", "licence", "psup"),
    (("taux_emploi_salarie_fr", "taux_emploi_stable", "salaire_median_net", "effectif_sortants", "effectif_poursuivants"),
     "Formation ingénieur", "ingenieur_cycle", "psup"),
]
FAMILLE_SANTE = {"passage": "reussite", "effectif": "reussite", "capacites": "capacite", "sante.capacites": "capacite",
                 "sante.passage": "reussite", "sante.reforme": "contexte"}


def ecrire(nom: str, entetes: list[str], lignes: list[list]) -> None:
    with (SORTIE / nom).open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(entetes)
        w.writerows(lignes)
    print(f"{nom} : {len(lignes)} lignes")


def famille(champ: str) -> str:
    return next(f for p, f in sorted(FAMILLE_SANTE.items(), key=lambda x: -len(x[0])) if champ.startswith(p))


def main() -> int:
    sha = hashlib.sha256(BASE.read_bytes()).hexdigest()[:12]
    if sha != BASE_SHA:
        print(f"base {sha} != {BASE_SHA} attendue", file=sys.stderr)
        return 1
    con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)
    sante = con.execute(
        "SELECT v.champ, v.portee, group_concat(DISTINCT coalesce(v.unite, '')), ch.definition, ch.ne_dit_pas "
        "FROM valeur v JOIN champ ch ON ch.champ = v.champ WHERE v.portee IN ('nationale', 'universite') "
        "AND v.statut = 'disponible' GROUP BY v.champ, v.portee ORDER BY v.champ").fetchall()
    for champ, _, unites, _, _ in sante:
        if "," in unites:
            raise SystemExit(f"{champ} : plusieurs unités {unites}")
    indicateurs = [[i, f, u, "diplome_etablissement", d, n] for i, f, u, d, n in INSERTION]
    indicateurs += [[c, famille(c), u or "texte", "filiere" if p == "nationale" and c != "sante.reforme_2027"
                     else ("national" if p == "nationale" else "etablissement"), d, n] for c, p, u, d, n in sante]
    ecrire("indicateurs.csv", ["indicateur", "famille", "unite", "type_portee", "definition", "ne_dit_pas"],
           sorted(indicateurs))

    projection = [[i, "" if h is None else h, "insertion", col, rang] for rang, (i, h, col) in enumerate(PROJECTION_INSERTION, 1)]
    projection += [[c, "", "valeur", c, 0] for c, *_ in sante]
    ecrire("projection_lecture.csv", ["indicateur", "horizon_mois", "cible", "colonne", "ordre"], projection)

    matrice = [[i, ts, tf, e] for inds, ts, tf, e in MATRICE_INSERTION for i in inds]
    for c, p, *_ in sante:
        sources = (("national",) if c == "sante.reforme_2027" else ("PASS", "LAS")) if p == "nationale" else ("universite_panel",)
        for ts in sources:
            for tf in (("pass", "las") if ts in ("national", "universite_panel") else (ts.lower(),)):
                matrice.append([c, ts, tf, "psup"])
    ecrire("compatibilite.csv", ["indicateur", "type_source", "type_formation", "espace"], sorted(matrice))

    liens = SORTIE / "liens_releves.csv"
    if liens.exists():
        print("liens_releves.csv existe : pas écrasé (décisions humaines)")
        return 0
    brut = lire_csv(chemin_verifie("insersup"))
    index: dict[tuple, list[dict]] = {}
    for r in brut:
        index.setdefault((r["diplome"], r["uo_lib"], r["libelle_diplome"], r["promo"]), []).append(r)
    avant = sqlite3.connect(f"file:{AVANT}?mode=ro", uri=True)
    apres = {r[0] for r in con.execute("SELECT id FROM valeur WHERE champ = 'insertion' AND rattachement = 'niveau_ingenieur'")}
    lignes = []
    for fid, promo, per in avant.execute(
            "SELECT i.id, i.promotion, i.perimetre_json FROM insertion_ligne i JOIN formation f ON f.id = i.id "
            "WHERE f.type = 'ecole_ingenieur' ORDER BY i.id"):
        if fid not in apres:
            continue
        p = json.loads(per)
        m = index.get((p["code_diplome_sise"], p["etablissement"], p["diplome"], promo), [])
        if len(m) != 1:
            raise SystemExit(f"{fid} : {len(m)} lignes InserSup pour {p}")
        r = m[0]
        lignes.append([fid, f"de:insersup:{r['id_paysage_actuel']}:{r['diplome']}", "releve_de", "rejete", "niveau_ingenieur",
                       "Matteo (11253, option a ; go prod 11261)", "2026-10-02",
                       "docs/correctifs/2026-10-02-bachelors-ingenieur/RAPPORT.md",
                       "niveau : un bachelor (bac + 3) ne reçoit pas l'insertion du diplôme d'ingénieur de son école"])
    if len(lignes) != 19:
        raise SystemExit(f"{len(lignes)} bachelors retrouvés, 19 attendus")
    ecrire("liens_releves.csv", ["de", "vers", "nature", "statut", "regle_id", "relu_par", "relu_le", "preuve", "motif"], lignes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
