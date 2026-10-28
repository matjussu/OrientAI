"""Couverture, lot 4 (ordre 2026-10-08-0820, conception `docs/couverture/CONCEPTION-lot-4.md`, validée par Jarvis) :
table d'une filière Parcoursup de BTS ou de BUT d'informatique vers les formations Onisep (FOR) de ses options ou de
ses parcours, extraite par règle, jamais tapée.

Périmètre (décision Matteo 11807, 11815, 11817) : BTS SIO, BTS CIEL options A et B, BUT Informatique, Réseaux et
télécommunications, Science des données. Les filières sont lues dans la base ; la liste ci-dessous ne fait que nommer
le périmètre décidé, et la table refuse de s'écrire si une filière n'y trouve aucune fiche.

Règle (sur les libellés normés, mots vides retirés) :
- BTS dont la filière porte son option (« ... - Option A : Informatique et réseaux ») : la seule FOR « BTS <diplôme>
  option A <option> », mêmes mots ; mode `option_filiere` ;
- BTS dont la filière ne porte pas d'option (SIO) : toutes les FOR « BTS <diplôme> option ... » ; mode `options_toutes`
  (la fiche Parcoursup ne dit pas l'option) ;
- BUT : toutes les FOR « BUT <spécialité> parcours ... » ; mode `parcours_fl` (le graphe relie chaque fiche aux seuls
  parcours lus dans la cartographie Parcoursup, champ `fl`) ;
- certificat de spécialisation (B16 : type « autre », intitulé « Certificat de Spécialisation - ... ») : la seule FOR
  « CS <filière> », mêmes mots ; mode `diplome`.
Aucune FOR trouvée : erreur, pas de ligne vide.

La colonne `metiers_cites_onisep` liste les métiers dont la fiche Onisep cite la FOR (formation minimale requise), AVANT
les décisions de Matteo (11821, `liens_metiers_decides.csv`) : information de relecture, lue par aucun code.

La table garde les colonnes de relecture d'une version précédente : régénérer ne défait pas une relecture.

    PYTHONPATH=. python -m src.collect.correspondance_lot4 [--base <sqlite>]            # écrit la table
    PYTHONPATH=. python -m src.collect.correspondance_lot4 [--base <sqlite>] --verifier # code 1 si périmée
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TABLE = RACINE / "data/reference/metiers/correspondance_for_lot4.csv"
BASE = RACINE / "data/processed/base_etape_c.sqlite"
COLONNES = ("niveau", "filiere", "fiches", "mode", "noeud", "FOR", "libelle_for", "parcours", "metiers_cites_onisep", "statut",
            "relu_par", "relu_le", "message", "note")
RELECTURE = ("statut", "relu_par", "relu_le", "message", "note")
# Périmètre décidé : (niveau, filière Parcoursup ou son début). Les deux options du CIEL partagent un début.
PERIMETRE = (("bts", "Services informatiques aux organisations"),
             ("bts", "Cybersécurité, Informatique et réseaux, ELectronique - Option"),
             ("but", "Informatique"), ("but", "Réseaux et télécommunications"), ("but", "Science des données"),
             # B16 (ordre 2026-10-08-1350, lignes C1 et C2 relues par Matteo en 11874) : certificats de spécialisation.
             ("cs", "Cybersécurité"), ("cs", "Services numériques aux organisations"),
             # Lot 1 éco-gestion (ordre 2026-10-22-1450, contrat section 3 : 13 parcours de BUT, DCG) : mêmes règles.
             ("but", "Gestion des entreprises et des administrations"), ("but", "Techniques de commercialisation"),
             ("but", "Gestion administrative et commerciale des organisations"),
             ("dcg", "Diplôme de Comptabilité et de Gestion"),
             # Lot L1 (ordre 2026-10-27-1200) : tout BTS entré par son groupe NSF (domaine_regle « NSF:... »). Une filière
             # sans FOR trouvée n'arrête pas la table : elle est rendue par `sans_for` pour la relecture.
             ("bts", "*NSF"),
             # Lot L3 (ordre 2026-10-27-1345) : tout BUT entré par sa mention (domaine_regle « MENTION:... »), mode
             # parcours ; une spécialité sans FOR « BUT <spécialité> parcours ... » est rendue par `sans_for`.
             ("but", "*MENTION"))
ENTREES_TABLE = {"*NSF": "NSF:", "*MENTION": "MENTION:"}   # entrée générique -> préfixe de domaine_regle
TYPES = {"bts": ("bts", "autre"), "but": ("but",), "cs": ("autre",), "dcg": ("autre",)}  # deux BTS en apprentissage typés « autre » (08/10)
INTITULE_CS = "Certificat de Spécialisation"   # B16 : un CS se lit aussi à son intitulé (graphe_metiers.INTITULE_CS)
MOTS_VIDES = {"DE", "D", "DU", "DES", "LA", "LE", "LES", "L", "EN", "ET"}
SANS_FOR: list[dict] = []   # lot L1 : filières de BTS du périmètre NSF sans FOR unique, rendues à la relecture


def norme(texte: str) -> str:
    """Majuscules sans accents, mots alphanumériques (pas `insertion.norme_libelle`, qui coupe après « parcours »)."""
    s = "".join(c for c in unicodedata.normalize("NFKD", texte or "") if not unicodedata.combining(c)).upper()
    return " ".join(re.findall(r"[A-Z0-9]+", s))


def mots(texte: str) -> tuple[str, ...]:
    return tuple(w for w in norme(texte).split() if w not in MOTS_VIDES)


def noeud(niveau: str, libelle_for: str) -> str:
    if niveau == "dcg":
        return f"dn:dcg:{norme(libelle_for)}"                              # pas de sigle en tête du libellé Onisep
    return f"dn:{niveau}:{' '.join(norme(libelle_for).split()[1:])}"      # « BTS ... » -> dn:bts:...


def lignes(con: sqlite3.Connection, for_libelle: dict[str, str]) -> list[dict]:
    fiches = Counter()
    nsf = set()
    # Lot L1 : une filière qui a déjà sa ligne de correspondance santé (lot 2, relue) garde celle-là.
    sante = {(x["type"], x["filiere"]) for x in lire(TABLE.with_name("correspondance_for_sante.csv"))}
    for typ, fil, intitule, regle in con.execute("SELECT type, filiere, intitule, domaine_regle FROM formation"):
        for niv, debut in PERIMETRE:
            if niv == "cs" and not (intitule or "").startswith(INTITULE_CS):
                continue
            if debut in ENTREES_TABLE:
                if typ in TYPES[niv] and (regle or "").startswith(ENTREES_TABLE[debut]) and (typ, fil) not in sante \
                        and not any(fil == d or (d.endswith("Option") and (fil or "").startswith(d))
                                    for n, d in PERIMETRE if d not in ENTREES_TABLE):
                    fiches[(niv, fil)] += 1
                    nsf.add((niv, fil))
            elif typ in TYPES[niv] and (fil == debut or (debut.endswith("Option") and (fil or "").startswith(debut))):
                fiches[(niv, fil)] += 1
    for niv, debut in PERIMETRE:
        if debut not in ENTREES_TABLE and not any(n == niv and (f == debut or f.startswith(debut)) for n, f in fiches):
            raise ValueError(f"périmètre : aucune fiche pour {niv} « {debut} »")
    SANS_FOR.clear()
    out = []
    for (niv, fil), n in sorted(fiches.items()):
        m = re.fullmatch(r"(.*) - Option ([A-Z]) : (.*)", fil)
        if niv in ("cs", "dcg"):
            # DCG : la FOR porte le nom du diplôme sans sigle (« diplôme de comptabilité et de gestion », FOR.351).
            mode, cible = "diplome", mots(f"CS {fil}" if niv == "cs" else fil)
            fos = [fo for fo, lib in for_libelle.items() if mots(lib) == cible]
        elif niv == "bts" and m:
            mode, cible = "option_filiere", mots(f"BTS {m.group(1)} option {m.group(2)} {m.group(3)}")
            fos = [fo for fo, lib in for_libelle.items() if mots(lib) == cible]
        elif niv == "but" and (p := re.fullmatch(r"(.*?) [Pp]arcours (.*)", fil or "")):
            # Lot L3 : filière Parcoursup qui nomme son parcours (« Génie biologique Parcours agronomie ») : la seule FOR
            # « BUT <spécialité> parcours <parcours> », mêmes mots, comme une option de BTS.
            mode, cible = "option_filiere", mots(f"BUT {p.group(1)} parcours {p.group(2)}")
            fos = [fo for fo, lib in for_libelle.items() if mots(lib) == cible]
        elif niv == "bts" and (niv, fil) in nsf and [fo for fo, lib in for_libelle.items()
                                                      if mots(lib) in (mots(f"BTS {fil}"), mots(f"BTSA {fil}"))]:
            # Lot L1 : BTS sans option, la seule FOR « BTS <filière> » (ou BTSA), mêmes mots.
            mode = "diplome"
            fos = [fo for fo, lib in for_libelle.items() if mots(lib) in (mots(f"BTS {fil}"), mots(f"BTSA {fil}"))]
        elif niv == "bts":
            mode, debut = "options_toutes", mots(f"BTS {fil} option")
            fos = [fo for fo, lib in for_libelle.items() if mots(lib)[:len(debut)] == debut]
        else:
            mode, debut = "parcours_fl", mots(f"BUT {fil} parcours")
            fos = [fo for fo, lib in for_libelle.items() if mots(lib)[:len(debut)] == debut]
        if (niv, fil) in nsf and (not fos or (mode in ("option_filiere", "diplome") and len(fos) != 1)):
            SANS_FOR.append({"niveau": niv, "filiere": fil, "fiches": n, "mode": mode, "fos": sorted(fos)})
            continue
        if not fos or (mode in ("option_filiere", "diplome") and len(fos) != 1):
            raise ValueError(f"{niv} « {fil} » : FOR {sorted(fos)} (règle : une seule pour une option, au moins une sinon)")
        for fo in sorted(fos):
            lib = for_libelle[fo]
            parcours = "" if mode == "diplome" else re.split(r"\s+(?:option|parcours)\s+", lib, maxsplit=1)[-1]
            out.append({"niveau": niv, "filiere": fil, "fiches": n, "mode": mode, "noeud": noeud(niv, lib), "FOR": fo,
                        "libelle_for": lib, "parcours": parcours, "statut": "propose", "relu_par": "", "relu_le": "",
                        "message": "", "note": ""})
    return out


def lire(p: Path = TABLE) -> list[dict]:
    if not p.exists():
        return []
    with p.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def construire(base: Path) -> list[dict]:
    from src.collect.graphe_metiers import Sources, fiches_brutes
    s = Sources.charger()
    par_for = defaultdict(list)
    for met, x in fiches_brutes().items():
        for fo in x["formations_min_requise"]:
            par_for[fo["id"]].append(met)
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    anciennes = {(x["filiere"], x["FOR"]): x for x in lire()}
    out = []
    for x in lignes(con, s.for_libelle):
        x["metiers_cites_onisep"] = ",".join(sorted(par_for.get(x["FOR"], []), key=lambda m: int(m.split(".")[1])))
        a = anciennes.get((x["filiere"], x["FOR"]))
        if a:
            x.update({k: a[k] for k in RELECTURE})
        out.append(x)
    return out


def ecrire(lignes_: list[dict], p: Path = TABLE) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNES, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes_)


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--base", type=Path, default=BASE)
    a.add_argument("--verifier", action="store_true")
    args = a.parse_args()
    neuves = construire(args.base)
    if args.verifier:
        if [{k: str(v) for k, v in x.items()} for x in neuves] != lire():
            print("correspondance_for_lot4.csv périmée : régénérer", file=sys.stderr)
            return 1
        return 0
    ecrire(neuves)
    print(f"lot L1 : {len(SANS_FOR)} filières de BTS sans FOR unique ({sum(x['fiches'] for x in SANS_FOR)} fiches)")
    print(f"{len(neuves)} lignes, {len({x['filiere'] for x in neuves})} filières, "
          f"{sum(int(x['fiches']) for x in {x['filiere']: x for x in neuves}.values())} fiches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
