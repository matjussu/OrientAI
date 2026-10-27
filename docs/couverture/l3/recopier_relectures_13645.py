"""Recopie dans les tables les relectures des lots L1 (BTS) et L2 (masters), validées par Matteo le 27/10 (13645,
« complètement d'accord avec tes recos », relayé par Jarvis).

Usage : python docs/couverture/l3/recopier_relectures_13645.py <base P1>

La base P1 (canonique b820966e8e45) est celle d'où les relectures ont été tirées (`docs/couverture/l1/RELECTURE-bts.md`,
`docs/couverture/l2/RELECTURE-masters.md`) : les listes de noeuds et de métiers en sont relues par le même code
(`relecture_lots12.Base`), jamais tapées. Chaque écriture vérifie l'état d'avant (une ligne déjà relue arrête le script).

Ce qui est recopié :
- BTS 1 : les 72 groupes lus validés ; les 27 groupes à donner, au groupe NSF qui porte le domaine donné par Matteo
  (choix par spécialité dans GROUPES_DONNES, avec sa raison) ;
- BTS 2 et 3 : affichages proposés validés (332 en sciences humaines, sous-domaine 32 en lettres et communication), groupe
  343 en sciences de la vie, 345 en droit ;
- BTS 4 et masters 4 : métiers validés (`relecture_mentions.csv`, et la ligne de `correspondance_for_lot4.csv` pour un
  BTS), R1 appliquée (`liens_metiers_decides.csv`, rejet des métiers d'accès inférieur à bac + 2) ;
- masters 1 : insertion par établissement et mention validée pour les domaines neufs (`regles_relues_fil.csv`) ;
- masters 3 : MEEF en domaine neuf « Enseignement et éducation » (clé `enseignement`), AEI en droit, théologie en
  sciences humaines, les 4 secteurs proposés validés ; les masters de santé restent dans leur discipline (rien à écrire).
- masters 2 (18 mentions au libellé MonMaster exact) : règle exacte, aucun statut à porter ; la décision est écrite dans
  la description de la règle (`regles.csv`).
"""
from __future__ import annotations

import csv
import json
import sqlite3
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2  # noqa: E402

DOM = RACINE / "data/reference/domaines"
MET = RACINE / "data/reference/metiers"
DEB = RACINE / "data/reference/debouches"
MSG = "13645"
LE = "2026-10-27"
PAR_AFF = "Matteo (13645, « complètement d'accord avec tes recos », relayé par Jarvis)"

# Spécialité (libellé de bts_nsf.csv) -> (groupe NSF, raison). Domaine donné par Matteo en 13645 ; le groupe est celui
# qui porte ce domaine dans affiche_comme.csv et dont l'intitulé décrit la spécialité.
GROUPES_DONNES = {
    "Fluide, énergie, domotique": ("227", "énergie, génie climatique"),
    "Conception de produits industriels": ("200", "technologies industrielles fondamentales (génie industriel)"),
    "Europlastics et composites à référentiel commun européen": ("225", "plasturgie, matériaux composites"),
    "Pilotage des procédés": ("220", "spécialités pluritechnologiques des transformations"),
    "Traitement des matériaux": ("223", "métallurgie (traitements thermiques et de surface des métaux)"),
    "Construction et aménagement de véhicules": ("254", "structures métalliques, carrosserie ; groupe lu parmi 250, 252, 254"),
    "Photonique : technologies et sciences de la lumière": ("255", "électricité, électronique ; groupe lu parmi 115, 255, 326 (115 rangerait en physique-chimie)"),
    "Conception de processus de découpe et d'emboutissage": ("251", "mécanique générale et de précision, formage"),
    "Innovations textiles": ("241", "textile"),
    "Maintenance des systèmes électro-navals": ("250", "pluritechnologique mécanique-électricité, comme Mécatronique navale"),
    "QUalité, ALimentation, Innovation et Maîtrise Sanitaire (BioQUALIM) aliments et processus technologiques":
        ("221", "agro-alimentaire, comme le BTS Bioqualité"),
    "QUalité, ALimentation, Innovation et Maîtrise Sanitaire (BioQUALIM) produits laitiers":
        ("221", "agro-alimentaire, comme le BTS Bioqualité"),
    "Analyse, conduite et stratégie de l'entreprise agricole, option Territoires métropolitains":
        ("210", "spécialités plurivalentes de l'agronomie et de l'agriculture"),
    "Métiers de l'élevage: développement, production et conseil": ("212", "productions animales, élevage"),
    "Agronomie et cultures durables": ("211", "productions végétales ; groupe lu parmi 210, 211"),
    "Métiers du Végétal : Alimentation, Ornement, Environnement": ("211", "productions végétales"),
    "Analyses biologiques, biotechnologiques, agricoles et environnementales":
        ("112", "chimie-biologie, biochimie (hors sous-domaine 21 de l'agriculture, aucun de ses groupes ne décrit l'analyse biologique)"),
    "Métiers de l'eau": ("343", "nettoyage, assainissement, protection de l'environnement (vie en 13645) ; groupe lu parmi 201, 341, 343"),
    "Pêche et gestion de l'environnement marin": ("213", "forêt, espaces naturels, faune sauvage, pêche"),
    "Gestion et protection de la nature / DE d'alpinisme-accompagnateur en moyenne montagne":
        ("213", "comme le BTSA Gestion et protection de la nature"),
    "Technico-commercial - Spécialité univers jardins et animaux de compagnie": ("312", "commerce, vente"),
    "Technico-commercial - Spécialité alimentation et boisson": ("312", "commerce, vente"),
    "Technico-commercial - Spécialité vins, bières et spiritueux": ("312", "commerce, vente"),
    "Technico-commercial - Spécialité biens et services pour l'agriculture": ("312", "commerce, vente"),
    "Technico-commercial - Spécialité produit de la filière bois": ("312", "commerce, vente"),
    "Métiers de l'audio-visuel opt : montage et post-production": ("323", "techniques de l'image et du son"),
    "Développement et animation de projets territoriaux":
        ("332", "travail social (sciences humaines en 13645) ; groupe lu parmi 332, 340, 341 ; 341 n'a aucune ligne d'affichage"),
}

# affiche_comme.csv : (nomenclature, niveau, code) -> clé attendue ; ligne existante proposée à valider, ou neuve.
AFFICHES_VALIDES = {("nsf", "grp", "330"): "sante", ("nsf", "grp", "332"): "sciences_humaines",
                    ("nsf", "sous", "22"): "ingenieur", ("nsf", "sous", "23"): "ingenieur",
                    ("nsf", "sous", "24"): "ingenieur", ("nsf", "sous", "25"): "ingenieur",
                    ("nsf", "sous", "32"): "lettres_com",
                    ("sise", "disc", "20"): "sciences_humaines", ("sise", "disc", "33"): "maths",
                    ("sise", "sect", "12"): "ingenieur", ("sise", "sect", "13"): "ingenieur",
                    ("sise", "sect", "16"): "ingenieur"}
AFFICHES_NEUVES = {("nsf", "grp", "343"): ("vie", "BTS L1, relecture section 3"),
                   ("nsf", "grp", "345"): ("droit", "BTS L1, relecture section 3 (juriste notarial)")}
MEEF = "METIERS DE L'ENSEIGNEMENT, DE L'EDUCATION ET DE LA FORMATION (MEEF)"
AEI = "X02"


# Écritures retenues jusqu'à la fin : une vérification qui échoue n'écrit aucun fichier.
EN_ATTENTE: dict[Path, tuple[list[str], list[dict]]] = {}


def lire(p: Path) -> tuple[list[str], list[dict]]:
    if p in EN_ATTENTE:
        return EN_ATTENTE[p]
    with p.open(encoding="utf-8", newline="") as fh:
        r = csv.DictReader(fh, delimiter=";")
        return list(r.fieldnames or []), list(r)


def ecrire(p: Path, colonnes: list[str], lignes: list[dict]) -> None:
    EN_ATTENTE[p] = (colonnes, lignes)


TEXTES: dict[Path, str] = {}


def vider() -> None:
    for p, (colonnes, lignes) in EN_ATTENTE.items():
        if any(None in x or set(x) - set(colonnes) for x in lignes):
            raise ValueError(f"{p.name} : champs hors des colonnes, rien n'est écrit")
    for p, (colonnes, lignes) in EN_ATTENTE.items():
        _ecrire(p, colonnes, lignes)
    for p, texte in TEXTES.items():
        p.write_text(texte, encoding="utf-8")


def _ecrire(p: Path, colonnes: list[str], lignes: list[dict]) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=colonnes, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(lignes)


def bts(b: Base, comptes: dict) -> None:
    col, lignes = lire(DOM / "bts_nsf.csv")
    vus = set()
    for x in lignes:
        nom = x["specialite"].replace("\u00a0", " ")     # « Végétal : » porte une espace insécable dans Parcoursup
        if x["statut"] == "valide" and nom not in GROUPES_DONNES:
            comptes["bts_groupes_deja_valides"] += 1       # lots d'avant (informatique, santé)
            continue
        if x["statut"] != "propose":
            raise ValueError(f"bts_nsf.csv : {x['specialite']} déjà {x['statut']}")
        if nom in GROUPES_DONNES:
            g, raison = GROUPES_DONNES[nom]
            if x["groupe"]:
                raise ValueError(f"bts_nsf.csv : {x['specialite']} a déjà un groupe")
            x.update(groupe=g, source="relecture", note=f"groupe choisi par Claudette sur le domaine donné en 13645 : {raison}".replace(";", ","))
            vus.add(nom)
            comptes["bts_groupes_donnes"] += 1
        elif not x["groupe"]:
            raise ValueError(f"bts_nsf.csv : {x['specialite']} sans groupe ni décision")
        else:
            comptes["bts_groupes_lus_valides"] += 1
        if nom not in vus:
            x["note"] = "; ".join(n for n in (x["note"], "groupe lu validé en 13645") if n).replace(";", ",")
        x.update(statut="valide", relu_par="Matteo", relu_le=LE)
    if vus != set(GROUPES_DONNES):
        raise ValueError(f"bts_nsf.csv : spécialités absentes {sorted(set(GROUPES_DONNES) - vus)}")
    ecrire(DOM / "bts_nsf.csv", col, lignes)

    # Métiers : la ligne de correspondance, la ligne de mention (relecture_mentions.csv), les rejets R1.
    col4, l4 = lire(MET / "correspondance_for_lot4.csv")
    noeuds = {}
    for x in l4:
        if x["niveau"] == "bts" and x["statut"] == "propose":
            x.update(statut="valide", relu_par="Matteo", relu_le=LE, message=MSG,
                     note="liste docs/couverture/l1/RELECTURE-bts.md, section 4, « complètement d'accord avec tes recos »")
            noeuds[x["noeud"]] = f"BTS {x['libelle_for'].removeprefix('BTSA ').removeprefix('BTS ')}"
            comptes["bts_correspondances_validees"] += 1
    ecrire(MET / "correspondance_for_lot4.csv", col4, l4)
    mentions(b, noeuds, "bts", "docs/couverture/l1/RELECTURE-bts.md, section 4", comptes)


def mentions(b: Base, noeuds: dict, niveau: str, liste: str, comptes: dict) -> None:
    colm, lm = lire(MET / "relecture_mentions.csv")
    cold, ld = lire(MET / "liens_metiers_decides.csv")
    existantes = {x["mention_noeud"]: x for x in lm}
    decides = {(x["mention_noeud"], x["metier"]) for x in ld}
    for n, libelle in sorted(noeuds.items()):
        ms = [m for m in b.metiers(n) if m["statut"] == "propose"]
        note = f"liste {liste}, « complètement d'accord avec tes recos »"
        if n in existantes:
            if existantes[n]["statut"] != "propose":
                raise ValueError(f"relecture_mentions.csv : {n} déjà {existantes[n]['statut']}")
            existantes[n].update(statut="valide", relu_par="Matteo", relu_le=LE, message=MSG, note=note)
        else:
            lm.append({"mention_noeud": n, "libelle": libelle, "niveau": niveau, "statut": "valide", "relu_par": "Matteo",
                       "relu_le": LE, "message": MSG, "note": note})
        comptes[f"{niveau}_mentions_validees"] += 1
        for m in ms:
            if not sous_bac2(m["acces"]):
                continue
            cle = (n, f"met:{m['id']}")
            if cle in decides:
                raise ValueError(f"liens_metiers_decides.csv : décision déjà écrite {cle}")
            ld.append({"mention_noeud": n, "metier": cle[1], "libelle": m["metier"], "statut": "rejete", "relu_par": "Matteo",
                       "relu_le": LE, "message": MSG,
                       "note": f"R1 : niveau d'accès Onisep {m['acces']}, inférieur à bac+2"})
            comptes[f"{niveau}_metiers_rejetes_r1"] += 1
    ecrire(MET / "relecture_mentions.csv", colm, lm)
    ecrire(MET / "liens_metiers_decides.csv", cold, ld)


def masters(b: Base, comptes: dict) -> None:
    # Masters neufs : même définition que la relecture (docs/couverture/l2/relecture_masters.py, ANCIENS).
    neufs = {r[0] for r in b.q("SELECT id FROM formation WHERE espace = 'mm' AND domaine NOT IN "
                               "('informatique', 'sciences_fondamentales', 'eco_gestion')")}
    noeuds = {}
    for de, vers in b.q("SELECT de, vers FROM lien WHERE nature = 'releve_de' AND vers LIKE 'dn:master:%'"):
        if de in neufs and any(m["statut"] == "propose" for m in b.metiers(vers)):
            noeuds[vers] = f"Master {b.libelle.get(vers, vers)}"
    mentions(b, noeuds, "master", "docs/couverture/l2/RELECTURE-masters.md, section 4", comptes)

    # Insertion : une ligne pour les domaines des masters qui ont un rattachement proposé.
    doms = sorted({d for (d,) in b.q("""SELECT DISTINCT f.domaine FROM lien l JOIN formation f ON f.id = l.de
        WHERE l.regle_id = 'paysage_mention_master' AND l.statut = 'propose'""")})
    col, lr = lire(DEB / "regles_relues_fil.csv")
    deja = {p for x in lr if x["regle_id"] == "paysage_mention_master" for p in x["perimetre"].split(",")}
    # Un domaine déjà relu (maths, 11360) garde sa ligne : ses rattachements proposés le sont pour une autre raison que
    # la règle (comptés ici, lus après la construction).
    for d in sorted(set(doms) & deja):
        comptes[f"insertion_proposee_domaine_deja_relu:{d}"] = b.q(
            """SELECT count(*) FROM lien l JOIN formation f ON f.id = l.de WHERE l.regle_id = 'paysage_mention_master'
               AND l.statut = 'propose' AND f.domaine = ?""", d)[0][0]
    doms = [d for d in doms if d not in deja]
    doms.append("enseignement")                         # MEEF, domaine neuf de 13645 (rangé en sciences humaines dans P1)
    lr.append({"regle_id": "paysage_mention_master", "statut": "valide", "relu_par": f"Matteo ({MSG})", "relu_le": LE,
               "perimetre": ",".join(doms),
               "note": "rattachement InserSup d'un master des domaines neufs du lot L2 (contrat 11.5) ; échantillon de 30, "
                       "graine dans docs/couverture/l2/relecture_masters.py ; liste docs/couverture/l2/RELECTURE-masters.md, "
                       "section 1, « complètement d'accord avec tes recos » (13645, relayé par Jarvis)"})
    comptes["insertion_perimetres"] = len(doms)
    ecrire(DEB / "regles_relues_fil.csv", col, lr)

    # regles.csv est du texte libre (des « ; » dans les descriptions, 4 à 7 champs par ligne) : édition au niveau de la
    # ligne, avant son dernier champ (le chemin du code), sans « ; » ajouté.
    lignes = (DEB / "regles.csv").read_text(encoding="utf-8").split("\n")
    cibles = [i for i, l in enumerate(lignes) if l.startswith("mention_master_monmaster_2025;")]
    if len(cibles) != 1 or "13645" in lignes[cibles[0]]:
        raise ValueError(f"regles.csv : ligne de mention_master_monmaster_2025 introuvable ou déjà relue ({cibles})")
    debut, code = lignes[cibles[0]].rsplit(";", 1)
    lignes[cibles[0]] = (f"{debut}, validée par Matteo (13645, 18 mentions, docs/couverture/l2/RELECTURE-masters.md, "
                         f"section 2);{code}")
    TEXTES[DEB / "regles.csv"] = "\n".join(lignes)


def affichages(comptes: dict) -> None:
    col, la = lire(DOM / "affiche_comme.csv")
    vus = set()
    for x in la:
        k = (x["nomenclature"], x["niveau"], x["code"])
        if k in AFFICHES_NEUVES:
            raise ValueError(f"affiche_comme.csv : {k} existe déjà")
        if k in AFFICHES_VALIDES:
            if x["affichage"] != AFFICHES_VALIDES[k] or x["statut"] != "propose":
                raise ValueError(f"affiche_comme.csv : {k} vaut {x['affichage']}/{x['statut']}")
            x.update(statut="valide", relu_par=PAR_AFF, relu_le=LE)
            vus.add(k)
    if vus != set(AFFICHES_VALIDES):
        raise ValueError(f"affiche_comme.csv : lignes absentes {sorted(set(AFFICHES_VALIDES) - vus)}")
    for (nom, niv, code), (cle, note) in AFFICHES_NEUVES.items():
        la.append({"nomenclature": nom, "niveau": niv, "code": code, "affichage": cle, "statut": "valide",
                   "relu_par": PAR_AFF, "relu_le": LE, "note": note})
    comptes["affichages_valides"] = len(vus)
    comptes["affichages_neufs"] = len(AFFICHES_NEUVES)
    ecrire(DOM / "affiche_comme.csv", col, la)

    col, lc = lire(DOM / "affichage.csv")
    if any(x["cle"] == "enseignement" for x in lc):
        raise ValueError("affichage.csv : enseignement existe déjà")
    lc.append({"cle": "enseignement", "libelle": "Enseignement et éducation", "ordre": str(len(lc) + 1),
               "statut": "valide", "relu_par": PAR_AFF, "relu_le": LE})
    ecrire(DOM / "affichage.csv", col, lc)


def inclusion(comptes: dict) -> None:
    col, li = lire(DOM / "inclusion.csv")
    bruts = json.loads((RACINE / "data/raw/monmaster_2025.json").read_text(encoding="utf-8"))
    meef = sorted({(m["secteur_disci_lib"], m["mention"]) for m in bruts if (m.get("mention") or "").startswith(MEEF)})
    if not meef:
        raise ValueError("aucune mention MEEF dans le brut MonMaster")
    for x in li:
        if x["id"] == AEI:
            if x["effet"] != "exclure":
                raise ValueError("inclusion.csv : X02 n'est plus une exclusion")
            x.update(effet="inclure", domaine="droit", affichage="droit", fil_licence_master="oui", statut="valide",
                     decision="Matteo 13645 (frontières des masters, AEI en droit)",
                     note="ex-exclusion 13369 Q2 (AEI exclu, à rouvrir avec le droit), rouverte en 13645")
    for k, (secteur, mention) in enumerate(meef, start=1):
        li.append({"id": f"ME{k}", "etape": "master", "critere": "secteur_mention", "valeur": f"{secteur}|{mention}",
                   "effet": "inclure", "domaine": "enseignement", "affichage": "enseignement", "fil_licence_master": "oui",
                   "statut": "valide", "decision": "Matteo 13645 (frontières des masters, MEEF en domaine neuf)",
                   "note": "domaine d'affichage « Enseignement et éducation », que l'élève peut demander directement, "
                           "phrase de périmètre à écrire dans la version P1 de src/v2"})
    comptes["inclusion_meef"] = len(meef)
    ecrire(DOM / "inclusion.csv", col, li)


def main(base: str) -> int:
    from collections import Counter
    comptes: Counter = Counter()
    b = Base(sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True))
    affichages(comptes)
    bts(b, comptes)
    masters(b, comptes)
    inclusion(comptes)
    vider()
    print(json.dumps(dict(comptes), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
