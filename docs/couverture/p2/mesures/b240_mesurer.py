"""Usage : python docs/couverture/p2/mesures/b240_mesurer.py <base.sqlite> <appels.json> <sortie.json>, sous unshare -rn.

B240 : E12 hors ligne, puis les appels réels trouver_formation avec commune (traces d'octobre) : combien reçoivent la
ligne « ailleurs », combien de fiches, durée avant/après (levier ailleurs_ignore)."""
import json, os, sys, time
sys.path.insert(0, ".")
from src.eval.couverture.acces import outils_servis
from src.v2.pipeline import EtatConversation
base, appels, sortie = sys.argv[1], sys.argv[2], sys.argv[3]
o = outils_servis(base, True)
def jouer(nom, a):
    t = time.perf_counter(); r = o.executer(nom, a, EtatConversation()); return r, time.perf_counter() - t
e12 = {"texte": "sciences des organisations", "commune": "Paris"}
r, _ = jouer("trouver_formation", e12)
res = {"e12": {"texte": r.texte, "ids": r.ids, "ailleurs": r.meta.get("ailleurs")}}
os.environ["ORIENTIA_SABOTAGE_V2"] = "ailleurs_ignore"
r0, _ = jouer("trouver_formation", e12)
res["e12_sabote"] = {"ids": r0.ids, "ailleurs": r0.meta.get("ailleurs")}
del os.environ["ORIENTIA_SABOTAGE_V2"]
cas = [c for c in json.load(open(appels, encoding="utf-8")) if c["outil"] == "trouver_formation"]
lignes, durees, durees0 = [], [], []
for c in cas:
    os.environ["ORIENTIA_SABOTAGE_V2"] = "ailleurs_ignore"
    r0, d0 = jouer("trouver_formation", c["arguments"]); del os.environ["ORIENTIA_SABOTAGE_V2"]
    r, d = jouer("trouver_formation", c["arguments"])
    durees.append(d); durees0.append(d0)
    if r.meta.get("ailleurs"):
        lignes.append({"arguments": c["arguments"], "ailleurs": r.meta["ailleurs"],
                       "ajout": [l for l in r.texte.splitlines() if l not in r0.texte.splitlines()]})
    assert r.erreur == r0.erreur
med = lambda x: sorted(x)[len(x) // 2]
res["appels"] = {"joues": len(cas), "avec_ailleurs": len(lignes), "mediane_ms_avant": round(1000 * med(durees0), 1),
                 "mediane_ms_apres": round(1000 * med(durees), 1), "max_ms_apres": round(1000 * max(durees), 1),
                 "cas": lignes}
json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res["appels"].items() if k != "cas"}), res["e12"]["ailleurs"], res["e12_sabote"]["ailleurs"])
