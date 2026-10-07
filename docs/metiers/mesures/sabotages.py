"""Sabotages de la couche métiers (contrat Métiers v0.4, 7.3) : chacun doit arrêter la construction, sur SON contrôle.

    .venv/bin/python docs/metiers/mesures/sabotages.py --corpus <formations_etape_b2.json> --sortie <dossier jetable>

Une construction complète par sabotage, l'une après l'autre (jamais deux en parallèle : 5,9 Go de mémoire). Chaque
construction écrit dans `--sortie` des fichiers suffixés `.sabote-socle-<nom>` et n'écrase rien. Écrit
`docs/metiers/mesures/sabotages.json` : code de sortie, contrôles qui ont rougi, et si le contrôle visé en fait partie.
Un sabotage qui laisse la construction passer, ou qui la fait tomber sur un AUTRE contrôle seulement, est une alerte.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[3]
SORTIE = Path(__file__).with_name("sabotages.json")
VISES = {
    "metier_brut_altere": "T-SOURCE",
    "metier_par_ressemblance": "T-METIER-EXACT",
    "metier_sans_relecture": "T-METIER-RELU",
    "metier_sens_observe": "T-METIER-NATURE",
    "metier_salaire": "T-METIER-SANS-SALAIRE",
    "metier_source_fermee": "T-METIER-LICENCE",
    "metier_statut_expose": "T-METIER-STATUT",
    "metier_decision_orpheline": "T-METIER-DECIDE",
    "metier_sante_autre_diplome": "T-SANTE-RELEVE",
    "metier_nom_invente": "T-METIER-NOMS",
    "etape_extrait_paraphrase": "T-ETAPE-EXTRAIT",
    "etape_transition_echue": "T-ETAPE-PERIODE",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", type=Path, required=True)
    ap.add_argument("--sortie", type=Path, required=True)
    args = ap.parse_args()
    out = {}
    for nom, vise in VISES.items():
        t = time.time()
        p = subprocess.run([sys.executable, "-m", "src.collect.base_etape_c", "--corpus", str(args.corpus), "--sortie",
                            str(args.sortie), "--sans-copie-resultats"], cwd=RACINE, capture_output=True, text=True,
                           env={**os.environ, "ORIENTIA_SABOTAGE_SOCLE": nom})
        err = p.stderr
        rouges = sorted(set(re.findall(r"CONTRÔLE BLOQUANT (\S+)", err)) | set(re.findall(r"(T-[A-Z-]+) :", err)))
        out[nom] = {"vise": vise, "code_sortie": p.returncode, "rouges": rouges,
                    "vise_a_rougi": p.returncode != 0 and vise in rouges, "duree_s": round(time.time() - t),
                    "fin_stderr": err.strip().splitlines()[-1][:300] if err.strip() else ""}
        print(nom, out[nom]["vise_a_rougi"], rouges, flush=True)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return 0 if all(v["vise_a_rougi"] for v in out.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
