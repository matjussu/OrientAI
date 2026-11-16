"""Lignes de session pilotées par un catalogue Parcoursup (vague 1, ordre 2026-11-16-1340).

Conception : `docs/catalogue/CONCEPTION-repetition-2026.md`.

La chaîne de construction lit ses formations Parcoursup dans les jeux des statistiques de session
(`parcoursup_2025`, `parcoursup_apprentissage_2025`). Ces jeux paraissent des mois après l'ouverture d'une session ; le
catalogue (`fr-esr-cartographie_formations_parcoursup`) paraît le jour de l'ouverture. Ce module écrit, à partir du
catalogue de l'année N et des jeux de session 2025, deux fichiers au format exact des jeux de session :
- une formation du catalogue présente en 2025 : sa ligne de 2025, entière (ses chiffres restent ceux de la session
  2025, et le disent) ;
- une formation neuve : une ligne au descriptif seul, aucun chiffre ;
- une formation de 2025 absente du catalogue : aucune ligne.

Une neuve est classée (filière et intitulés de groupe) par le `code_formation` du catalogue, appris sur les formations
présentes aux deux années ; elle hérite des champs de son établissement (même UAI, même fichier) quand il existait en
2025. Ce qui ne peut pas être établi reste vide ; une neuve dont la filière ne peut pas être établie n'a pas de ligne,
et elle est comptée avec son motif dans le rapport. Rien n'est deviné.

`chemin_session(espace)` est le seul point d'accès des modules de la chaîne : sans `ORIENTIA_CATALOGUE`, il rend le
fichier brut 2025 vérifié contre le verrou (comportement d'avant, à l'octet) ; avec `ORIENTIA_CATALOGUE=<N>`, le
fichier écrit par ce module, vérifié contre son manifeste.

Leviers de falsification (règle 9), `ORIENTIA_SABOTAGE_CATALOGUE`, jamais posé hors des tests :
- `defaut` : le chemin par défaut rend un fichier privé de sa dernière ligne ;
- `ligne` : une ligne de 2025 absente du catalogue est gardée ;
- `chiffre` : une neuve reçoit le taux d'accès d'une formation de 2025 de même code ;
- `classement` : un code ambigu est tranché au premier candidat.

Usage :
    python -m src.collect.session_catalogue --annee 2026 [--sortie data/processed]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from src.collect.sources_officielles import RACINE, chemin_verifie

SORTIE_DEFAUT = RACINE / "data/processed"
SESSION_SOURCE = "2025"
BRUTS = {"psup": "parcoursup_2025", "app": "parcoursup_apprentissage_2025"}
GROUPE = ("fili", "form_lib_voe_acc", "fil_lib_voe_acc")
# Champs qui ne dépendent que de l'établissement : une seule valeur par UAI dans chaque fichier de 2025 (mesuré le
# 16/11 sur 4 058 UAI Parcoursup et 3 896 UAI apprentissage, 0 UAI à valeurs multiples pour chacun de ces champs).
CHAMPS_ETABLISSEMENT = ("g_ea_lib_vx", "contrat_etab", "dep", "dep_lib", "region_etab_aff", "acad_mies", "ville_etab",
                        "etablissement_id_paysage", "acad_mies_id", "region_etab_aff_id")
RAISON_NEUVE = ("formation nouvelle du catalogue {annee} : les chiffres de sa première session ne sont pas encore "
                "publiés")


def sabotage() -> str | None:
    return os.environ.get("ORIENTIA_SABOTAGE_CATALOGUE") or None


def norme(t: str | None) -> str:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def lire(p: Path) -> tuple[list[str], list[dict]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f, delimiter=";")
        return list(r.fieldnames or []), list(r)


def chemin_session(espace: str) -> Path:
    """Fichier des lignes de session de `espace` (« psup » ou « app ») que la chaîne doit lire."""
    annee = os.environ.get("ORIENTIA_CATALOGUE")
    if not annee:
        chemin = chemin_verifie(BRUTS[espace])
        if sabotage() == "defaut":
            tmp = Path(tempfile.mkdtemp()) / chemin.name
            lignes = chemin.read_bytes().rstrip(b"\n").split(b"\n")
            tmp.write_bytes(b"\n".join(lignes[:-1]) + b"\n")
            return tmp
        return chemin
    sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    chemin = sortie / f"session_catalogue_{annee}_{espace}.csv"
    manifeste = json.loads((sortie / f"session_catalogue_{annee}.manifest.json").read_text(encoding="utf-8"))
    if manifeste["sorties"][espace]["sha256"] != sha256(chemin):
        raise RuntimeError(f"{chemin.name} ne correspond plus à son manifeste : relancer session_catalogue")
    return chemin


def catalogue_demande() -> dict | None:
    """Pour le manifeste de la base : l'année du catalogue demandé et l'empreinte du manifeste de ses lignes."""
    annee = os.environ.get("ORIENTIA_CATALOGUE")
    if not annee:
        return None
    sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    return {"annee": annee, "manifeste_sha256": sha256(sortie / f"session_catalogue_{annee}.manifest.json")}


def fiches_du_catalogue() -> dict[str, set[str]] | None:
    """Pour les contrôles de la base : ids de fiche sortis du catalogue demandé et ids neufs qu'il a classés ; None
    sans catalogue demandé (les contrôles gardent alors leur sens d'avant, à l'identique)."""
    annee = os.environ.get("ORIENTIA_CATALOGUE")
    if not annee:
        return None
    sortie = Path(os.environ.get("ORIENTIA_CATALOGUE_DIR") or SORTIE_DEFAUT)
    ids = json.loads((sortie / f"session_catalogue_{annee}.ids.json").read_text(encoding="utf-8"))
    pref = {"psup": "psup:", "app": "psup_app:"}
    return {"sorties": {pref[e] + g for e, v in ids["ids_sortis"].items() for g in v},
            "neuves": {pref[e] + g for e, v in ids["ids_neuves"].items() for g in v}}


def chemin_cartographie() -> Path:
    """Catalogue dont la chaîne lit les intitulés et les identifiants Paysage : celui de N si demandé, sinon 2025."""
    return chemin_verifie(f"cartographie_parcoursup_{os.environ.get('ORIENTIA_CATALOGUE') or SESSION_SOURCE}")


def paysage_par_gta() -> dict[str, str]:
    """Identifiant Paysage de l'établissement de chaque formation : celui du catalogue lu, et à défaut celui du
    catalogue 2025 pour la même formation. Mesure du 16/11 : le catalogue 2026 a perdu l'identifiant de 200 formations
    présentes en 2025 (59 à l'université de Brest, 48 à Montpellier Paul-Valéry...) et n'en a changé que 2 ; sans repli,
    leur insertion se décroche (T-COHERENCE, T-RESUME). Sans catalogue demandé, le repli est le fichier lui-même."""
    def lire_paysage(p: Path) -> dict[str, str]:
        return {li["gta"]: li["etablissement_id_paysage"] for li in lire(p)[1] if li.get("etablissement_id_paysage")}

    paysage = lire_paysage(chemin_verifie(f"cartographie_parcoursup_{SESSION_SOURCE}"))
    if os.environ.get("ORIENTIA_CATALOGUE"):
        paysage.update(lire_paysage(chemin_cartographie()))
    return paysage


class Classeur:
    """Filière et intitulés de groupe d'une neuve, appris sur les formations présentes les deux années."""

    def __init__(self, communes: list[tuple[dict, dict]]):
        self.par_code: dict[str, set[tuple]] = defaultdict(set)
        for cat, ligne in communes:
            self.par_code[cat["code_formation"]].add(tuple(ligne[c] for c in GROUPE))

    def classer(self, cat: dict) -> tuple[tuple | None, str]:
        candidats = self.par_code.get(cat["code_formation"])
        if not candidats:
            return None, "code_formation inconnu en 2025"
        if len(candidats) == 1:
            return next(iter(candidats)), "code univoque"
        if sabotage() == "classement":
            return sorted(candidats)[0], "code ambigu, premier candidat (sabotage)"
        nom = norme(cat["nm"])
        # Le plus souvent, un même code couvre une formation et sa version d'accès santé : le nom au catalogue dit
        # laquelle (« Accès Santé (LAS) », « PASS »). Règle contrôlée sur les formations présentes les deux années
        # (`valider`), jamais appliquée sans ce contrôle.
        mots = f" {nom} "
        if " pass " in mots or "parcours d acces specifique sante" in nom:
            voulu = {"PASS"}
        elif "acces sante" in nom or " las " in mots:
            voulu = {"Licence_Las"}
        else:
            voulu = None
        retenus = [c for c in candidats if (c[0] in voulu if voulu else c[0] not in ("PASS", "Licence_Las"))]
        if len(retenus) == 1:
            return retenus[0], "code ambigu, tranché par l'accès santé"
        par_intitule = [c for c in (retenus or candidats) if norme(c[2]) and norme(c[2]) in nom]
        if len(par_intitule) == 1:
            return par_intitule[0], "code ambigu, tranché par l'intitulé"
        return None, f"code ambigu ({len(candidats)} candidats, {len(retenus)} par l'accès santé)"

    def valider(self, communes: list[tuple[dict, dict]]) -> dict:
        """Témoin : la règle des codes ambigus, jouée sur les formations dont on connaît la vraie filière (2025)."""
        c = Counter()
        for cat, ligne in communes:
            if len(self.par_code.get(cat["code_formation"], ())) < 2:
                continue
            groupe, motif = self.classer(cat)
            vrai = tuple(ligne[k] for k in GROUPE)
            c["ambigues"] += 1
            c["tranchees"] += groupe is not None
            c["justes"] += groupe == vrai
            c["fausses"] += groupe is not None and groupe != vrai
        return dict(c)


def construire(annee: str, catalogue: Path, sessions: dict[str, Path]) -> tuple[dict, dict]:
    _, cat_lignes = lire(catalogue)
    cat = {li["gta"]: li for li in cat_lignes if li.get("gta")}
    entetes, par_gta = {}, {}
    for espace, p in sessions.items():
        entetes[espace], lignes = lire(p)
        par_gta[espace] = {li["cod_aff_form"]: li for li in lignes}

    communes = [(cat[g], par_gta[e][g]) for e in par_gta for g in par_gta[e] if g in cat]
    classeur = Classeur(communes)
    temoin_classement = classeur.valider(communes)
    etab = {e: {} for e in par_gta}
    for e, lignes in par_gta.items():
        for li in lignes.values():
            etab[e].setdefault(li["cod_uai"].upper(), {c: li.get(c, "") for c in CHAMPS_ETABLISSEMENT})

    # Département d'une neuve dont l'établissement n'existait pas : le catalogue n'a que le nom ; le code et
    # l'académie viennent des lignes de 2025 du même fichier, où nom -> code et code -> académie sont univoques
    # (mesuré le 16/11 : 0 nom ambigu sur 106 et 102, 0 code à plusieurs académies). Noms comparés sans accents.
    dep_par_nom, acad_par_dep = {e: {} for e in par_gta}, {e: {} for e in par_gta}
    for e, lignes in par_gta.items():
        noms, acads = defaultdict(set), defaultdict(set)
        for li in lignes.values():
            noms[norme(li.get("dep_lib"))].add(li.get("dep", ""))
            acads[li.get("dep", "")].add(li.get("acad_mies", ""))
        # Un nom vide n'apprend rien (une ligne corse de 2025 a un code sans nom).
        dep_par_nom[e] = {k: next(iter(v)) for k, v in noms.items() if k and len(v) == 1}
        acad_par_dep[e] = {k: next(iter(v)) for k, v in acads.items() if len(v) == 1}

    sorties = {e: [] for e in par_gta}
    rapport = {"annee": annee, "motifs_neuves": Counter(), "gardees": Counter(), "neuves": Counter(), "non_classees": Counter(),
               "non_classees_par_type": Counter(), "sorties": {}, "neuves_etab_inconnu": Counter(),
               "ids_sortis": {}, "ids_non_classes": [], "ids_neuves": {"psup": [], "app": []}, "temoin_classement_sur_2025": temoin_classement}
    for g, c in cat.items():
        espace = "app" if c["app"] else "psup"
        if g in par_gta[espace]:
            sorties[espace].append(dict(par_gta[espace][g]))
            rapport["gardees"][espace] += 1
            continue
        groupe, motif = classeur.classer(c)
        rapport["motifs_neuves"][motif.split(" (")[0]] += 1
        if groupe is None:
            rapport["non_classees"][motif.split(" (")[0]] += 1
            rapport["non_classees_par_type"][c["tf"]] += 1
            rapport["ids_non_classes"].append(g)
            continue
        ligne = {k: "" for k in entetes[espace]}
        ligne.update({"session": annee, "cod_aff_form": g, "cod_uai": c["etab_uai"], "lib_for_voe_ins": c["nm"],
                      "lib_comp_voe_ins": f"{c['etab_nom']} - {c['nm']}", "lien_form_psup": c["fiche"],
                      "g_olocalisation_des_formations": c["etab_gps"]})
        ligne.update(dict(zip(GROUPE, groupe)))
        heritage = etab[espace].get(c["etab_uai"].upper())
        if heritage:
            ligne.update({k: v for k, v in heritage.items() if k in ligne})
        else:
            dep = dep_par_nom[espace].get(norme(c["departement"]))
            motif = None if dep else "département non établi"
            if dep and not c["commune"].strip():
                motif = "commune absente du catalogue"
            if motif:
                rapport["non_classees"][motif] += 1
                rapport["non_classees_par_type"][c["tf"]] += 1
                rapport["ids_non_classes"].append(g)
                continue
            rapport["neuves_etab_inconnu"][espace] += 1
            ligne.update({"dep": dep, "acad_mies": acad_par_dep[espace].get(dep, "")})
            ligne.update({"g_ea_lib_vx": c["etab_nom"], "ville_etab": c["commune"], "dep_lib": c["departement"],
                          "region_etab_aff": c["region"],
                          "contrat_etab": "Public" if c["tc"] == "Publics" else ""})
            if "etablissement_id_paysage" in ligne:
                ligne["etablissement_id_paysage"] = c["etablissement_id_paysage"]
        if sabotage() == "chiffre":
            soeur = next((li for (cc, li) in communes if cc["code_formation"] == c["code_formation"]), None)
            if soeur and "taux_acces_ens" in ligne:
                ligne["taux_acces_ens"] = soeur.get("taux_acces_ens", "")
        sorties[espace].append(ligne)
        rapport["neuves"][espace] += 1
        rapport["ids_neuves"][espace].append(g)

    for e in par_gta:
        absentes = [g for g in par_gta[e] if g not in cat]
        rapport["sorties"][e] = len(absentes)
        rapport["ids_sortis"][e] = sorted(absentes)
        if sabotage() == "ligne" and absentes:
            sorties[e].append(dict(par_gta[e][absentes[0]]))
    return {"entetes": entetes, "sorties": sorties}, rapport


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--annee", required=True)
    ap.add_argument("--sortie", type=Path, default=SORTIE_DEFAUT)
    args = ap.parse_args(argv)
    catalogue = chemin_verifie(f"cartographie_parcoursup_{args.annee}")
    sessions = {e: chemin_verifie(n) for e, n in BRUTS.items()}
    fichiers, rapport = construire(args.annee, catalogue, sessions)
    args.sortie.mkdir(parents=True, exist_ok=True)
    manifeste = {
        "commande": f"python -m src.collect.session_catalogue --annee {args.annee}",
        "conception": "docs/catalogue/CONCEPTION-repetition-2026.md",
        "entrees": {f"cartographie_parcoursup_{args.annee}": sha256(catalogue),
                    **{n: sha256(sessions[e]) for e, n in BRUTS.items()},
                    "verrou": sha256(RACINE / "data/reference/sources_officielles.json")},
        "session_des_chiffres_gardes": SESSION_SOURCE,
        "raison_chiffres_neuves": RAISON_NEUVE.format(annee=args.annee),
        "sabotage": sabotage(),
        "sorties": {},
        "rapport": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in rapport.items()
                    if k not in ("ids_sortis", "ids_non_classes", "ids_neuves")},
    }
    for e, lignes in fichiers["sorties"].items():
        chemin = args.sortie / f"session_catalogue_{args.annee}_{e}.csv"
        with open(chemin, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fichiers["entetes"][e], delimiter=";", extrasaction="ignore")
            w.writeheader()
            w.writerows(lignes)
        manifeste["sorties"][e] = {"chemin": chemin.name, "lignes": len(lignes), "sha256": sha256(chemin)}
    (args.sortie / f"session_catalogue_{args.annee}.ids.json").write_text(
        json.dumps({"ids_sortis": rapport["ids_sortis"], "ids_non_classes": rapport["ids_non_classes"],
                    "ids_neuves": rapport["ids_neuves"]},
                   ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (args.sortie / f"session_catalogue_{args.annee}.manifest.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifeste["rapport"], ensure_ascii=False, indent=1))
    print({e: v["lignes"] for e, v in manifeste["sorties"].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
