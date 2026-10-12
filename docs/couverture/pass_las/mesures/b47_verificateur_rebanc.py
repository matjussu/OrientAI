"""B47 (correctif B2) : sur les 75 tours du rebanc PASS/LAS, les chiffres non adossés du premier brouillon (ils déclenchent une
réécriture) et du dernier texte vérifié (ses phrases sont retirées), contre les valeurs des sorties d'outils rejouées
hors ligne par le code chargé ; et le statut des phrases réellement retirées au rebanc.

    python -I b47_verificateur_rebanc.py <racine_code> <base.sqlite> <reponses...>
"""
import json
import sys

racine, base = sys.argv[1:3]
sys.path.insert(0, racine)
from src.v2 import outils as o                                     # noqa: E402
from src.v2 import verificateur as vf                              # noqa: E402
from src.v2.pipeline import EtatConversation, noter_resultat       # noqa: E402

assert vf.__file__.startswith(racine), vf.__file__
x = o.Outils(chemin_base=base, conversation=True, fil=True)
x.activer_metiers(v06=True)
out = {"code": vf.__file__, "sabotage_verificateur": vf._sabotage(), "tours": []}


def non_adosses(texte, etat):
    return [(z["valeur"], z["unite"]) for z in vf.verifier(texte, etat.valeurs)["non_adosses"]]


for f in sys.argv[3:]:
    d = json.load(open(f, encoding="utf-8"))
    for c in d["conversations"]:
        etat = EtatConversation()
        for t in c["tours"]:
            for a in t["outils"]:
                if a.get("erreur") == "plafond":         # refusé par la garde du pipeline, jamais exécuté
                    continue
                r = x.executer(a["nom"], a["arguments"], etat)
                noter_resultat(a["nom"], r, etat, fil=True, metiers=True)
            b = t.get("brouillons") or [t.get("reponse_brute") or ""]
            out["tours"].append({"tour": f"p{d['passe']}.{c['id']}.{t['message']}",
                                 "brouillon_1": non_adosses(b[0], etat), "dernier": non_adosses(b[-1], etat),
                                 "retirees": [non_adosses(p, etat) for p in t.get("phrases_retirees") or []]})
json.dump(out, sys.stdout, ensure_ascii=False, indent=0)
