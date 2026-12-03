"""Formations en apprentissage (Parcoursup) par cas « propositions / en recherche de contrat », sur la base servie.
Ordre 2026-12-03-1017, hors ligne.   .venv/bin/python docs/verite/m1-phrases/cas_apprentissage.py [base]"""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

BASE = Path(sys.argv[1]) if len(sys.argv) > 1 else \
    Path.home() / "projets/clairiere/ref/train-verite-2026-12-01/base/base_etape_c.sqlite"
con = sqlite3.connect(BASE)
# Champs de `valeur_lue` (relus le 03/12 sur psup_app:46220) : propositions_envoyees_bilan_final (prop_tot),
# voeux_recherche_contrat (nb_rech_con), session 2025.
NOMS = {"propositions_envoyees_bilan_final": "propositions", "voeux_recherche_contrat": "voeux_recherche_contrat"}
v = {}
for i, ch, x in con.execute("SELECT id, champ, valeur_num FROM valeur_lue WHERE session = '2025' AND champ IN "
                            "('propositions_envoyees_bilan_final', 'voeux_recherche_contrat') AND id LIKE 'psup_app:%'"):
    v.setdefault(i, {})[NOMS[ch]] = x
c = Counter()
for i, d in v.items():
    p, r = d.get("propositions"), d.get("voeux_recherche_contrat")
    if p is None or r is None:
        c["une_valeur_absente"] += 1
    elif p == 0 and r > 0:
        c["zero_proposition_et_recherche_de_contrat"] += 1
    elif p == 0 and r == 0:
        c["zero_proposition_zero_recherche"] += 1
    elif p > 0 and r > 0:
        c["propositions_et_recherche_de_contrat"] += 1
    else:
        c["propositions_sans_recherche"] += 1
print(json.dumps({"formations_psup_app_avec_une_des_deux_valeurs": len(v), "cas": dict(c.most_common()),
                  "psup_app_46220": v.get("psup_app:46220")}, ensure_ascii=False, indent=1))
