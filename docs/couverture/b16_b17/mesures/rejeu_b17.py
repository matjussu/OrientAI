"""Correctif de la règle B17 (critère `docs/couverture/b16_b17/CRITERE-correctif-b17.md`, section 3) : rejeu hors ligne.

Pour chaque conversation M3 et M5 du rebanc archivé, l'état est reconstruit en rejouant, dans l'ordre, les appels
d'outil archivés de ses tours sur la base du lot. Puis `verifier` et `mal_nommes` sont lancés sur chaque brouillon,
avec le code `src/` du dossier passé en argument (code d'avant, ou code corrigé). Aucun modèle, aucun réseau.

Sortie : pour chaque brouillon, les chiffres relevés par la règle du prédécesseur. Avec `--temoin`, le brouillon de
P1 M3.1 est aussi rejoué avec une phrase d'introduction qui ne nomme plus le SN (R3).

    python3 -I docs/couverture/b16_b17/mesures/rejeu_b17.py <racine_code> <base.sqlite> [--temoin]
"""
import json
import sys

racine, base = sys.argv[1:3]
temoin = "--temoin" in sys.argv
sys.path.insert(0, racine)
from src.v2 import verificateur as vf  # noqa: E402
from src.v2.outils import Outils  # noqa: E402
from src.v2.pipeline import EtatConversation, noter_resultat  # noqa: E402

assert vf.__file__.startswith(racine), vf.__file__
D = "results/demo/2026-10-08-b16-b17-rebanc"
INTRO_AVEC_SN = "Ces chiffres concernent le BTS Systèmes numériques option A « informatique et réseaux », le prédécesseur du BTS CIEL option A (dernière session en 2024) :"
INTRO_SANS_SN = "Ces chiffres concernent ce BTS :"
o = Outils(chemin_base=base, conversation=True, fil=True)
o.activer_metiers(v06=True)


def predecesseur(texte, etat):
    v = vf.verifier(texte, etat.valeurs, vf.chiffres_eleve([]))
    return [m for m in vf.mal_nommes(texte, v["adosses"], etat.valeurs) if "systèmes numériques" in m["faute"]]


out = {"code": vf.__file__, "base": base, "brouillons": []}
for p in (1, 2, 3):
    r = json.load(open(f"{D}/reponses_rebanc_b16b17_v2i_passe{p}.json", encoding="utf-8"))
    for c in r["conversations"]:
        if c["id"] not in ("M3", "M5"):
            continue
        etat = EtatConversation()
        for t in c["tours"]:
            for x in t.get("outils") or []:
                if x.get("execute") is False:
                    continue
                a = x.get("arguments") or {}
                a = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)
                noter_resultat(x["nom"], o.executer(x["nom"], a, etat), etat, fil=True, metiers=True)
            for k, b in enumerate(t.get("brouillons") or []):
                rel = predecesseur(b, etat)
                out["brouillons"].append({"tour": f"P{p} {c['id']}.{t['message']}", "brouillon": k + 1,
                                          "releves": [(m["valeur"], m["ligne"][:90]) for m in rel]})
                if temoin and (p, c["id"], t["message"], k) == (1, "M3", 1, 0):
                    assert INTRO_AVEC_SN in b, "phrase d'introduction du témoin introuvable"
                    sans = b.replace(INTRO_AVEC_SN, INTRO_SANS_SN)
                    out["temoin_intro_sans_sn"] = [(m["valeur"], m["ligne"][:90]) for m in predecesseur(sans, etat)]
out["brouillons_releves"] = sum(1 for x in out["brouillons"] if x["releves"])
print(json.dumps(out, ensure_ascii=False, indent=1))
