"""Couverture, lot 2 (ordre 2026-10-07-1611, conception `docs/couverture/CONCEPTION-lots-1-2.md`, validée par Jarvis) :
table de correspondance d'une filière de santé Parcoursup vers SA formation Onisep (FOR), extraite par règle, jamais tapée.

Règle (une FOR par filière, sinon aucune) :
- le type du diplôme se lit sur la fiche : `ifsi` et « D.E ... » -> diplôme d'État ; « Certificat de capacité ... » ->
  certificat de capacité ; « DTS ... » -> DTS ; type `bts` -> BTS ;
- la FOR a un libellé qui commence par ce type (« diplôme d'État d'... », « certificat de capacité d'... », « DTS ... »,
  « BTS ... ») et, une fois ce type retiré, porte exactement les mêmes mots que la filière (normés, sans articles ni marque
  de féminin) : « D.E manipulateur/trice en électroradiologie médicale » = « diplôme d'État de manipulateur
  d'électroradiologie médicale » ; « diplôme d'État d'infirmier de bloc opératoire » n'est pas « D.E Infirmier » ;
- zéro ou plusieurs FOR : la ligne est écrite sans FOR (`sans_correspondance`), aucun lien n'en sort.

Témoin UAI (témoin seul, décision de Jarvis du 07/10) : nombre de fiches dont l'UAI porte, dans Idéo-Actions de formation,
une action de cette FOR.

La table garde les colonnes de relecture (`statut`, `relu_par`, `relu_le`, `message`, `note`) d'une version précédente :
régénérer ne défait pas une relecture.

    PYTHONPATH=. python -m src.collect.correspondance_sante [--base <sqlite>]            # écrit la table
    PYTHONPATH=. python -m src.collect.correspondance_sante [--base <sqlite>] --verifier # code 1 si périmée
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
TABLE = RACINE / "data/reference/metiers/correspondance_for_sante.csv"
BASE = RACINE / "data/processed/base_etape_c.sqlite"
TYPES = ("ifsi", "diplome_sante", "bts")
COLONNES = ("type", "filiere", "fiches", "niveau", "noeud", "FOR", "libelle_for", "metiers", "temoin_uai", "statut",
            "relu_par", "relu_le", "message", "note")
RELECTURE = ("statut", "relu_par", "relu_le", "message", "note")
# Type de diplôme : préfixe de la filière Parcoursup, préfixe du libellé Onisep (sur le libellé normé).
NIVEAUX = {"diplome_etat": (r"D E ", r"DIPLOME D ETAT (?:D |DE |)"),
           "certificat_capacite": (r"CERTIFICAT DE CAPACITE (?:D |DE )", r"CERTIFICAT DE CAPACITE (?:D |DE )"),
           "dts": (r"DTS ", r"DTS "),
           "bts": (r"", r"BTS ")}
MOTS_VIDES = {"DE", "D", "DU", "DES", "LA", "LE", "LES", "L", "EN", "ET"}


def norme(texte: str) -> str:
    from src.collect.insertion import norme_libelle
    return norme_libelle(re.sub(r"/\w+", "", texte or ""))   # « manipulateur/trice » -> « manipulateur »


def mots(texte: str) -> frozenset:
    return frozenset(w for w in texte.split() if w not in MOTS_VIDES)


def niveau_de(type_: str, filiere: str) -> str | None:
    if type_ == "bts":
        return "bts"
    n = norme(filiere)
    for niv in ("diplome_etat", "certificat_capacite", "dts"):
        if re.match(NIVEAUX[niv][0], n):
            return niv
    return None


def specialite(niveau: str, texte_norme: str, cote: int) -> str:
    return re.sub("^" + NIVEAUX[niveau][cote], "", texte_norme).strip()


def construire(base: Path = BASE) -> tuple[list[dict], list[str]]:
    from src.collect.graphe_metiers import Sources
    s = Sources.charger()
    par_for: dict[str, list[str]] = defaultdict(list)
    for x in s.fiches:
        for fo in x["formations_min_requise"]:
            par_for[fo["id"]].append(x["identifiant"])
    uai_for: dict[str, set] = defaultdict(set)
    from src.collect.sources_officielles import chemin_verifie
    with chemin_verifie("onisep_ideo_actions_es").open(encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh, delimiter=";"):
            m = re.search(r"FOR\.\d+", r["FOR URL et ID Onisep"])
            if m:
                uai_for[m.group(0)].add(r["ENS code UAI"])
    con = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    fiches = con.execute(
        f"SELECT f.id, f.type, f.filiere, f.uai FROM formation f JOIN rangement_lu r ON r.id = f.id "
        f"WHERE r.role = 'principal' AND r.cle = 'sante' AND f.type IN ({', '.join('?' * len(TYPES))}) ORDER BY f.id",
        TYPES).fetchall()
    groupes: dict[tuple, list] = defaultdict(list)
    for fid, type_, filiere, uai in fiches:
        groupes[(type_, filiere)].append(uai)
    lignes, alarmes = [], []
    for (type_, filiere), uais in sorted(groupes.items()):
        niv = niveau_de(type_, filiere)
        cible = mots(specialite(niv, norme(filiere), 0)) if niv else None
        cands = sorted(fo for fo, lib in s.for_libelle.items()
                       if niv and re.match(NIVEAUX[niv][1], norme(lib))
                       and mots(specialite(niv, norme(lib), 1)) == cible)
        ligne = {"type": type_, "filiere": filiere, "fiches": len(uais), "niveau": niv or "", "noeud": "", "FOR": "",
                 "libelle_for": "", "metiers": "", "temoin_uai": "", "statut": "propose", "relu_par": "", "relu_le": "",
                 "message": "", "note": ""}
        if len(cands) != 1:
            ligne["statut"] = "sans_correspondance"
            ligne["note"] = f"{len(cands)} FOR candidates : {', '.join(cands)}" if cands else "aucune FOR de ce libellé"
            alarmes.append(f"{type_} « {filiere} » : {ligne['note']}")
        else:
            (fo,) = cands
            lib = s.for_libelle[fo]
            ligne.update({"FOR": fo, "libelle_for": lib,
                          "noeud": f"dn:{niv}:{specialite(niv, norme(lib), 1)}",
                          "metiers": ",".join(sorted(set(par_for.get(fo, [])))),
                          "temoin_uai": f"{sum(1 for u in uais if u in uai_for[fo])}/{len(uais)}"})
            if not ligne["metiers"]:
                alarmes.append(f"{fo} « {lib} » : aucun métier ne la cite dans ses formations minimales")
        lignes.append(ligne)
    doubles = [k for k, n in Counter(x["noeud"] for x in lignes if x["noeud"]).items() if n > 1]
    alarmes += [f"noeud porté par plusieurs filières : {k}" for k in doubles]
    return lignes, alarmes


def lire() -> list[dict]:
    if not TABLE.exists():
        return []
    with TABLE.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def fusionner(neuves: list[dict], anciennes: list[dict]) -> list[dict]:
    """Garde la relecture d'une ligne dont la correspondance n'a pas changé (même filière, même FOR)."""
    avant = {(x["type"], x["filiere"]): x for x in anciennes}
    out = []
    for x in neuves:
        a = avant.get((x["type"], x["filiere"]))
        if a and a["FOR"] == x["FOR"] and x["statut"] != "sans_correspondance":
            x = {**x, **{k: a[k] for k in RELECTURE}}
        out.append(x)
    return out


def ecrire(lignes: list[dict]) -> None:
    with TABLE.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLONNES, delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows([{k: str(x[k]) for k in COLONNES} for x in lignes])


def ecarts(fichier: list[dict], regeneree: list[dict]) -> list[str]:
    cles = [k for k in COLONNES if k not in RELECTURE]
    a = {(x["type"], x["filiere"]): {k: str(x[k]) for k in cles} for x in fichier}
    b = {(x["type"], x["filiere"]): {k: str(x[k]) for k in cles} for x in regeneree}
    return [f"{k} : {a.get(k)} dans le fichier, {b.get(k)} regénéré" for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, default=BASE)
    ap.add_argument("--verifier", action="store_true")
    a = ap.parse_args()
    lignes, alarmes = construire(a.base)
    for x in alarmes:
        print("alarme :", x)
    if a.verifier:
        e = ecarts(lire(), lignes)
        print("\n".join(e) or "à jour")
        sys.exit(1 if e else 0)
    ecrire(fusionner(lignes, lire()))
    print(f"{TABLE.relative_to(RACINE)} : {len(lignes)} filières, "
          f"{sum(1 for x in lignes if x['FOR'])} avec une FOR, {sum(int(x['fiches']) for x in lignes)} fiches")
