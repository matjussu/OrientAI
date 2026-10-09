"""Rejoue hors ligne chaque appel d'outil des passes d'un banc sur un export du code (K6, méthode R5 du lot ménage).
Usage (réseau coupé, depuis un export git archive avec data/ lié) : python rejeu_outils.py <export> <base> <sortie.json> <reponses...>. chercher_connaissance n'est pas rejoué
(connaissance.py et corpus hors du diff du lot : sortie identique par construction, dit tel quel)."""
import json, sys
from pathlib import Path

export, base, sortie, fichiers = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]), sys.argv[4:]
sys.path.insert(0, str(export))
import src.v2.outils as o
from src.v2.conversations import Memoire
assert Path(o.__file__).resolve().is_relative_to(export), o.__file__   # témoin : le code chargé est celui de l'export
print("code chargé :", o.__file__, flush=True)
x = o.Outils(chemin_base=base, conversation=True, fil=True)
x.activer_metiers(v06=True)
mem = Memoire()
res = {}
for f in fichiers:
    d = json.load(open(f, encoding="utf-8"))
    for c in d["conversations"]:
        etat = mem.etat(f"rejeu-p{d['passe']}-{c['conversation_id']}")
        for t in c["tours"]:
            for i, a in enumerate(t.get("outils") or []):
                cle = f"p{d['passe']}.{c['id']}.{t['message']}#{i}"
                if a["nom"] == "chercher_connaissance":
                    res[cle] = {"nom": a["nom"], "non_rejoue": True}
                    continue
                try:
                    r = x.executer(a["nom"], a["arguments"], etat)
                    res[cle] = {"nom": a["nom"], "texte": r.texte, "erreur": r.erreur}
                except Exception as e:
                    res[cle] = {"nom": a["nom"], "exception": f"{type(e).__name__}: {e}"[:300]}
Path(sortie).write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")
print(len(res), "appels", flush=True)
