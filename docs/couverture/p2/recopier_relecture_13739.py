"""Recopie dans les tables la relecture groupée du train P2 validée par Matteo le 28/10 (13739, « pour P2 ça me va »,
avec ses précisions et les 28 choix de Jarvis pour les spécialités à trancher, relayés par Jarvis). Liste relue :
`docs/couverture/p2/RELECTURE-p2.md` ; listes détaillées : `docs/couverture/p2/relecture/*.csv`.

Usage : python3 -I docs/couverture/p2/recopier_relecture_13739.py <base P2 passe 2>

La base est celle d'où la relecture a été tirée, avec les liens proposés de B225 et de B217 ; les listes en sont relues par
le même code, jamais tapées (sauf les 28 choix, recopiés de la réponse). Chaque écriture vérifie l'état d'avant ; rien
n'est écrit si une vérification échoue.

1. B263 : une ligne de `specifiques_nsf.csv` par spécialité dehors, validée ; poste : un groupe NSF de ses fiches RNCP,
   affiché (ligne validée) dans le domaine retenu (reco, ou choix pour les « à trancher ») ; sinon un poste décidé du même
   domaine (groupe NSF validé d'abord), dit dans la note ; « domaine non précisé » : nomenclature « aucun » (la fiche
   entre sans rangement ; étiquette interne, jamais dite à l'élève, précision de Matteo 13739).
2. B225 : les lignes B225 de `correspondance_for_lot4.csv` validées ; métiers par mention dans `relecture_mentions.csv`,
   R1 appliquée (`liens_metiers_decides.csv` : accès inférieur à bac + 2 rejeté, comme en 13645).
3. B217 : les liens d'insertion des licences avec un DU nommé validés dans `liens_releves.csv` ; les autres restent
   proposés (cachés), reco suivie.
4. B201 : lignes L9, L10, F20, F21 de `etapes_relevees.csv` validées ; option A (les licences ne sont pas reliées).
5. B235 : la phrase de périmètre est dans `src/v2/perimetre.json`, écrite à la main et vérifiée ici.
"""
from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE / "docs/couverture"))
from relecture_lots12 import Base, sous_bac2  # noqa: E402

from src.collect.nsf_bts import GroupesBTS  # noqa: E402

ICI = Path(__file__).resolve().parent
DOM = RACINE / "data/reference/domaines"
MET = RACINE / "data/reference/metiers"
DEB = RACINE / "data/reference/debouches"
MSG = "13739"
LE = "2026-10-28"
PAR = "Matteo (13739, « pour P2 ça me va », relayé par Jarvis)"
PAR_CHOIX = "Matteo (13739, sur les choix de Jarvis pour les spécialités à trancher, relayé par Jarvis)"
LISTE = "docs/couverture/p2/RELECTURE-p2.md"
NON_PRECISE = "domaine non précisé"
# Les 28 choix de Jarvis, acceptés par Matteo en 13739 : (type, spécialité) -> libellé du domaine d'affichage.
CHOIX = {
    ("deust", "Accueil d'excellence en tourisme"): "Tourisme, hôtellerie et restauration",
    ("deust", "Analyse des milieux biologiques"): "Sciences de la vie",
    ("deust", "Animation et gestion des activités physiques, sportives ou culturelles"): "Sport",
    ("deust", "Assistant juridique"): "Droit",
    ("deust", "Formation de base aux métiers du théâtre"): "Arts, design et image",
    ("deust", "Guide nature multilingue"): "Tourisme, hôtellerie et restauration",
    ("deust", "Médiations citoyennes"): "Sciences humaines",
    ("deust", "Métiers de la supply chain et du transport international durables"): "Transport et logistique",
    ("deust", "Santé environnement : Techniques de laboratoire"): "Physique-chimie",
    ("deust", "Technicien en qualité et distribution des produits alimentaires"): "Sciences de la vie",
    ("deust", "Webmaster et métiers de l'internet"): "Informatique",
    ("dsp", "DSP - Assistant Designer Graphique Multimédia"): "Arts, design et image",
    ("dsp", "DSP - Assistant communication digitale"): "Lettres, langues et communication",
    ("dsp", "DSP - Assistant designer web"): "Arts, design et image",
    ("titre_pro", "Assistant Web et Marketing (Bac +2)"): "Économie et gestion",
    ("titre_pro", "Assistant juridique (Bac +2)"): "Droit",
    ("titre_pro", "Chargé de marketing et communication (Bac +3)"): "Économie et gestion",
    ("titre_pro", "Chargé de mission qualité, sécurité, santé au travail et environnement (Bac + 3)"): "Sciences de l'ingénieur",
    ("titre_pro", "Chef de projet digital (Bac +3)"): "Informatique",
    ("titre_pro", "Chef de projet web et stratégie digitale (Bac+3)"): "Informatique",
    ("titre_pro", "Designer numérique  (Bac+3)"): "Arts, design et image",
    ("titre_pro", "Manager dans l'univers de la beauté (Bac +3)"): "Coiffure et esthétique",
    ("titre_pro", "Responsable management durable qualité sécurité environnement (Bac +3)"): "Sciences de l'ingénieur",
    ("titre_pro", "Responsable performance industrielle (Bac +3"): "Sciences de l'ingénieur",
    ("titre_pro", "Responsable qualité sécurité environnement (Bac +3)"): "Sciences de l'ingénieur",
    ("titre_pro", "Technicien cordiste - superviseur"): "Sciences de l'ingénieur",
    ("titre_pro", "Technico-commercial de l'Industrie et des Services Nautiques (Bac +2)"): "Économie et gestion",
    ("titre_pro", "Webdesigner (Bac+2)"): "Informatique",
}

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


def b263(comptes: Counter) -> None:
    _, aff = lire(DOM / "affichage.csv")
    cle_de = {a["libelle"]: a["cle"] for a in aff}
    nsf = GroupesBTS.charger([], [])
    _, ac = lire(DOM / "affiche_comme.csv")
    valides: dict[str, list[tuple[str, str, str]]] = {}
    for x in ac:
        if x["statut"] == "valide":
            valides.setdefault(x["affichage"], []).append((x["nomenclature"], x["niveau"], x["code"]))
    _, relue = lire(ICI / "relecture/1_b263_dehors.csv")
    _, dehors = lire(RACINE / "docs/couverture/l4/mesures/specifiques_dehors.csv")
    causes = {(x["type"], x["specialite"]): x["cause"] for x in dehors}
    col, li = lire(DOM / "specifiques_nsf.csv")
    deja = {(x["type"], x["specialite"]) for x in li}
    vus_choix = set()
    for r in relue:
        k = (r["type"], r["specialite"])
        if k in deja:
            raise ValueError(f"specifiques_nsf.csv : {k} a déjà une ligne")
        if r["reco"].startswith("à trancher"):
            if k not in CHOIX:
                raise ValueError(f"{k} à trancher sans choix dans 13739")
            domaine, par, origine = CHOIX[k], PAR_CHOIX, "choix"
            vus_choix.add(k)
        else:
            domaine, par, origine = r["reco"], PAR, "reco"
        note = f"B263, {LISTE}, section 1 ({origine}) ; {causes[k]}".replace(";", ",")
        if domaine == NON_PRECISE:
            ligne = {"nomenclature": "aucun", "niveau": "-", "code": "-",
                     "note": f"{note}, domaine non précisé (étiquette interne, jamais dite à l'élève, 13739)"}
            comptes["fiches_domaine_non_precise"] += int(r["fiches"])
        else:
            cle = cle_de.get(domaine)
            if cle is None:
                raise ValueError(f"{k} : domaine {domaine!r} absent d'affichage.csv")
            groupes = re.findall(r"'(\d{3})'", causes[k])
            propres = [g for g in sorted(groupes) if (a := nsf.cle_affichage(g)) and a == (cle, "valide")]
            if propres:
                ligne = {"nomenclature": "nsf", "niveau": "grp", "code": propres[0], "note": note}
            else:
                postes = sorted(valides.get(cle, []), key=lambda p: (p[0] != "nsf", p[1] != "grp", p[2]))
                if not postes:
                    raise ValueError(f"{k} : aucun poste validé affiché en {domaine}")
                n, niv, code = postes[0]
                ligne = {"nomenclature": n, "niveau": niv, "code": code,
                         "note": f"{note}, poste décidé : {domaine} (13739), aucun groupe de ses fiches RNCP ne s'y affiche"}
                comptes["postes_decides"] += 1
            comptes[f"fiches:{cle}"] += int(r["fiches"])
        li.append({"type": r["type"], "specialite": r["specialite"], "fiches": r["fiches"], **ligne, "statut": "valide",
                   "relu_par": par, "relu_le": LE, "preuve": "rncp_export_2026_10:groupes de la mesure du lot L4"
                   if ligne["nomenclature"] != "aucun" else ""})
        comptes["lignes_b263"] += 1
    if vus_choix != set(CHOIX):
        raise ValueError(f"choix de 13739 sans spécialité à trancher : {sorted(set(CHOIX) - vus_choix)}")
    ecrire(DOM / "specifiques_nsf.csv", col, li)


def b225(b: Base, comptes: Counter) -> None:
    col4, l4 = lire(MET / "correspondance_for_lot4.csv")
    cibles = []
    for x in l4:
        if x["note"].startswith("B225"):
            if x["statut"] != "propose":
                raise ValueError(f"correspondance_for_lot4.csv : {x['filiere']} déjà {x['statut']}")
            x.update(statut="valide", relu_par="Matteo", relu_le=LE, message=MSG,
                     note=f"{x['note']} ; validé en 13739, {LISTE}, section 2".replace(";", ","))
            cibles.append((x["noeud"], x["libelle_for"], x["niveau"]))
            comptes[f"correspondances_validees:{x['niveau']}"] += 1
    if not cibles:
        raise ValueError("aucune ligne B225 à valider")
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
            comptes["diplomes_sans_metier"] += 1
            continue
        note = f"liste {LISTE}, section 2, « pour P2 ça me va »"
        if n in existantes:
            raise ValueError(f"relecture_mentions.csv : {n} déjà relue")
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


def b217(con: sqlite3.Connection, comptes: Counter) -> None:
    _, relue = lire(ICI / "relecture/3_b217_insertion_doubles.csv")
    valider = {x["id"] for x in relue if x["reco"] == "valider"}
    col, li = lire(DEB / "liens_releves.csv")
    deja = {(x["de"], x["vers"]) for x in li}
    for fid in sorted(valider):
        rows = con.execute("SELECT vers FROM lien WHERE de = ? AND regle_id = 'paysage_etablissement' AND statut = 'propose' "
                           "AND motif LIKE '%intitule_double_diplome%'", (fid,)).fetchall()
        if len(rows) != 1:
            raise ValueError(f"{fid} : {len(rows)} liens d'insertion proposés au lieu d'un")
        if (fid, rows[0][0]) in deja:
            raise ValueError(f"liens_releves.csv : {fid} déjà décidé")
        li.append({"de": fid, "vers": rows[0][0], "nature": "releve_de", "statut": "valide",
                   "regle_id": "paysage_etablissement", "relu_par": PAR, "relu_le": LE,
                   "preuve": f"{LISTE}, section 3", "motif": "licence et DU nommé : le diplôme national est la licence "
                   "de la ligne InserSup", "raison_affichee": ""})
        comptes["liens_insertion_valides"] += 1
    comptes["liens_insertion_gardes_caches"] = len(relue) - len(valider)
    ecrire(DEB / "liens_releves.csv", col, li)


def b201(comptes: Counter) -> None:
    col, li = lire(MET / "etapes_relevees.csv")
    ids = {"L9", "L10", "F20", "F21"}
    vus = set()
    for x in li:
        if x["ligne_id"] in ids:
            if x["statut"] != "propose":
                raise ValueError(f"etapes_relevees.csv : {x['ligne_id']} déjà {x['statut']}")
            x.update(statut="valide", relu_par="Matteo", relu_le=LE,
                     note=f"{x['note']} ; validé en {MSG} ({LISTE}, section 4, option A : licences non reliées)".replace(";", ","))
            vus.add(x["ligne_id"])
    if vus != ids:
        raise ValueError(f"etapes_relevees.csv : lignes absentes {sorted(ids - vus)}")
    comptes["lignes_crpe_validees"] = len(vus)
    ecrire(MET / "etapes_relevees.csv", col, li)


def b235(comptes: Counter) -> None:
    p = json.loads((RACINE / "src/v2/perimetre.json").read_text(encoding="utf-8"))["fixe_p1"]
    if "architecture" not in p["prompt"] or MSG not in p["_regle"]:
        raise ValueError("perimetre.json : la phrase de 13739 n'est pas écrite")
    comptes["phrase_b235"] = 1


def main(base: str) -> int:
    comptes: Counter = Counter()
    con = sqlite3.connect(f"file:{base}?mode=ro&immutable=1", uri=True)
    b263(comptes)
    b225(Base(con), comptes)
    b217(con, comptes)
    b201(comptes)
    b235(comptes)
    vider()
    print(json.dumps(dict(sorted(comptes.items())), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
