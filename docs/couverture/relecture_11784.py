"""Recopie de la relecture de Matteo sur la liste des lots 1 et 2 (`docs/couverture/RELECTURE-lots-1-2.md`) dans les
fichiers de relecture. Rejouable : réécrit les mêmes valeurs, n'efface aucune ligne d'une autre relecture.

    PYTHONPATH=. .venv/bin/python docs/couverture/relecture_11784.py --base <base construite AVANT la recopie>

Messages, relayés mot pour mot par Jarvis le 07/10/2026 : Matteo 11782 « Ok je viens de lire le lots 1 et 2 moi je trouve
ça bien ! Tu en penses quoi toi ? » ; Jarvis 11783 propose quatre points ; Matteo 11784 « Ok pour les 4 ». Les quatre :
1. santé et info : tous les diplômes et mentions de la liste (sections 1 et 2, alias MIAGE compris) valides, sauf deux
   métiers retirés : MET.7819 du diplôme d'État d'infirmier, MET.44 de la licence Lettres ;
2. MET.771 gardé par le BTS biologie médicale (rien à écrire : il suit sa mention) ;
3. secondes mentions des doubles info : les 6 de Paris-Saclay rejetées, les 4 autres validées ;
4. insertion des masters info : l'échantillon de 30 (graine 20261007) validé, donc la règle `paysage_mention_master`
   validée pour le périmètre info, pas au-delà.
P6 : le relecteur est Matteo, nommé avec son message ; ce script ne décide rien. Les mentions relues sont relues dans la
base (celles de la liste), les identifiants relayés sont vérifiés contre leur libellé.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3
from pathlib import Path

from src.collect import correspondance_sante as cs
from src.collect.graphe_fil_maths import id_mention

RACINE = Path(__file__).resolve().parents[2]
REF = RACINE / "data/reference/metiers"
FIL = RACINE / "data/reference/debouches"
ICI = Path(__file__).parent
QUI, QUAND, MESSAGE = "Matteo", "2026-10-07", "11782, 11784"
QUI_FIL = "Matteo (11784)"
NOTE = "liste docs/couverture/RELECTURE-lots-1-2.md, point {} de Jarvis 11783, « Ok pour les 4 » (11784)"
RETRAITS = [  # (mention, métier, libellé Onisep relayé par Jarvis)
    ("dn:diplome_etat:INFIRMIER", "met:MET.7819", "assistant/e médical/e"),
    ("dn:licence:LETTRES", "met:MET.44", "responsable d'équipe ou de projet en bibliothèque-médiathèque"),
]
SECONDES = {"rejeter": {"psup:28852", "psup:28912", "psup:28930"},
            "valider": {"psup:23564", "psup:28456", "psup:47187", "psup:47244"}}


def lire(p: Path) -> tuple[list[str], list[dict]]:
    """Une note écrite sans guillemets autour de ses « ; » (alias MIAGE, 07/10) déborde en colonnes sans nom : elle est
    recollée dans la dernière colonne, et réécrite entre guillemets."""
    with p.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        cols, lignes = list(r.fieldnames or []), list(r)
    for x in lignes:
        if None in x:
            x[cols[-1]] = ";".join([x[cols[-1]], *x.pop(None)])
    return cols, lignes


def ecrire(p: Path, cols: list[str], lignes: list[dict]) -> None:
    """Écrit à côté puis remplace : un échec au milieu ne laisse pas un fichier à moitié écrit (vu le 07/10 : une ligne
    perdue et une autre doublée par une écriture interrompue)."""
    tmp = p.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)
    tmp.replace(p)


def remplacer(lignes: list[dict], cle, neuves: list[dict]) -> list[dict]:
    """Remplace les lignes de même clé, ajoute les autres, garde toutes celles d'avant (ordre conservé)."""
    par = {cle(x): x for x in neuves}
    out = [par.pop(cle(x), x) for x in lignes]
    return out + list(par.values())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True, help="base construite avant la recopie (lecture seule)")
    a = ap.parse_args()
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    q = lambda sql, *x: con.execute(sql, x).fetchall()  # noqa: E731

    # 1. Table santé : les 14 lignes valides.
    table = cs.lire()
    assert len(table) == 14, len(table)
    for x in table:
        x.update(statut="valide", relu_par=QUI, relu_le=QUAND, message=MESSAGE)
    cs.ecrire(table)
    sante = {x["noeud"] for x in table}

    # 1. Mentions des sections 1 et 2 : celles dont un lien métier était à relire dans la base de la liste.
    mentions = [r for r in q("SELECT DISTINCT l.de, n.libelle, n.type_formation FROM lien l JOIN noeud n ON n.noeud_id "
                             "= l.de WHERE l.nature = 'accessible_avec' AND l.statut = 'propose' ORDER BY l.de")]
    assert {m for m, _, _ in mentions} >= sante and len(mentions) == 21, (len(mentions), sante - {m for m, *_ in mentions})
    cols, lignes = lire(REF / "relecture_mentions.csv")
    neuves = [{"mention_noeud": m, "libelle": lib, "niveau": niv, "statut": "valide", "relu_par": QUI,
               "relu_le": QUAND, "message": MESSAGE, "note": NOTE.format(1)} for m, lib, niv in mentions]
    ecrire(REF / "relecture_mentions.csv", cols, remplacer(lignes, lambda x: x["mention_noeud"], neuves))

    # 1. Alias MIAGE (section 2, « à relire aussi »).
    cols, lignes = lire(REF / "alias_mention_metier.csv")
    miage = [x for x in lignes if x["FOR"] == "FOR.10998"]
    assert len(miage) == 1 and all(x["statut"] == "valide" or x["FOR"] == "FOR.10998" for x in lignes), lignes
    for x in miage:
        x.update(statut="valide", relu_par=QUI, relu_le=QUAND)
    ecrire(REF / "alias_mention_metier.csv", cols, lignes)

    # 1. Deux retraits, vérifiés contre leur libellé.
    cols, lignes = lire(REF / "liens_metiers_decides.csv")
    neuves = []
    for mention, met, libelle in RETRAITS:
        assert q("SELECT n.libelle FROM lien l JOIN noeud n ON n.noeud_id = l.vers WHERE l.de = ? AND l.vers = ? AND "
                 "l.nature = 'accessible_avec'", mention, met) == [(libelle,)], (mention, met)
        neuves.append({"mention_noeud": mention, "metier": met, "libelle": libelle, "statut": "rejete", "relu_par": QUI,
                       "relu_le": QUAND, "message": MESSAGE, "note": NOTE.format(1)})
    ecrire(REF / "liens_metiers_decides.csv", cols, remplacer(lignes, lambda x: (x["mention_noeud"], x["metier"]), neuves))

    # 3. Secondes mentions : une décision par lien, lue dans la liste relue.
    with (ICI / "relecture/3_secondes_mentions_info.csv").open(encoding="utf-8", newline="") as fh:
        liste = list(csv.DictReader(fh, delimiter=";"))
    assert len(liste) == 10
    cols, lignes = lire(FIL / "liens_fil_decides.csv")
    neuves = []
    for x in liste:
        verbe = x["reco"].split(" :", 1)[0]
        assert x["fiche"] in SECONDES[verbe], (x["fiche"], verbe)
        neuves.append({"de": x["fiche"], "vers": id_mention("licence", x["seconde_mention"]),
                       "regle_id": "seconde_mention_double_licence",
                       "statut": "rejete" if verbe == "rejeter" else "valide", "relu_par": QUI_FIL, "relu_le": QUAND,
                       "note": f"{x['reco']} ; " + NOTE.format(3)})
    assert sum(n["statut"] == "rejete" for n in neuves) == 6
    ecrire(FIL / "liens_fil_decides.csv", cols,
           remplacer(lignes, lambda x: (x["de"], x["vers"], x["regle_id"]), neuves))

    # 4. Insertion des masters : ligne du périmètre info, à côté de celle des maths.
    cols, lignes = lire(FIL / "regles_relues_fil.csv")
    neuve = {"regle_id": "paysage_mention_master", "statut": "valide", "relu_par": QUI_FIL, "relu_le": QUAND,
             "perimetre": "info",
             "note": "rattachement InserSup d'un master info (contrat 11.5) ; validée sur l'échantillon de 30 sur 281, "
                     "graine 20261007 (docs/couverture/relecture/4_insertion_masters_info.csv) ; " + NOTE.format(4)}
    ecrire(FIL / "regles_relues_fil.csv", cols,
           remplacer(lignes, lambda x: (x["regle_id"], x["perimetre"]), [neuve]))
    print(f"relecture 11784 recopiée : 14 lignes santé, {len(mentions)} mentions, alias MIAGE, 2 retraits, "
          f"10 secondes mentions (6 rejets), insertion info")


if __name__ == "__main__":
    main()
