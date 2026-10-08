"""Rebanc du lot 4 : F7 rejoué hors ligne sur les brouillons archivés des tours N6 et N7 (limite de voie de MET.51), avec
le code de ce dépôt et l'état reconstruit par les appels d'outil archivés (`noter_resultat`, le chemin de la boucle).
Dit, phrase par phrase, quelle condition de F7 manque. Lecture seule, aucun modèle.

    PYTHONPATH=. python3 docs/couverture/lot4/mesures/rejeu_f7_n6n7.py <base.sqlite>
"""
import json
import sys

from src.v2 import metiers as mt
from src.v2 import verificateur as vf
from src.v2.outils import Outils
from src.v2.pipeline import EtatConversation, noter_resultat

D = "results/demo/2026-10-08-couverture-lot4-rebanc"
o = Outils(chemin_base=sys.argv[1], conversation=True, fil=True)
o.activer_metiers(v06=True)
lex = o.lexique_metiers
for p in (1, 2, 3):
    r = json.load(open(f"{D}/reponses_rebanc_v2i_passe{p}.json", encoding="utf-8"))
    for c in r["conversations"]:
        if c["id"] not in ("N6", "N7"):
            continue
        t = c["tours"][0]
        etat = EtatConversation()
        for x in t.get("outils") or []:
            a = x.get("arguments") or x.get("args") or {}
            a = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)
            noter_resultat(x["nom"], o.executer(x["nom"], a, etat), etat, fil=True, metiers=True)
        voies = vf.voies_reliees(etat.metiers_couples, lex)
        brouillon = (t.get("brouillons") or [t["reponse_brute"]])[0]
        an = vf.AnalyseC5(brouillon, lex, getattr(o, "lexique_diplomes", None))
        releves = vf.voie_v06(an, voies)
        print(f"\n=== P{p} {c['id']}.1 : voies reliées {voies} ; F7 relève {len(releves)} phrase(s)")
        for i, u in enumerate(an.unites):
            for m in u["metiers"]:
                if m["noeud"] not in ("met:MET.51", "met:MET.85"):
                    continue
                reliee = voies.get(m["noeud"]) or set()
                autres = mt.disciplines(u["phrase"]) - reliee
                portee = [u] + [an.unites[j] for j in (i + 1,) if j < len(an.unites) and an.unites[j]["para"] == u["para"]]
                print(f"  {m['noeud']} | voie reliée {sorted(reliee)} | autre discipline dans la phrase {sorted(autres)} | "
                      f"mot d'étape {bool(vf._ETAPE_DISCIPLINE.search(u['sans_accents']))} | limite dite "
                      f"{any(vf._RESTRICTION_VOIE.search(x['sans_accents']) for x in portee)}\n    « {u['phrase'][:170]} »")
        if not any(m["noeud"] == "met:MET.51" for u in an.unites for m in u["metiers"]):
            print("  aucune phrase où l'analyse reconnaît MET.51")
