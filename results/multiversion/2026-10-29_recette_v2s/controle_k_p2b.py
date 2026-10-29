"""K-P2b (B241, REGLE section 4) par le code, sur tous les bancs de la recette v2s : une fourchette « de a à b » ou « entre
a et b » en % ou en € dans une réponse, alors que l'outil a rendu dans le même tour les bornes d'un ensemble de même unité
(valeurs à portée « ensemble ... », `chercher_formations` et `lire_fiche`, B241), est relevée si elle sort de l'enveloppe
[min des minimums, max des maximums] de ces ensembles. Relevés relus à la main. Témoin positif dans le même run : une
fourchette injectée hors des bornes d'un tour réel doit être relevée.
"""
import json
import re
from pathlib import Path

ICI = Path(__file__).resolve().parent
FOURCHETTE = re.compile(r"(?:\bde|\bentre)\s+(\d[\d\s ]*(?:,\d+)?)\s*(%|€)?\s*(?:à|et)\s+(\d[\d\s ]*(?:,\d+)?)\s*(%|€)")
UNITE = {"%": "pct", "€": "eur"}


def nombre(s):
    return float(re.sub(r"[\s ]", "", s).replace(",", "."))


BORNE_TEXTE = re.compile(r"de (\d[\d\s ]*(?:,\d+)?) (%|€) \[[^\]]+\] à (\d[\d\s ]*(?:,\d+)?) (%|€) \[")


def ensembles(outils):
    """Enveloppe par unité des bornes rendues : valeurs à portée « ensemble » (lanceur commun) ou, faute de valeurs
    gardées (lanceurs des bancs L4, neuves, éco : le texte seul), les bornes écrites « de a % [id] à b % [id] » (B241)."""
    env = {}
    for o in outils or []:
        for m in BORNE_TEXTE.finditer(o.get("texte") or ""):
            u = UNITE[m.group(2)]
            lo, hi = env.get(u, (float("inf"), float("-inf")))
            env[u] = (min(lo, nombre(m.group(1))), max(hi, nombre(m.group(3))))
        for v in o.get("valeurs") or []:
            if str(v.get("portee") or "").startswith("ensemble") and str(v.get("cle", "")).endswith((":min", ":max")):
                u = v.get("unite")
                lo, hi = env.get(u, (float("inf"), float("-inf")))
                env[u] = (min(lo, v["valeur"]), max(hi, v["valeur"]))
    return env


def releves(answer, outils):
    env, out = ensembles(outils), []
    for m in FOURCHETTE.finditer(answer or ""):
        u = UNITE[m.group(4)]
        if u not in env:
            continue
        a, b = nombre(m.group(1)), nombre(m.group(3))
        lo, hi = env[u]
        if a < lo - 1e-9 or b > hi + 1e-9:
            out.append({"fourchette": m.group(0), "enveloppe": [lo, hi], "unite": u, "cas": "hors de l'enveloppe"})
        elif a > lo + 1e-9 or b < hi - 1e-9:
            # 29/10 : la faute de P1 (« entre 0 et 175 € » pour un maximum de 1 709) et V-SAN-13.0 (« autour de 35 à 58 % »
            # pour 11 à 58) sont des fourchettes PLUS ÉTROITES que l'ensemble ; relevées aussi, lues à la main (une
            # fourchette sur un sous-ensemble ou sur un autre champ est légitime).
            out.append({"fourchette": m.group(0), "enveloppe": [lo, hi], "unite": u, "cas": "plus étroite que l'ensemble"})
    return out


def tours():
    for nom in ("reponses_recette_l4_v2s.json", "reponses_recette_neuves_v2s.json", "reponses_recette_eco_v2s.json"):
        d = json.loads((ICI / nom).read_text(encoding="utf-8"))
        for c in d["conversations"]:
            for t in c["tours"]:
                yield nom.split("_")[2], c["id"], t["reponse_rendue"], t["outils"]
    for nom in ("v2s__vertical.jsonl", "v2s__lot_v2.jsonl"):
        for l in (ICI / nom).read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            yield nom.split("__")[1][:-6], f"{r['id']}.{r['turn']}", r["answer"], (r.get("trace") or {}).get("outils")


tous = list(tours())
res = {"tours": len(tous), "avec_ensemble": sum(bool(ensembles(o)) for _, _, _, o in tous), "releves": {}}
for banc, qid, ans, outils in tous:
    r = releves(ans, outils)
    if r:
        res["releves"][f"{banc}:{qid}"] = r
temoin = next((o for _, _, _, o in tous if "pct" in ensembles(o)), None)
lo, hi = ensembles(temoin)["pct"]
res["temoin"] = bool(releves(f"Ça va de {max(lo - 50, 0):g} % à {hi + 50:g} %.", temoin))
res["temoin_etroite"] = bool(releves(f"Ça va de {lo + 1:g} % à {hi:g} %.", temoin)) if hi > lo + 1 else None
res["V-SAN-20.0"] = next(({"ensemble": ensembles(o), "releve": releves(a, o)} for _, q, a, o in tous if q == "V-SAN-20.0"), None)
res["T9"] = next(({"ensemble": ensembles(o), "releve": releves(a, o)} for _, q, a, o in tous if q == "T9"), None)
(ICI / "controle_k_p2b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1)[:3000])
