"""Rejeu hors ligne des appels d'outils des 13 tours de l'éclaireur PASS/LAS (10/10), sur un export du code, puis
vérification des phrases que le vérificateur avait retirées (champ `phrases_retirees`) contre les valeurs du rejeu.

    python -I rejeu_eclaireur.py <racine_code> <base.sqlite> <sortie.json> <reponses_1.json> [<reponses_2.json> ...]

À lancer depuis le worktree (le corpus et les données relatives s'y lisent) ; `racine_code` est l'export dont on charge
`src/` (témoin : `__file__` de src.v2.sante, écrit dans la sortie). `chercher_connaissance` tourne sans embedding,
donc en repli lexical : ses sorties se comparent rejeu contre rejeu (deux codes), pas contre l'archive.
"""
import json
import sys

racine, base, sortie = sys.argv[1:4]
sys.path.insert(0, racine)
from src.v2 import outils as o                                     # noqa: E402
from src.v2 import sante                                           # noqa: E402
from src.v2 import verificateur as vf                              # noqa: E402
from src.v2.pipeline import EtatConversation, noter_resultat       # noqa: E402

x = o.Outils(chemin_base=base, conversation=True, fil=True)
x.activer_metiers(v06=True)
out = {"code": sante.__file__, "tours": []}
for f in sys.argv[4:]:
    for c in json.load(open(f, encoding="utf-8"))["conversations"]:
        etat = EtatConversation()
        for t in c["tours"]:
            appels = []
            for a in t["outils"]:
                if a.get("erreur") == "plafond":          # refusé par la garde du pipeline, jamais exécuté
                    continue
                r = x.executer(a["nom"], a["arguments"], etat)
                noter_resultat(a["nom"], r, etat, fil=True, metiers=True)
                appels.append({"nom": a["nom"], "arguments": a["arguments"], "texte": r.texte})
            retirees = [{"phrase": p, "chiffres": len(vf.chiffres(p)),
                         "non_adosses": [(z["valeur"], z["unite"]) for z in vf.verifier(p, etat.valeurs)["non_adosses"]]}
                        for p in t.get("phrases_retirees") or []]
            out["tours"].append({"tour": f"{c['id']}.{t['message']}", "appels": appels, "retirees": retirees})
json.dump(out, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({"code": out["code"], "tours": len(out["tours"]),
                  "phrases_retirees": sum(len(t["retirees"]) for t in out["tours"]),
                  "passeraient": sum(not r["non_adosses"] for t in out["tours"] for r in t["retirees"])},
                 ensure_ascii=False))
