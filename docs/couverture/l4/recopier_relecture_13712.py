"""Recopie dans les tables la relecture du lot L4 validée par Matteo le 28/10 (13712, « Ok 1-6 », sur les recos de
Jarvis 13711, relayé par Jarvis ; ordre 2026-10-28-0840). Liste relue : `docs/couverture/l4/RELECTURE-l4.md`.

Usage : python docs/couverture/l4/recopier_relecture_13712.py

Chaque écriture vérifie l'état d'avant (une ligne déjà relue arrête le script) ; rien n'est écrit si une vérification
échoue. Les listes viennent de `docs/couverture/l4/relecture/*.csv` (tirées de la base L4 par `relecture_l4.py`), jamais
tapées ; seuls les trois arbitrages de la section 2 sont nommés ici, avec leurs comptes vérifiés.

Ce qui est recopié :
1. Types rangés d'un bloc (5 lignes « * » de `specifiques_nsf.csv`) : validés tels quels.
2. Spécialités rapprochées du RNCP : les « valider » validées ; les « à trancher » : groupe NSF 335 en Sport (ligne
   d'affichage `nsf;grp;335` validée), sauf « BPJEPS Spécialité Animateur - Mention Animation socio-éducative ou
   culturelle » en Sciences humaines (poste décidé : groupe 332, déjà affiché en Sciences humaines) ; « Titre
   Professionnel - Formateur Professionnel d'Adultes (Bac + 2) » en Enseignement et éducation (ligne `nsf;grp;333`).
   Mesure du 28/10 sur la base L4 : les groupes 335 et 333 ne rangent que les fiches de ces lignes (264 et 2), valider
   leur affichage n'étend la décision à aucune autre fiche.
3. Dehors (459) : rien ici ; un rangement sera proposé pour chacune pendant P2 (BACKLOG B263).
4. Spécialité des écoles d'ingénieurs : règle validée, sans table (elle entre avec les suites, B225).
5. (13693 c, écrite à la main dans `data/reference/debouches/regles_relues.csv`, vérifiée ici.)
6. Retypage des 13 fiches « autre » : dans le code de la construction (`base_etape_c.fiche_postbac`), rien ici.
6 bis. psup:19206 et psup:28459 : doubles Sciences et technologies + Musicologie, deux principaux, sans le principal
   supplémentaire (maths) de la licence Sciences et technologies.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
ICI = Path(__file__).resolve().parent
DOM = RACINE / "data/reference/domaines"
DEB = RACINE / "data/reference/debouches"
MSG = "13712"
LE = "2026-10-28"
PAR = "Matteo (13712, « Ok 1-6 », relayé par Jarvis)"
LISTE = "docs/couverture/l4/RELECTURE-l4.md"
ASEC = ("bpjeps", "Spécialité Animateur - Mention Animation socio-éducative ou culturelle")
FORMATEUR = ("titre_pro", "Titre Professionnel - Formateur Professionnel d'Adultes (Bac + 2)")
DOUBLES = {"psup:19206": "Sciences et technologies", "psup:28459": "Sciences et technologies"}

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


def specifiques(comptes: Counter) -> None:
    col, li = lire(DOM / "specifiques_nsf.csv")
    _, bloc = lire(ICI / "relecture/1_types_par_bloc.csv")
    _, spe = lire(ICI / "relecture/2_specialites_rncp.csv")
    recos = {(x["type"], "*"): "valider" for x in bloc} | {(x["type"], x["specialite"]): x["reco"] for x in spe}
    trancher = {k for k, v in recos.items() if v != "valider"}
    vus = set()
    for x in li:
        k = (x["type"], x["specialite"])
        if k not in recos:
            raise ValueError(f"specifiques_nsf.csv : {k} absente de la relecture")
        if x["statut"] != "propose":
            raise ValueError(f"specifiques_nsf.csv : {k} déjà {x['statut']}")
        if k in trancher and x["code"] not in ("335", "333"):
            raise ValueError(f"specifiques_nsf.csv : {k} à trancher hors des groupes 335 et 333 ({x['code']})")
        note = f"{LISTE}, section {'1' if x['specialite'] == '*' else '2'}"
        if k == ASEC:
            if (x["nomenclature"], x["niveau"], x["code"]) != ("nsf", "grp", "335"):
                raise ValueError(f"specifiques_nsf.csv : {k} n'est plus au groupe 335")
            x.update(code="332")
            note += (" ; poste décidé : Sciences humaines (13712), par le groupe 332 « Travail social », affiché en Sciences "
                     "humaines ; groupe NSF de la fiche RNCP : 335")
            comptes["section_2_sciences_humaines"] += int(x["fiches"])
        elif k == FORMATEUR:
            if x["code"] != "333":
                raise ValueError(f"specifiques_nsf.csv : {k} n'est plus au groupe 333")
            comptes["section_2_enseignement"] += int(x["fiches"])
        elif k in trancher:
            comptes["section_2_sport"] += int(x["fiches"])
        x.update(statut="valide", relu_par=PAR, relu_le=LE,
                 note=(f"{x['note']} ; {note}" if x["note"] else note).replace(";", ","))
        vus.add(k)
        comptes[f"section_{'1' if x['specialite'] == '*' else '2'}_lignes"] += 1
    if vus != set(recos):
        raise ValueError(f"specifiques_nsf.csv : lignes de la relecture absentes {sorted(set(recos) - vus)[:5]}")
    if {ASEC, FORMATEUR} - trancher:
        raise ValueError("les deux arbitrages de la section 2 ne sont pas parmi les « à trancher »")
    ecrire(DOM / "specifiques_nsf.csv", col, li)


def affichage(comptes: Counter) -> None:
    col, li = lire(DOM / "affiche_comme.csv")
    attendus = {("nsf", "grp", "335"): ("sport", "sport"), ("nsf", "grp", "333"): ("sciences_humaines", "enseignement")}
    vus = set()
    for x in li:
        k = (x["nomenclature"], x["niveau"], x["code"])
        if k in attendus:
            avant, apres = attendus[k]
            if x["statut"] != "propose" or x["affichage"] != avant:
                raise ValueError(f"affiche_comme.csv : {k} vaut {x['affichage']}/{x['statut']}")
            x.update(affichage=apres, statut="valide", relu_par=PAR, relu_le=LE,
                     note=f"{LISTE}, section 2 : groupe des spécialités à trancher, décidé en {apres}")
            vus.add(k)
    if vus != set(attendus):
        raise ValueError(f"affiche_comme.csv : lignes absentes {sorted(set(attendus) - vus)}")
    comptes["lignes_affichage_validees"] = len(vus)
    ecrire(DOM / "affiche_comme.csv", col, li)


def doubles(comptes: Counter) -> None:
    col, li = lire(DOM / "doubles_licences.csv")
    _, l6b = lire(ICI / "relecture/6b_doubles_neufs.csv")
    if {x["id"] for x in l6b} != set(DOUBLES):
        raise ValueError(f"6b_doubles_neufs.csv : {sorted(x['id'] for x in l6b)} au lieu de {sorted(DOUBLES)}")
    vus = set()
    for x in li:
        if x["id"] in DOUBLES:
            if x["classe"] != "a_relire" or x["statut"] != "propose" or "MUSICOLOGIE" not in x["intitule"].upper():
                raise ValueError(f"doubles_licences.csv : {x['id']} vaut {x['classe']}/{x['statut']}")
            x.update(classe="double_licence", mention_1=DOUBLES[x["id"]], mention_2="Musicologie", statut="valide",
                     relu_par=PAR, relu_le=LE,
                     note=f"{LISTE}, section 6 bis : deux principaux, sans le principal supplémentaire (maths) de la licence "
                          "Sciences et technologies" + (" (intitulé « SCIENCES - MUSICOLOGIE », lu comme la mention Sciences et "
                                                         "technologies, 13712)" if x["id"] == "psup:28459" else ""))
            vus.add(x["id"])
    if vus != set(DOUBLES):
        raise ValueError(f"doubles_licences.csv : lignes absentes {sorted(set(DOUBLES) - vus)}")
    comptes["doubles_valides"] = len(vus)
    ecrire(DOM / "doubles_licences.csv", col, li)


def regle_ingenieur(comptes: Counter) -> None:
    _, li = lire(DEB / "regles_relues.csv")
    x = next((x for x in li if x["regle_id"] == "diplome_unique_ecole_ingenieur"), None)
    if x is None or x["statut"] != "valide" or "13693" not in x["relu_par"]:
        raise ValueError("regles_relues.csv : diplome_unique_ecole_ingenieur non validée en 13693")
    comptes["regle_ingenieur_unique_validee"] = 1


def main() -> int:
    comptes: Counter = Counter()
    specifiques(comptes)
    affichage(comptes)
    doubles(comptes)
    regle_ingenieur(comptes)
    vider()
    print(json.dumps(dict(sorted(comptes.items())), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
