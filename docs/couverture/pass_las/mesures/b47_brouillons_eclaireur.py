"""B47 : sur les 13 tours de l'éclaireur, les chiffres non adossés du PREMIER texte vérifié de chaque tour (le
brouillon, avant toute réécriture), contre les valeurs des sorties d'outils rejouées hors ligne par un code donné.
Un tour dont la liste n'est pas vide part en réécriture. Comme rejeu_eclaireur.py (même boucle d'appels).

    python -I b47_brouillons_eclaireur.py <racine_code> <base.sqlite> <reponses_1.json> [<reponses_2.json> ...]
"""
import json
import sys

racine, base = sys.argv[1:3]
sys.path.insert(0, racine)
from src.v2 import outils as o                                     # noqa: E402
from src.v2 import verificateur as vf                              # noqa: E402
from src.v2.pipeline import EtatConversation, noter_resultat       # noqa: E402

x = o.Outils(chemin_base=base, conversation=True, fil=True)
x.activer_metiers(v06=True)
out = {"code": vf.__file__, "sabotage": o.sabotage(), "tours": []}
for f in sys.argv[3:]:
    for c in json.load(open(f, encoding="utf-8"))["conversations"]:
        etat = EtatConversation()
        for t in c["tours"]:
            for a in t["outils"]:
                if a.get("erreur") == "plafond":
                    continue
                r = x.executer(a["nom"], a["arguments"], etat)
                noter_resultat(a["nom"], r, etat, fil=True, metiers=True)
            texte = (t.get("brouillons") or [None])[0] or t.get("reponse_brute") or ""
            non = vf.verifier(texte, etat.valeurs)["non_adosses"]
            out["tours"].append({"tour": f"{c['id']}.{t['message']}", "texte_verifie": "brouillon" if t.get("brouillons")
                                 else "reponse_brute", "non_adosses": [(z["valeur"], z["unite"]) for z in non]})
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
