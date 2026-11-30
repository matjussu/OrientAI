"""Carte v1 (ordre 2026-11-30-1825), copie de carte_v0, seule adaptation : le JSON de sortie porte la base dans son nom.
Axe métiers : ce qui existe dans les sources ouvertes contre ce que la base sait, dans les deux sens.

Lecture seule, hors ligne. Entrées (chemins en argument, bruts du 05/10 dans _orientai-ref/metiers/bruts-2026-10-05) :
  --onisep-metiers  XML Idéo-fiches métiers
  --onisep-es       CSV Idéo-actions de formation du supérieur
  --rncp-standard / --rncp-rome / --rncp-certif  CSV de l'export RNCP
  --rome-codes      CSV référentiel code ROME (ROME 4.0)
  --base            base servie (mode=ro)

Sens 1, « je veux devenir X » : un métier Onisep -> ses formations minimales requises (FOR.xxx) -> les actions de
formation du supérieur qui portent ce FOR -> celles que la base a (même rapprocheur que compare_onisep.py).
Sens 2, « après ces études, quels métiers » : une fiche de la base -> un métier précis. Mesuré par mesure_base.py ;
ici on mesure ce que les sources permettraient : une action Onisep porte un code RNCP (URL du référentiel), le RNCP
porte des codes ROME. On compte les actions du supérieur dont le RNCP a au moins un code ROME.
Salaire et perspectives : comptés dans les sources (texte « Salaire » des fiches Onisep), et dans la base (faits
portés par les nœuds métier).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from compare_onisep import famille_onisep, rapprocheur  # noqa: E402


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:12]


def lire_csv(p: Path) -> list[dict]:
    return list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))


def main(a) -> dict:
    racine = ET.parse(a.onisep_metiers).getroot()
    metiers = {}
    for m in racine:
        mid = m.findtext("identifiant")
        vie = m.findtext("vie_professionnelle") or ""
        metiers[mid] = {
            "nom": m.findtext("nom_metier"),
            "niveau": m.findtext("niveau_acces_min/libelle"),
            "for": [f.findtext("id") for f in m.findall("formations_min_requise/formation_min_requise")],
            "rome": [r.text for r in m.findall("romesV3/romeV3")],
            "salaire_texte": "alaire" in vie,
        }

    es = lire_csv(a.onisep_es)
    est_en_base = rapprocheur(a.base)
    af_par_for = defaultdict(list)
    for li in es:
        fid = li["FOR URL et ID Onisep"].rsplit("/", 1)[-1]
        af_par_for[fid].append(li)

    # Sens 1
    s1 = Counter()
    exemples_sans = []
    for mid, m in metiers.items():
        s1["metiers"] += 1
        if not m["for"]:
            s1["sans_formation_requise"] += 1
            continue
        afs = [li for f in m["for"] for li in af_par_for.get(f, [])]
        if not afs:
            s1["formation_requise_hors_superieur"] += 1  # CAP, bac pro, ou FOR absent du fichier du supérieur
            continue
        s1["formation_requise_dans_le_superieur"] += 1
        n_base = sum(est_en_base(li) for li in afs)
        s1["actions_atteintes"] += len(afs)
        s1["actions_atteintes_en_base"] += n_base
        if n_base:
            s1["au_moins_une_action_en_base"] += 1
        elif len(exemples_sans) < 12:
            exemples_sans.append(f"{m['nom']} -> {famille_onisep(afs[0])} ({len(afs)} actions, 0 en base)")
    s1["avec_texte_salaire"] = sum(m["salaire_texte"] for m in metiers.values())
    s1["avec_code_rome"] = sum(bool(m["rome"]) for m in metiers.values())

    # Sens 2 : RNCP -> ROME
    std = {r["Numero_Fiche"]: r for r in lire_csv(a.rncp_standard)}
    rome_par_rncp = defaultdict(set)
    for r in lire_csv(a.rncp_rome):
        if r.get("Codes_Rome_Code"):
            rome_par_rncp[r["Numero_Fiche"]].add(r["Codes_Rome_Code"])
    s2 = Counter()
    for li in es:
        m = re.search(r"/rncp/(\d+)", li["FOR URL référentiel"] or "")
        s2["actions"] += 1
        if not m:
            continue
        num = f"RNCP{m.group(1)}"
        s2["avec_code_rncp"] += 1
        fiche = std.get(num)
        if fiche and fiche["Actif"] == "ACTIVE":
            s2["rncp_actif"] += 1
        if rome_par_rncp.get(num):
            s2["rncp_avec_rome"] += 1
            s2["rncp_avec_rome_et_en_base"] += est_en_base(li)

    rncp_sup = Counter()
    for num, r in std.items():
        if r["Actif"] == "ACTIVE" and r["Nomenclature_Europe_Niveau"] in ("NIV5", "NIV6", "NIV7", "NIV8"):
            rncp_sup[r["Nomenclature_Europe_Niveau"]] += 1
            rncp_sup["total_actifs_niv5_8"] += 1
            rncp_sup["avec_rome"] += bool(rome_par_rncp.get(num))

    rome_codes = lire_csv(a.rome_codes) if a.rome_codes.suffix == ".csv" else []
    con = sqlite3.connect(f"file:{a.base}?mode=ro", uri=True)
    base_onisep = {v for (v,) in con.execute("SELECT valeur FROM identifiant WHERE systeme='onisep_met'")}
    base_m = {
        "sha": sha(a.base),
        "noeuds_metier": con.execute("SELECT count(*) FROM noeud WHERE type_noeud='metier'").fetchone()[0],
        # v1 : faits de contexte portés par les métiers depuis VM (salaire du débutant, marché du travail, Onisep)
        "metiers_par_indicateur": dict(con.execute(
            "SELECT f.indicateur, count(DISTINCT f.portee) FROM fait f JOIN noeud n ON n.noeud_id=f.portee "
            "WHERE n.type_noeud='metier' GROUP BY 1").fetchall()),
        "metiers_onisep_en_base": len(base_onisep & set(metiers)),
        "faits_salaire_ou_perspective_sur_metier": con.execute(
            "SELECT count(*) FROM fait f JOIN noeud n ON n.noeud_id=f.portee WHERE n.type_noeud='metier' "
            "AND f.famille IN ('insertion')").fetchone()[0],
    }
    return {
        "entrees": {k: {"chemin": str(v), "sha256": sha(v)} for k, v in vars(a).items() if isinstance(v, Path)},
        "onisep_metiers": len(metiers),
        "sens1_devenir_x": dict(s1), "sens1_exemples_sans_action_en_base": exemples_sans,
        "sens2_actions_vers_metiers_par_rncp_rome": dict(s2),
        "rncp_actifs_niveaux_5_a_8": dict(rncp_sup),
        "rome4_fiches": len(rome_codes),
        "base": base_m,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for k in ("onisep-metiers", "onisep-es", "rncp-standard", "rncp-rome", "rncp-certif", "rome-codes"):
        p.add_argument(f"--{k}", type=Path, required=True)
    p.add_argument("--base", type=Path, default=Path("data/processed/base_etape_c.sqlite"))
    a = p.parse_args()
    a.base = a.base.resolve()
    res = main(a)
    (ICI / f"mesure_metiers_{res['base']['sha']}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "entrees"}, ensure_ascii=False, indent=1))
