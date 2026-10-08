"""Correctif 2 du rebanc du lot 4, critère K1 : rejoue sur une base les appels `metiers` par mention des conversations
N4 (BTS CIEL) des archives du rebanc du 08/10, relus dans les archives (rien de tapé), avec le code de ce dépôt.

    PYTHONPATH=. python3 docs/couverture/lot4/mesures/rejeu_k1_mentions.py <base.sqlite>
"""
import json
import sqlite3
import sys

from src.base_c import outils as bc
from src.v2 import metiers as mt

D = "results/demo/2026-10-08-couverture-lot4-rebanc"
con = sqlite3.connect(f"file:{sys.argv[1]}?mode=ro", uri=True)
B = [m for (m,) in con.execute("SELECT libelle_metier FROM metier_lu WHERE de LIKE '%OPTION B ELECTRONIQUE%'")]
A = [m for (m,) in con.execute("SELECT libelle_metier FROM metier_lu WHERE de LIKE '%OPTION A INFORMATIQUE%'")
     if m not in B]
print("métiers de B :", B, "| propres à A :", A)
for p in (1, 2, 3):
    r = json.load(open(f"{D}/reponses_rebanc_v2i_passe{p}.json", encoding="utf-8"))
    for c in r["conversations"]:
        if c["id"] != "N4":
            continue
        for t in c["tours"]:
            for o in t.get("outils") or []:
                a = o.get("arguments") or o.get("args")
                a = json.loads(a) if isinstance(a, str) and a.strip().startswith("{") else a
                if o.get("nom") != "metiers" or not isinstance(a, dict) or not a.get("mention"):
                    continue
                try:
                    s = mt.depuis_formation_v06(con, {}, None, a["mention"])[0]
                    verdict = (f"rend : B complète={all(b in s for b in B)}, un métier propre à A={any(x in s for x in A)}"
                               f" | {s.splitlines()[0][:100]}")
                except bc.FiltreInvalide as e:
                    verdict = f"REFUS : {str(e)[:170]}"
                print(f"P{p} N4.{t['message']} {a['mention']!r}\n   {verdict}")
