"""Recopie dans les tables la relecture du lot L3 validée par Matteo le 27/10 (13655, « ok pour tes recos », avec deux
précisions, relayé par Jarvis). Liste relue : `docs/couverture/l3/RELECTURE-l3.md`.

Usage : python docs/couverture/l4/recopier_relecture_13655.py <base L3>

La base L3 (canonique d85f7f1d4d0c) est celle d'où la relecture a été tirée : la liste des métiers en est relue par le même
code que la relecture (`relecture_lots12.Base`, mêmes cibles que `docs/couverture/l3/relecture_l3.py`, section 5), jamais
tapée. Chaque écriture vérifie l'état d'avant (une ligne déjà relue arrête le script) ; rien n'est écrit si une
vérification échoue.

Ce qui est recopié, section par section de la relecture :
1. CPGE littéraires : A/L en lettres et communication ; B/L, Saint-Cyr lettres et Chartes en sciences humaines
   (`inclusion.csv` L10 à L12, `regles_par_type.csv` CL-AL, CL-BL, CL-SC, CL-CH).
2. Dehors : BUT Carrières sociales en sciences humaines, licence Sciences et technologies en ingénieur ET maths, licence
   Sciences de la transition écologique et sociétale en sciences de la vie ; les 9 sans secteur restent dehors. Écrit à la
   main dans `mention_decidee.csv` et `principal_supplementaire.csv` (choix du poste, avec sa raison) : ce script vérifie
   que les lignes y sont, avec le numéro 13655.
3. Doubles diplômes : les 137 « double_licence » validés (deux principaux) ; les 121 « à relire » classés un par un
   (`classer_doubles_13655.py`, `relecture/doubles_a_relire_13655.csv`) : vraie double cachée, deux mentions ; sinon un
   principal, celui de la fiche.
4. Alias de suite : LLCER, STAPS par parcours, information-communication (`alias_mention_licence.csv`, écrit à la main,
   vérifié ici) ; « Lettres, langues » sans suite.
5. Métiers des 91 diplômes validés, R1 comprise (`correspondance_for_lot4.csv`, `relecture_mentions.csv`,
   `liens_metiers_decides.csv`).
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2  # noqa: E402

ICI = Path(__file__).resolve().parent
DOM = RACINE / "data/reference/domaines"
MET = RACINE / "data/reference/metiers"
DEB = RACINE / "data/reference/debouches"
MSG = "13655"
LE = "2026-10-27"
PAR = "Matteo (13655, « ok pour tes recos », relayé par Jarvis)"
PAR_CLASSE = "Claudette, sur la règle de Matteo (13655, relayé par Jarvis)"
LISTE = "docs/couverture/l3/RELECTURE-l3.md"
L3 = "(SELECT id FROM formation WHERE domaine_regle LIKE 'MENTION:%' OR domaine_regle IN ('L01', 'L02', 'L03'))"
CPGE = {"L10": "L01", "L11": "L02", "L12": "L03"}
CPGE_TYPE = ("CL-AL", "CL-BL", "CL-SC", "CL-CH")

EN_ATTENTE: dict[Path, tuple[list[str], list[dict]]] = {}


def lire(p: Path) -> tuple[list[str], list[dict]]:
    if p in EN_ATTENTE:
        return EN_ATTENTE[p]
    with p.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        return list(r.fieldnames or []), list(r)


def ecrire(p: Path, colonnes: list[str], lignes: list[dict]) -> None:
    EN_ATTENTE[p] = (colonnes, lignes)


def vider() -> None:
    for p, (colonnes, lignes) in EN_ATTENTE.items():
        if any(None in x or set(x) - set(colonnes) for x in lignes):
            raise ValueError(f"{p.name} : champs hors des colonnes, rien n'est écrit")
    for p, (colonnes, lignes) in EN_ATTENTE.items():
        with p.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
            w.writeheader()
            w.writerows(lignes)


def cpge(comptes: Counter) -> None:
    col, li = lire(DOM / "inclusion.csv")
    vus = set()
    for x in li:
        if x["id"] in CPGE:
            if x["statut"] != "propose" or x["valeur"] != CPGE[x["id"]]:
                raise ValueError(f"inclusion.csv : {x['id']} vaut {x['valeur']}/{x['statut']}")
            x.update(statut="valide", decision=f"{x['decision']} ; domaine validé par {PAR}".replace(";", ","))
            vus.add(x["id"])
    if vus != set(CPGE):
        raise ValueError(f"inclusion.csv : lignes absentes {sorted(set(CPGE) - vus)}")
    ecrire(DOM / "inclusion.csv", col, li)
    col, lt = lire(DOM / "regles_par_type.csv")
    vus = set()
    for x in lt:
        if x["id"] in CPGE_TYPE:
            if x["statut"] != "propose":
                raise ValueError(f"regles_par_type.csv : {x['id']} déjà {x['statut']}")
            x.update(statut="valide", relu_par=PAR, relu_le=LE)
            vus.add(x["id"])
    if vus != set(CPGE_TYPE):
        raise ValueError(f"regles_par_type.csv : lignes absentes {sorted(set(CPGE_TYPE) - vus)}")
    ecrire(DOM / "regles_par_type.csv", col, lt)
    comptes["cpge_lignes_inclusion"] = len(CPGE)
    comptes["cpge_regles_par_type"] = len(CPGE_TYPE)


def ecrites_a_la_main(comptes: Counter) -> None:
    """Sections 2 et 4 : lignes écrites à la main (choix du poste ou du motif), vérifiées ici."""
    attendus = {DOM / "mention_decidee.csv": ("mention", {"Carrières sociales", "Sciences et technologies",
                                                         "Sciences de la transition écologique et sociétale"}),
                DOM / "principal_supplementaire.csv": ("filiere", {"Sciences et technologies"}),
                DEB / "alias_mention_licence.csv": ("mention", {
                    "Langues, littératures et civilisations étrangères et régionales", "Information et communication",
                    "Sciences et Techniques des Activités Physiques et Sportives"})}
    for p, (cle, valeurs) in attendus.items():
        _, lignes = lire(p)
        lues = {x[cle] for x in lignes if MSG in x["relu_par"] and x["statut"] == "valide"}
        if not valeurs <= lues:
            raise ValueError(f"{p.name} : lignes 13655 absentes {sorted(valeurs - lues)}")
        comptes[f"lignes_13655:{p.name}"] = sum(MSG in x["relu_par"] for x in lignes)


def doubles(comptes: Counter) -> None:
    col, ld = lire(DOM / "doubles_licences.csv")
    with (ICI / "relecture/doubles_a_relire_13655.csv").open(encoding="utf-8", newline="") as fh:
        classes = {x["id"]: x for x in csv.DictReader(fh, delimiter=";")}
    vus = set()
    for x in ld:
        if x["statut"] != "propose":
            continue
        if x["classe"] == "double_licence":
            x.update(statut="valide", relu_par=PAR, relu_le=LE,
                     note=f"{LISTE}, section 3 : deux mentions nationales lues par le script de la table, deux principaux")
            comptes["doubles_double_licence_valides"] += 1
        elif x["classe"] == "a_relire":
            c = classes.get(x["id"])
            if c is None or c["intitule"] != x["intitule"]:
                raise ValueError(f"doubles_licences.csv : {x['id']} absent ou changé dans la relecture une par une")
            x.update(classe=c["classe"], mention_1=c["mention_1"], mention_2=c["mention_2"], statut="valide",
                     relu_par=PAR_CLASSE, relu_le=LE,
                     note=f"{c['sous_categorie']} : {c['raison']}".replace(";", ","))
            vus.add(x["id"])
            comptes[f"doubles_a_relire:{c['classe']}:{c['sous_categorie']}"] += 1
        else:
            raise ValueError(f"doubles_licences.csv : {x['id']} proposé en classe {x['classe']!r}")
    if vus != set(classes):
        raise ValueError(f"doubles : lignes de la relecture sans fiche à relire {sorted(set(classes) - vus)[:5]}")
    ecrire(DOM / "doubles_licences.csv", col, ld)


def metiers(b: Base, comptes: Counter) -> None:
    """Mêmes cibles que la section 5 de la relecture L3 (relecture_l3.py) : mentions de licence atteintes par le lot, puis
    les lignes proposées de la table du lot 4 (BUT entrés par leur mention, BTS nouvellement rangés)."""
    col4, l4 = lire(MET / "correspondance_for_lot4.csv")
    mentions = sorted({r[0] for r in b.q("SELECT DISTINCT vers FROM lien WHERE nature = 'releve_de' AND vers LIKE "
                                         f"'dn:licence:%' AND de IN {L3}")})
    cibles = [(n, f"Licence {b.libelle.get(n, n)}", "licence") for n in mentions]
    for x in l4:
        if x["statut"] == "propose":
            cibles.append((x["noeud"], x["libelle_for"], x["niveau"]))
            x.update(statut="valide", relu_par="Matteo", relu_le=LE, message=MSG,
                     note=f"liste {LISTE}, section 5, « ok pour tes recos »")
            comptes[f"correspondances_validees:{x['niveau']}"] += 1
    ecrire(MET / "correspondance_for_lot4.csv", col4, l4)
    colm, lm = lire(MET / "relecture_mentions.csv")
    cold, ld = lire(MET / "liens_metiers_decides.csv")
    existantes = {x["mention_noeud"]: x for x in lm}
    decides = {(x["mention_noeud"], x["metier"]) for x in ld}
    vus = set()
    for n, libelle, niveau in cibles:
        if n in vus:
            continue
        vus.add(n)
        ms = [m for m in b.metiers(n) if m["statut"] == "propose"]
        if not ms:
            continue
        note = f"liste {LISTE}, section 5, « ok pour tes recos »"
        if n in existantes:
            if existantes[n]["statut"] != "propose":
                raise ValueError(f"relecture_mentions.csv : {n} déjà {existantes[n]['statut']}")
            existantes[n].update(statut="valide", relu_par="Matteo", relu_le=LE, message=MSG, note=note)
        else:
            lm.append({"mention_noeud": n, "libelle": libelle, "niveau": niveau, "statut": "valide", "relu_par": "Matteo",
                       "relu_le": LE, "message": MSG, "note": note})
        comptes[f"diplomes_valides:{niveau}"] += 1
        comptes["metiers_proposes"] += len(ms)
        for m in ms:
            if not sous_bac2(m["acces"]):
                continue
            cle = (n, f"met:{m['id']}")
            if cle in decides:
                raise ValueError(f"liens_metiers_decides.csv : décision déjà écrite {cle}")
            ld.append({"mention_noeud": n, "metier": cle[1], "libelle": m["metier"], "statut": "rejete", "relu_par": "Matteo",
                       "relu_le": LE, "message": MSG, "note": f"R1 : niveau d'accès Onisep {m['acces']}, inférieur à bac+2"})
            comptes["metiers_rejetes_r1"] += 1
    ecrire(MET / "relecture_mentions.csv", colm, lm)
    ecrire(MET / "liens_metiers_decides.csv", cold, ld)


def main(base: str) -> int:
    comptes: Counter = Counter()
    b = Base(sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True))
    cpge(comptes)
    ecrites_a_la_main(comptes)
    doubles(comptes)
    metiers(b, comptes)
    vider()
    print(json.dumps(dict(sorted(comptes.items())), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
